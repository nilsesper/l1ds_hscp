
from lib.python import console
from lib.python import checks
from lib.python import path
from lib.python import arguments
import lib.python.crab.logic as crab_logic
_relative_script_path = path.relative_script_path(scriptfile=__file__)
console.header(relative_script_path=_relative_script_path)

#######################################################

parser = arguments.Parser(add_defaults=True)
parser.add(long="input", type="str", required=False, help="path to main config yaml file, collect the output of all tasks which are in there (give either this argument or --submission)", )
parser.add(long="submission", type="str", required=False, help="path to one crab submission directory, collect only the output of this task (give either this argument or --input)", )
parser.add(long="allow_incomplete", type="flag", help="also write the list if the output is not complete, e.g. for tests", )
args = parser.parse()

if (args.input is None) == (args.submission is None):
    console.error("use either --input or --submission")

#######################################################

PROCESSING_STEP = checks.check_valid_processing_step(processing_step="REKBMTF_FRANCESCO")

###### select the tasks, without killed ones
if args.input is not None:
    task_inputs = crab_logic.load_task_inputs(filepath=args.input)
    tasks = crab_logic.select_tasks(tasks=crab_logic.find_tasks(processing_step=PROCESSING_STEP), task_inputs=task_inputs)
else:
    tasks = [crab_logic.find_task(processing_step=PROCESSING_STEP, submission_path=args.submission)]
tasks = [task for task in tasks if not task.killed]

###### check the output of each task, and write the lists
rows = []
for task in tasks:
    console.out(f"checking {task.submission_name}")
    problems, n_files, filepath = crab_logic.collect_output(task=task, allow_incomplete=args.allow_incomplete)
    for problem in problems:
        console.out2(f"not complete: {problem}")
    rows.append([task.data_label, len(problems) == 0, n_files, filepath != ""])
console.table(columns=["task", "complete", "files in list", "list written"], rows=rows)

#######################################################

console.footer()
