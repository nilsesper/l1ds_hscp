
from lib.python import console
from lib.python import checks
from lib.python import path
from lib.python import arguments
import lib.python.crab.logic as crab_logic
_relative_script_path = path.relative_script_path(scriptfile=__file__)
console.header(relative_script_path=_relative_script_path)

#######################################################

parser = arguments.Parser(add_defaults=True)
parser.add(long="input", type="str", required=False, help="path to main config yaml file, only show the tasks which are in there (default: show all tasks)", )
args = parser.parse()

#######################################################

PROCESSING_STEP = checks.check_valid_processing_step(processing_step="REKBMTF_FRANCESCO")

tasks = crab_logic.find_tasks(processing_step=PROCESSING_STEP)
console.out(f"found {len(tasks)} crab tasks")

###### ignore killed tasks
tasks = [task for task in tasks if not task.killed]
console.out(f"{len(tasks)} of them are not killed")

###### only select the tasks of the given main config
if args.input is not None:
    task_inputs = crab_logic.load_task_inputs(filepath=args.input)
    tasks = crab_logic.select_tasks(tasks=tasks, task_inputs=task_inputs)
    console.out(f"{len(tasks)} of {len(task_inputs)} tasks in the main config are submitted")

crab_logic.print_status_table_of_tasks(tasks=tasks)

#######################################################

console.footer()
