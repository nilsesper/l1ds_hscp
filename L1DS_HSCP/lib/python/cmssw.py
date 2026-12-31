
from lib.python import console
from lib.python import constants
from lib.python import path

#######################################################

### return the cmssw version of a processing step, e.g. "CMSSW_15_0_10"
def version(*, processing_step):
    constant_name = f"{processing_step}_CMSSW"
    if not hasattr(constants.COMMON, constant_name):
        console.error(f"processing step {processing_step} has no cmssw version, {constant_name} is not defined in the common constants")
    return getattr(constants.COMMON, constant_name)

### return the absolute path of the src directory of the cmssw instance of a processing step ("{REPO_BASEDIR}/CMSSW/{processing_step}/{version}/src")
def src_path(*, processing_step):
    return path.expanded(path=path.join(paths=[path.base_path(), "..", constants.COMMON.CMSSW_BASE_DIR, processing_step, version(processing_step=processing_step), "src"]))

### return the bash commands which activate the cmssw environment of a processing step, to be put in front of other commands
def setup_command(*, processing_step):
    command_str = f""
    command_str += f"source /cvmfs/cms.cern.ch/cmsset_default.sh \n"
    command_str += f"cd {src_path(processing_step=processing_step)} \n"
    command_str += f"cmsenv \n"
    return command_str

