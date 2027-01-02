
from lib.python import path
from lib.python import file
from lib.python import constants
from lib.python import console
from lib.python import cmssw
from lib.python import strings
from lib.python import bash
from lib.python import timestamp
from lib.python import checks
from lib.python import storage
from lib.python import git
from lib.python import output_list

import lib.python.crab.objects as crab_objects

import glob
import re
import dataclasses
import time

#######################################################

### return the absolute path of the directory which contains all crab submissions of a processing step ("{REPO_BASEDIR}/CRAB/{processing_step}/")
def base_path(*, processing_step):
    checks.check_valid_processing_step(processing_step=processing_step)
    return path.expanded(path=path.join(paths=[path.base_path(), "..", constants.COMMON.CRAB_BASE_DIR, processing_step]))

### find all crab submissions of a processing step, i.e. all directories in base_path() which contain a task config file
# returns: list of task configs (sorted by directory name)
def find_tasks(*, processing_step):
    config_filepaths = sorted(glob.glob(path.join(paths=[base_path(processing_step=processing_step), "*", constants.CRAB.TASK_CONFIG_FILENAME])))
    tasks = []
    for config_filepath in config_filepaths:
        task = crab_objects.Task(**file.load_yaml(filepath=config_filepath, verbose=0))
        ### the submission path is written at submission time, check that the directory was not moved or renamed since then
        submission_path = path.dir_of_file(filepath=config_filepath)
        if task.submission_path != submission_path:
            console.error(f"submission path in {config_filepath} is {task.submission_path}, but the file is in {submission_path}")
        tasks.append(task)
    return tasks

### find the one task which belongs to a submission directory, stops with an error if there is none
# returns: Task
def find_task(*, processing_step, submission_path):
    submission_path = path.expanded(path=submission_path)
    for task in find_tasks(processing_step=processing_step):
        if task.submission_path == submission_path:
            return task
    console.error(f"no crab task found in {submission_path}")

### select only the tasks which are in the main config, i.e. have the same label
# returns: list of Task
def select_tasks(*, tasks, task_inputs):
    labels = [task_input.data_label for task_input in task_inputs]
    return [task for task in tasks if task.data_label in labels]

### load the main config file, which contains the input data of all crab tasks
# the entries in "common" are the same for all tasks, the entries in "tasks" are different for each task
# returns: list of TaskInput
def load_task_inputs(*, filepath):
    config = file.load_yaml(filepath=filepath)
    task_inputs = [crab_objects.TaskInput(**config["common"], **entry) for entry in config["tasks"]]
    ### all storages must exist
    for task_input in task_inputs:
        storage.get(name=task_input.output_storage)
    ### the label identifies a task, therefore it must be unique
    labels = [task_input.data_label for task_input in task_inputs]
    if len(set(labels)) != len(labels):
        console.error(f"the same data_label is used more than once in {filepath}")
    return task_inputs

### return the first and last run of a run range, e.g. "395971-396121" -> (395971, 396121), empty string = all runs
def _first_last_run(*, run_range):
    if run_range == "":
        return 0, float("inf")
    if not re.fullmatch(r"\d+-\d+", run_range):
        console.error(f"run range {run_range} is not valid, it has to look like 395971-396121")
    first_run, last_run = run_range.split("-")
    return int(first_run), int(last_run)

### check if two tasks would process the same data, i.e. same dataset and overlapping run ranges
def _is_overlapping(*, task_a, task_b):
    first_a, last_a = _first_last_run(run_range=task_a.input_run_range)
    first_b, last_b = _first_last_run(run_range=task_b.input_run_range)
    is_overlapping = (task_a.input_das_name == task_b.input_das_name) and (first_a <= last_b) and (first_b <= last_a)
    return is_overlapping

### compare the main config with the existing tasks, stops with an error if something does not fit together
# returns: list of TaskInput which are not submitted yet
def find_new_task_inputs(*, task_inputs, tasks_existing):
    ### killed tasks do not count, their data can be submitted again
    tasks_existing = [task for task in tasks_existing if not task.killed]
    new_task_inputs = []
    for task_input in task_inputs:
        ### same label exists already: all input data has to be the same, then there is nothing to do
        same_label = [task for task in tasks_existing if task.data_label == task_input.data_label]
        for task in same_label:
            for name, value in dataclasses.asdict(task_input).items():
                if getattr(task, name) != value:
                    console.error(f"{task_input.data_label}: {name} is {value} in the main config, but {getattr(task, name)} in {task.submission_path}")
        if len(same_label) > 0:
            continue
        ### new label: must not process the same data as an existing task, or as another new task
        for other in tasks_existing + new_task_inputs:
            if _is_overlapping(task_a=task_input, task_b=other):
                console.error(f"{task_input.data_label} and {other.data_label} would process (partially) the same data")
        new_task_inputs.append(task_input)
    return new_task_inputs

### write the task config file into the submission directory (overwrites an existing one)
def save_task(*, task):
    file.write_yaml(filepath=path.join(paths=[task.submission_path, constants.CRAB.TASK_CONFIG_FILENAME]), data=dataclasses.asdict(task))

### submit one new task to crab
# cmssw_template, crab_template: paths of the config files with wildcards, they are copied to the submission directory
# returns: Task
def submit_task(*, task_input, processing_step, cmssw_template, crab_template):
    ###### define the new task
    submission_name = f"{task_input.data_type}_{task_input.data_label}_{timestamp.current_str()}"
    submission_path = path.join(paths=[base_path(processing_step=processing_step), submission_name])
    output_directory = path.join(paths=[storage.get(name=task_input.output_storage).base_directory, processing_step, submission_name])
    task = crab_objects.Task(
        **dataclasses.asdict(task_input),
        processing_step=processing_step,
        submission_name=submission_name,
        submission_path=submission_path,
        output_directory=output_directory,
        git_commit=git.current_commit(),
    )

    ###### create the submission directory, and the directory for the output root files
    path.create_directory(path=submission_path)
    storage.create_directory(name=task.output_storage, directory=task.output_directory)

    ###### copy the config files, and fill the wildcards
    cmssw_config_filepath = path.join(paths=[submission_path, "cmssw_cfg.py"])
    file.copy(source=cmssw_template, target=cmssw_config_filepath)
    crab_config_filepath = path.join(paths=[submission_path, "crab_cfg.py"])
    file.copy(source=crab_template, target=crab_config_filepath)
    file.replace_wildcards(filepath=crab_config_filepath, wildcards={
        "++++CRAB_REQUESTNAME++++": submission_name,
        "++++CRAB_WORKAREA++++": submission_path,
        "++++CMSSW_CONFIGFILE++++": cmssw_config_filepath,
        "++++INPUT_DAS_NAME++++": task_input.input_das_name,
        "++++INPUT_LUMI_MASK++++": task_input.input_lumi_mask,
        "++++INPUT_RUN_RANGE++++": task_input.input_run_range,
        "++++CRAB_OUTPUT_DIR++++": storage.store_path(name=task.output_storage, directory=task.output_directory),
        "++++CRAB_STORAGE_SITE++++": storage.get(name=task.output_storage).crab_site,
    })

    ###### submit to crab
    command_str = cmssw.setup_command(processing_step=processing_step)
    command_str += f"cd {submission_path} \n"
    command_str += f"crab submit -c {crab_config_filepath} \n"
    bash.run(command=command_str, copy_env=False, live=True)

    ###### write the task config file last, so that it only exists if the submission worked
    save_task(task=task)
    return task

### run a crab command (e.g. "status", "report", "kill") for one existing task
# live: True = print the output of crab directly to the terminal, False = only return it
# returns: output of crab as string (empty if live=True)
def run_command_for_task(*, task, command, live=True, verbose=1):
    ### directory which was created by crab itself during the submission
    crab_project_path = path.join(paths=[task.submission_path, f"crab_{task.submission_name}"])
    ### prepare and run command sequence, crab needs the cmssw environment
    command_str = cmssw.setup_command(processing_step=task.processing_step)
    command_str += f"cd {task.submission_path} \n"
    command_str += f"crab {command} -d {crab_project_path} \n"
    _, output = bash.run(command=command_str, copy_env=False, live=live, verbose=verbose)
    return output

### run a crab command which does not belong to one submission directory, e.g. "tasks --days=30"
def run_command_without_task(*, processing_step, command):
    command_str = cmssw.setup_command(processing_step=processing_step)
    command_str += f"cd {base_path(processing_step=processing_step)} \n"
    command_str += f"crab {command} \n"
    bash.run(command=command_str, copy_env=False, live=True)

### return the text after a title in the output of crab, e.g. title = "Status on the CRAB server" -> "SUBMITTED"
# returns: empty string if the title is not in the output
def _find_text(*, output, title):
    match = re.search(rf"{title}:\s*(.+)", output)
    return match.group(1).strip() if match else ""

### return all warnings in the output of crab
# a warning starts with "Warning:", further lines of the same warning are indented with 4 tabs
# returns: list of strings, each warning in one line
def _find_warnings(*, output):
    warnings = re.findall(r"^Warning:(.+(?:\n\t\t\t\t.+)*)", output, re.MULTILINE)
    return [" ".join(warning.split()) for warning in warnings]

### return the number of jobs in each state from the output of crab, title = "Main jobs status" or "Tail jobs status"
# the output looks like this, and ends with an empty line:
#   Main jobs status:       finished                     69.3% (1961/2829)
#                           rescheduled as tail jobs     30.7% ( 868/2829)
def _find_job_counts(*, output, title):
    match = re.search(rf"{title}:(.+?)\n\s*\n", output, re.DOTALL)
    if not match:
        return crab_objects.JobCounts()
    counts = {}
    for state, count in re.findall(r"(\w[\w ]*?)\s+[\d.]+%\s+\(\s*(\d+)/", match.group(1)):
        state = state.replace("rescheduled as tail jobs", "rescheduled").replace("no output", "no_output")
        counts[state] = int(count)
    return crab_objects.JobCounts(**counts)

### return the state of each single job from the job table in the output of crab
# the table looks like this, and ends with an empty line (0-1 = probe job, 12 = main job, 1-3 = tail job):
#   Extended Job Status Table:
#
#    Job State        Most Recent Site        Runtime  ...
#     12 finished     T2_CH_CERN              0:40:12  ...
# returns: dict, e.g. {"12": "finished", "1-3": "running"}
def _find_job_states(*, output):
    match = re.search(r"Extended Job Status Table:\s*\n(.+?)(\n\s*\n|$)", output, re.DOTALL)
    if not match:
        return {}
    return dict(re.findall(r"^ *(\d+(?:-\d+)?) +(no output|\w+)", match.group(1), re.MULTILINE))

### ask crab for the status of one task
# returns: TaskStatus
def get_status_of_task(*, task):
    output = run_command_for_task(task=task, command="status --long", live=False, verbose=0)
    output = strings.remove_colors(content=output)
    ### if the splitting failed, the actual reason is one line below the failure message
    failure_message = _find_text(output=output, title="Splitting failed with")
    if failure_message == "":
        failure_message = _find_text(output=output, title="Failure message from server")
    return crab_objects.TaskStatus(
        server=_find_text(output=output, title="Status on the CRAB server"),
        scheduler=_find_text(output=output, title="Status on the scheduler"),
        failure_message=failure_message,
        warnings=_find_warnings(output=output),
        probe_jobs=_find_job_counts(output=output, title="Probe jobs status"),
        main_jobs=_find_job_counts(output=output, title="Main jobs status"),
        tail_jobs=_find_job_counts(output=output, title="Tail jobs status"),
        job_states=_find_job_states(output=output),
    )

### find all output root files of a task, and compare them with the states of the jobs
# crab stores them in the output directory as [dataset]/[task]/[time]/0000/output_[job].root, files of crashed jobs are in 0000/failed/ and are not counted
# returns: OutputFiles
def check_output_files(*, task, status):
    filepaths = storage.list_files(name=task.output_storage, directory=task.output_directory)
    matches = [re.search(r"/\d{4}/output_([\d-]+)\.root$", filepath) for filepath in filepaths]
    jobs_with_file = {match.group(1): filepath for match, filepath in zip(matches, filepaths) if match}
    return crab_objects.OutputFiles(
        n_files=len(jobs_with_file),
        good=[jobs_with_file[job] for job, state in status.job_states.items() if state == "finished" and job in jobs_with_file],
        missing=[job for job, state in status.job_states.items() if state == "finished" and job not in jobs_with_file],
        from_failed=[job for job, state in status.job_states.items() if state in ["failed", "rescheduled"] and job in jobs_with_file],
    )

### find the reasons why the output of a task is not complete yet
# returns: list of strings, empty = everything is there
def _find_problems(*, status, output_files):
    problems = []
    main, tail = status.main_jobs, status.tail_jobs
    if status.scheduler not in ["COMPLETED", "FAILED"]:
        problems.append(f"the task is still running, status is {status.scheduler}")
    if main.total() == 0:
        problems.append("there are no main jobs")
    n_main_open = main.total() - main.finished - main.rescheduled
    if n_main_open > 0:
        problems.append(f"{n_main_open} main jobs are not finished")
    n_tail_open = tail.total() - tail.finished
    if n_tail_open > 0:
        problems.append(f"{n_tail_open} tail jobs are not finished")
    if main.rescheduled > 0 and tail.total() == 0:
        problems.append(f"there are no tail jobs for the {main.rescheduled} lost main jobs")
    if len(output_files.missing) > 0:
        problems.append(f"{len(output_files.missing)} finished jobs have no root file")
    return problems

### check if the output of a task is complete, and write the list of all good root files
# allow_incomplete: if False, no list is written for a task which is not complete
# returns: list of problems (empty = complete), number of files in the list, path of the list (empty = not written)
def collect_output(*, task, allow_incomplete):
    status = get_status_of_task(task=task)
    output_files = check_output_files(task=task, status=status)
    problems = _find_problems(status=status, output_files=output_files)
    if len(problems) > 0 and not allow_incomplete:
        return problems, 0, ""
    filepath = output_list.save(output_list=output_list.OutputList(
        processing_step=task.processing_step,
        submission_name=task.submission_name,
        data_type=task.data_type,
        data_label=task.data_label,
        runner="crab",
        is_complete=(len(problems) == 0),
        inputs=[task.input_das_name],
        output_storage=task.output_storage,
        output_directory=task.output_directory,
        output_files=output_files.good,
        git_commit=task.git_commit,
        timestamp=timestamp.current_str(),
    ))
    return problems, len(output_files.good), filepath

### ask crab for the status of all given tasks, and print it as table with one line per task
def print_status_table_of_tasks(*, tasks):
    columns = ["task", "storage", "server", "scheduler", "probe ended", "main finished", "main lost", "tail finished", "running", "failed", "root files", "message"]
    rows = []
    warnings = []
    for i_task, task in enumerate(tasks):
        console.out2(f"ask for status {i_task+1} / {len(tasks)}: {task.data_label}")
        status = get_status_of_task(task=task)
        probe, main, tail = status.probe_jobs, status.main_jobs, status.tail_jobs
        output_files = check_output_files(task=task, status=status)
        rows.append([
            task.data_label,
            task.output_storage,
            status.server,
            status.scheduler,
            f"{probe.no_output} / {probe.total()}",
            f"{main.finished} / {main.total()}",
            main.rescheduled,
            f"{tail.finished} / {tail.total()}",
            probe.running + main.running + tail.running,
            main.failed + tail.failed,
            f"{output_files.n_files} / {main.finished + tail.finished}",
            status.failure_message,
        ])
        for warning in status.warnings:
            warnings.append(f"warning for {task.data_label}: {warning}")
        if len(output_files.missing) > 0:
            warnings.append(f"warning for {task.data_label}: {len(output_files.missing)} finished jobs have no root file: {', '.join(output_files.missing[:10])} ...")
        if len(output_files.from_failed) > 0:
            warnings.append(f"warning for {task.data_label}: {len(output_files.from_failed)} failed jobs have a root file: {', '.join(output_files.from_failed[:10])} ...")
    console.table(columns=columns, rows=rows)
    for warning in warnings:
        console.out(warning)

### wait until crab confirms that no job of the task can run anymore, stops with an error if this takes too long
def _wait_until_stopped(*, task):
    for i_try in range(constants.CRAB.KILL_WAIT_TRIES):
        status = get_status_of_task(task=task)
        console.out2(f"{task.submission_name}: {status.server}")
        if status.server in constants.CRAB.STOPPED_STATES:
            return
        time.sleep(constants.CRAB.KILL_WAIT_SECONDS)
    console.error(f"{task.submission_name} is still not killed, run the script again later")

### kill the given tasks, and mark them as killed in their task config file
def kill_tasks(*, tasks):
    ### first send all kill requests, crab needs some time to process them
    console.out("sending all kill requests")
    for task in tasks:
        status = get_status_of_task(task=task)
        if status.server in constants.CRAB.STOPPED_STATES or status.server.endswith("on command KILL"):
            console.out2(f"{task.submission_name}: no kill request needed, status is {status.server}")
        else:
            run_command_for_task(task=task, command="kill")
    ### then wait for the confirmation, only mark the task as killed if it really is
    console.out("waiting for confirmation of the kill requests")
    for task in tasks:
        _wait_until_stopped(task=task)
        save_task(task=dataclasses.replace(task, killed=True))

### delete all files of the given tasks: the output root files in the storage, and the submission directory
# [!] only use this for tasks which are killed, otherwise crab still writes new files
def delete_tasks(*, tasks):
    for task in tasks:
        console.out(f"deleting {task.output_directory} in {task.output_storage}")
        storage.delete_directory(name=task.output_storage, directory=task.output_directory)
        output_list.delete(processing_step=task.processing_step, submission_name=task.submission_name)
        console.out(f"deleting {task.submission_path}")
        path.delete_directory(path=task.submission_path)


