
from lib.python import console
from lib.python import checks
from lib.python import path
from lib.python import arguments
import lib.python.crab.logic as crab_logic
_relative_script_path = path.relative_script_path(scriptfile=__file__)
console.header(relative_script_path=_relative_script_path)

#######################################################

parser = arguments.Parser(add_defaults=True)
parser.add(long="input", type="str", required=True, help="path to main config yaml file with all crab tasks", )
args = parser.parse()

#######################################################

PROCESSING_STEP = checks.check_valid_processing_step(processing_step="REKBMTF_FRANCESCO")
CMSSW_TEMPLATE = path.join(paths=[path.base_path(), PROCESSING_STEP, "cmssw_config", "kbmtFlatTableProducerSlow_noKCorr_cfg.py"])
CRAB_TEMPLATE = path.join(paths=[path.base_path(), PROCESSING_STEP, "crab_config", "data_crab_cfg.py"])

###### compare the main config with the already existing tasks
task_inputs = crab_logic.load_task_inputs(filepath=args.input)
tasks_existing = crab_logic.find_tasks(processing_step=PROCESSING_STEP)
new_task_inputs = crab_logic.find_new_task_inputs(task_inputs=task_inputs, tasks_existing=tasks_existing)
console.out(f"{len(task_inputs)} tasks in the main config, {len(task_inputs) - len(new_task_inputs)} already submitted, {len(new_task_inputs)} new")

###### submit the new tasks, only after the user has confirmed
if len(new_task_inputs) > 0:
    console.table(columns=["new task", "dataset", "runs", "storage"], rows=[[t.data_label, t.input_das_name, t.input_run_range, t.output_storage] for t in new_task_inputs])
    if console.confirm(question=f"submit these {len(new_task_inputs)} tasks?"):
        for task_input in new_task_inputs:
            crab_logic.submit_task(task_input=task_input, processing_step=PROCESSING_STEP, cmssw_template=CMSSW_TEMPLATE, crab_template=CRAB_TEMPLATE)
    else:
        console.out("nothing submitted")

#######################################################

console.footer()
