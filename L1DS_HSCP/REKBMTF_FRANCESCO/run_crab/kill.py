
from lib.python import console
from lib.python import checks
from lib.python import path
from lib.python import arguments
import lib.python.crab.logic as crab_logic
_relative_script_path = path.relative_script_path(scriptfile=__file__)
console.header(relative_script_path=_relative_script_path)

#######################################################

parser = arguments.Parser(add_defaults=True)
parser.add(long="input", type="str", required=False, help="path to main config yaml file, kill all tasks which are in there (give either this argument or --submission)", )
parser.add(long="submission", type="str", required=False, help="path to one crab submission directory, kill only this task (give either this argument or --input)", )
parser.add(long="delete", type="flag", help="also delete the full submission directories, including the output root files", )
args = parser.parse()

if (args.input is None) == (args.submission is None):
    console.error("use either --input or --submission")

#######################################################

PROCESSING_STEP = checks.check_valid_processing_step(processing_step="REKBMTF_FRANCESCO")

###### select the tasks
tasks = crab_logic.find_tasks(processing_step=PROCESSING_STEP)
if args.input is not None:
    task_inputs = crab_logic.load_task_inputs(filepath=args.input)
    tasks = crab_logic.select_tasks(tasks=tasks, task_inputs=task_inputs)
else:
    tasks = [crab_logic.find_task(processing_step=PROCESSING_STEP, submission_path=args.submission)]
### already killed tasks can only be deleted, not killed again
if not args.delete:
    tasks = [task for task in tasks if not task.killed]

###### kill (and delete) the tasks, only after the user has confirmed
if len(tasks) == 0:
    console.out("no tasks found")
else:
    console.table(columns=["submission", "already killed"], rows=[[task.submission_name, task.killed] for task in tasks])
    action = "kill and DELETE (including all root files)" if args.delete else "kill (and keep the files of)"
    if console.confirm(question=f"{action} these {len(tasks)} tasks?"):
        crab_logic.kill_tasks(tasks=[task for task in tasks if not task.killed])
        if args.delete:
            for task in tasks:
                output_path = crab_logic.output_path(task=task)
                console.out(f"deleting {output_path}")
                path.delete_directory(path=output_path)
                console.out(f"deleting {task.submission_path}")
                path.delete_directory(path=task.submission_path)
    else:
        console.out("nothing killed")

#######################################################

console.footer()
