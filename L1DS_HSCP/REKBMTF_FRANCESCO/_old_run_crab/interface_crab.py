
from lib.python import console
from lib.python import checks
from lib.python import path
from lib.python import file
from lib.python import arguments
from lib.python import constants
from lib.python import timestamp
from lib.python import classes
from lib.python import bash
_relative_script_path = path.relative_script_path(scriptfile=__file__)
console.header(relative_script_path=_relative_script_path)
timestamp_str = timestamp.current_str()
base_path = path.base_path()

#######################################################

parser = arguments.Parser(add_defaults=True)
parser.add(long="submission", type="str", required=False, help="path to crab submission directory", )
parser.add(long="command", type="str", required=False, help="pass custom crab command to be executed", default="status --long", )
args = parser.parse()

verbose = args.verbosity
if args.submission is not None:
    submission_path = path.exists_asdir(path=path.expanded(path=args.submission))

#######################################################

PROCESSING_STEP = checks.check_valid_processing_step(processing_step="REKBMTF_FRANCESCO")

if args.submission is not None:
    input_config_filepath = path.join(paths=[submission_path, constants.CRAB.TASK_CONFIG_FILENAME])
    input_config_dict = file.load_yaml(filepath=input_config_filepath)
    input_config = classes.from_dict(dict=input_config_dict)
    crab_run_path = path.join(paths=[submission_path, f"crab_{input_config.submission_name}"])
    crab_dir_option = f"-d {crab_run_path}"
else:
    crab_run_path = path.join(paths=[base_path, "..", constants.COMMON.CRAB_BASE_DIR])
    crab_dir_option = ""

#######################################################

###### run actual crab command
### prepare command sequence
command_str = f""
command_str += f"source /cvmfs/cms.cern.ch/cmsset_default.sh \n"
command_str += f"cd {base_path}/../CMSSW/{PROCESSING_STEP}/{constants.COMMON.REKBMTF_FRANCESCO_CMSSW}/src \n"
command_str += f"cmsenv \n"
command_str += f"cd {crab_run_path} \n"
command_str += f"crab {args.command} {crab_dir_option} \n"
### run command sequence
_, _ = bash.run(command=command_str, copy_env=False, live=True)

#######################################################

console.footer()
