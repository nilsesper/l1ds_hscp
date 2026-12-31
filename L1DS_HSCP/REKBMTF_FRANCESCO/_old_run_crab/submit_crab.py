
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
parser.add(long="input", type="str", required=True, help="path to input configuration yaml file", )
parser.add(long="dryrun", type="flag", help="do not submit, only do a dry run", )
args = parser.parse()

verbose = args.verbosity
input_config_file = path.exists_asfile(filepath=args.input)
dry_run = (args.dryrun is not None)

#######################################################

PROCESSING_STEP = checks.check_valid_processing_step(processing_step="REKBMTF_FRANCESCO")

CMSSW_CONFIG_FILE_TEMPLATE = "kbmtFlatTableProducerSlow_noKCorr_cfg.py"
cmssw_config_template_filepath = path.expanded(path=path.join(paths=[base_path, PROCESSING_STEP, "cmssw_config", CMSSW_CONFIG_FILE_TEMPLATE]))

CRAB_CONFIG_FILE_TEMPLATE = "data_crab_cfg.py"
crab_config_template_filepath = path.expanded(path=path.join(paths=[base_path, PROCESSING_STEP, "crab_config", CRAB_CONFIG_FILE_TEMPLATE]))

crab_base_path = path.expanded(path=path.join(paths=[base_path, "..", constants.COMMON.CRAB_BASE_DIR]))

crab_storage_site = "T3_CH_CERNBOX"
crab_output_basepath = None
use_submission_path_as_output_basepath = True

input_config_dict = file.load_yaml(filepath=input_config_file)
input_config = classes.from_dict(dict=input_config_dict)
input_config.dry_run = dry_run

#######################################################

prefix = f"{PROCESSING_STEP}"
label = f"{input_config.data_type}{input_config.data_label}"
submission_name = f"{prefix}_{label}_{timestamp_str}"
input_config.submission_name = submission_name

###### create and prepare submission path, where all info about this submission is stored
submission_path = path.join(paths=[crab_base_path, submission_name])
path.create_directory(path=submission_path)

###### prepare crab output directory
### if the submission path should be used, just create a subdirectory there
if use_submission_path_as_output_basepath:
    crab_output_path = path.join(paths=[submission_path, "crab_output"])
    path.create_directory(path=crab_output_path)
else:
    if crab_output_basepath is None:
        console.error("if use_submission_path_as_output_basepath=False, crab_output_basepath must not be None")
    crab_output_path = crab_output_basepath
### crab needs /store/user/... instead of /eos/...
crab_output_lfn = crab_output_path
for eos_path in ["/eos/user/n/nesper/", "/eos/home-n/nesper/"]:
    crab_output_lfn = crab_output_lfn.replace(eos_path, "/store/user/nesper/")

###### prepare cmssw config file
### copy template file to work area
cmssw_config_filename = f"cmssw_cfg.py"
cmssw_config_filepath = path.join(paths=[submission_path, cmssw_config_filename])
### copy template file
file.copy(source=cmssw_config_template_filepath, target=cmssw_config_filepath)
### prepare cmssw wildcards and replace them in the file
cmssw_config_wildcards = {
}
file.replace_wildcards(filepath=cmssw_config_filepath, wildcards=cmssw_config_wildcards)

###### prepare crab config file
### copy template file to work area
crab_config_filename = f"crab_cfg.py"
crab_config_filepath = path.join(paths=[submission_path, crab_config_filename])
### copy template file
file.copy(source=crab_config_template_filepath, target=crab_config_filepath)
### prepare cmssw wildcards and replace them in the file
crab_config_wildcards = {
    "++++CRAB_REQUESTNAME++++": submission_name,
    "++++CRAB_WORKAREA++++": submission_path,
    "++++CMSSW_CONFIGFILE++++": cmssw_config_filepath,
    "++++INPUT_DAS_NAME++++": input_config.input_das_name,
    "++++INPUT_LUMI_MASK++++": input_config.input_lumi_mask,
    "++++INPUT_RUN_RANGE++++": input_config.input_run_range,
    "++++CRAB_OUTPUT_DIR++++": crab_output_lfn,
    "++++CRAB_STORAGE_SITE++++": crab_storage_site,
}
file.replace_wildcards(filepath=crab_config_filepath, wildcards=crab_config_wildcards)

###### prepare input config backup (which is stored to be able to reconstruct what data was submitted)
input_config_backup_filename = constants.CRAB.TASK_CONFIG_FILENAME
input_config_backup_filepath = path.join(paths=[submission_path, input_config_backup_filename])
file.write_yaml(filepath=input_config_backup_filepath, data=classes.to_dict(object=input_config))

###### run actual crab command
### prepare command sequence
command_str = f""
command_str += f"source /cvmfs/cms.cern.ch/cmsset_default.sh \n"
command_str += f"cd {base_path}/../CMSSW/{PROCESSING_STEP}/{constants.COMMON.REKBMTF_FRANCESCO_CMSSW}/src \n"
command_str += f"cmsenv \n"
command_str += f"cd {submission_path} \n"
if dry_run:
    command_str += f"crab submit -c {crab_config_filepath} --dryrun \n"
else:
    command_str += f"crab submit -c {crab_config_filepath} \n"
### run command sequence
_, _ = bash.run(command=command_str, copy_env=False, live=True)

#######################################################

console.footer()
