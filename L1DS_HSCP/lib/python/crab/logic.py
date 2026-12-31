
from lib.python import path
from lib.python import file
from lib.python import constants
from lib.python import console
from lib.python import cmssw
from lib.python import strings
from lib.python import bash

import lib.python.crab.objects as crab_objects

import glob
import re

#######################################################

### return the absolute path of the directory which contains all crab submissions of a processing step ("{REPO_BASEDIR}/CRAB/{processing_step}/")
def base_path(*, processing_step):
    if processing_step not in constants.COMMON.PROCESSING_STEPS:
        console.error(f"processing step {processing_step} is not valid, choose one of {constants.COMMON.PROCESSING_STEPS}")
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

### load the main config file, which contains the input data of all crab tasks
# the entries in "common" are the same for all tasks, the entries in "tasks" are different for each task
# returns: list of TaskInput
def load_task_inputs(*, filepath):
    config = file.load_yaml(filepath=filepath)
    task_inputs = [crab_objects.TaskInput(**config["common"], **entry) for entry in config["tasks"]]
    ### the label identifies a task, therefore it must be unique
    labels = [task_input.data_label for task_input in task_inputs]
    if len(set(labels)) != len(labels):
        console.error(f"the same data_label is used more than once in {filepath}")
    return task_inputs

### run a crab command (e.g. "status", "report", "kill") for one existing task
# live: True = print the output of crab directly to the terminal, False = only return it
# returns: output of crab as string (empty if live=True)
def run_command(*, task, command, live=True, verbose=1):
    ### directory which was created by crab itself during the submission
    crab_project_path = path.join(paths=[task.submission_path, f"crab_{task.submission_name}"])
    ### prepare and run command sequence, crab needs the cmssw environment
    command_str = cmssw.setup_command(processing_step=task.processing_step)
    command_str += f"cd {task.submission_path} \n"
    command_str += f"crab {command} -d {crab_project_path} \n"
    _, output = bash.run(command=command_str, copy_env=False, live=live, verbose=verbose)
    return output

### return the text after a title in the output of crab, e.g. title = "Status on the CRAB server" -> "SUBMITTED"
# returns: empty string if the title is not in the output
def _find_text(*, output, title):
    match = re.search(rf"{title}:\s*(.+)", output)
    return match.group(1).strip() if match else ""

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
        state = state.replace("rescheduled as tail jobs", "rescheduled")
        counts[state] = int(count)
    return crab_objects.JobCounts(**counts)

### ask crab for the status of one task
# returns: TaskStatus
def get_status(*, task):
    output = run_command(task=task, command="status --long", live=False, verbose=0)
    output = strings.remove_colors(content=output)
    ### if the splitting failed, the actual reason is one line below the failure message
    failure_message = _find_text(output=output, title="Splitting failed with")
    if failure_message == "":
        failure_message = _find_text(output=output, title="Failure message from server")
    return crab_objects.TaskStatus(
        server=_find_text(output=output, title="Status on the CRAB server"),
        scheduler=_find_text(output=output, title="Status on the scheduler"),
        failure_message=failure_message,
        main_jobs=_find_job_counts(output=output, title="Main jobs status"),
        tail_jobs=_find_job_counts(output=output, title="Tail jobs status"),
    )

### ask crab for the status of all given tasks, and print it as table with one line per task
def print_status_table(*, tasks):
    columns = ["task", "server", "scheduler", "main finished", "main lost", "tail finished", "running", "failed", "message"]
    rows = []
    for i_task, task in enumerate(tasks):
        console.out(f"ask for status {i_task+1} / {len(tasks)}: {task.data_label}")
        status = get_status(task=task)
        main, tail = status.main_jobs, status.tail_jobs
        rows.append([
            task.data_label,
            status.server,
            status.scheduler,
            f"{main.finished} / {main.total()}",
            main.rescheduled,
            f"{tail.finished} / {tail.total()}",
            main.running + tail.running,
            main.failed + tail.failed,
            status.failure_message,
        ])
    console.table(columns=columns, rows=rows)


