
from lib.python import console
from lib.python import checks
from lib.python import path
from lib.python import arguments
import lib.python.crab.logic as crab_logic
_relative_script_path = path.relative_script_path(scriptfile=__file__)
console.header(relative_script_path=_relative_script_path)

#######################################################

parser = arguments.Parser(add_defaults=True)
parser.add(long="command", type="str", required=True, help="crab command with all its options, e.g. \"status --long\"", )
parser.add(long="submission", type="str", required=False, help="path to one crab submission directory (only if the command should be executed with \"-d\" for the respective task, not needed for commands like \"tasks\")", )
args = parser.parse()

#######################################################

PROCESSING_STEP = checks.check_valid_processing_step(processing_step="REKBMTF_FRANCESCO")

if args.submission is not None:
    task = crab_logic.find_task(processing_step=PROCESSING_STEP, submission_path=args.submission)
    crab_logic.run_command_for_task(task=task, command=args.command)
else:
    crab_logic.run_command_without_task(processing_step=PROCESSING_STEP, command=args.command)

#######################################################

console.footer()
