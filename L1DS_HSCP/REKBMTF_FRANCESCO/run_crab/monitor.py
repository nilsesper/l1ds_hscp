
from lib.python import console
from lib.python import path
from lib.python import arguments
import lib.python.crab.logic as crab_logic
_relative_script_path = path.relative_script_path(scriptfile=__file__)
console.header(relative_script_path=_relative_script_path)

#######################################################

parser = arguments.Parser(add_defaults=True)
args = parser.parse()

#######################################################

PROCESSING_STEP = "REKBMTF_FRANCESCO"

tasks = crab_logic.find_tasks(processing_step=PROCESSING_STEP)
console.out(f"found {len(tasks)} crab tasks")
crab_logic.print_status_table_of_tasksq(tasks=tasks)

#######################################################

console.footer()
