
from lib.python import path
from lib.python import file
from lib.python import constants
from lib.python import checks

import dataclasses

#######################################################

### list of all good output files of one submission, no matter whether it ran with crab, htcondor or locally
@dataclasses.dataclass(kw_only=True, frozen=True)
class OutputList:
    processing_step: str    # e.g. "REKBMTF_FRANCESCO"
    submission_name: str    # e.g. "data_ScoutingSelection_2025E_395971_396121_20261231_144014"
    data_type: str          # "data" or "sim"
    data_label: str         # e.g. "ScoutingSelection_2025E_395971_396121"
    runner: str             # "crab", "htcondor" or "local"
    is_complete: bool       # False = some jobs were not finished when the list was created, so data is missing
    inputs: list[str]       # where the input came from: das name for the first step, paths of the output lists for all later steps
    output_storage: str     # name of the storage, as defined in constants.STORAGE
    output_directory: str   # directory of the files, relative to the paths of the storage
    output_files: list[str] # all good files, relative to output_directory
    git_commit: str         # git commit of the code at the time of the submission
    timestamp: str          # time when this list was created

### return the path of the yaml file for the output list of a submission
def filepath(*, processing_step, submission_name):
    checks.check_valid_processing_step(processing_step=processing_step)
    return path.expanded(path=path.join(paths=[path.base_path(), "..", constants.COMMON.OUTPUT_LISTS_BASE_DIR, processing_step, f"{submission_name}.yaml"]))

### write an output list into its yaml file (overwrites an existing one)
# returns: path of the yaml file
def save(*, output_list):
    target = filepath(processing_step=output_list.processing_step, submission_name=output_list.submission_name)
    path.create_directory(path=path.dir_of_file(filepath=target), exist_ok=True)
    file.write_yaml(filepath=target, data=dataclasses.asdict(output_list))
    return target

### load an output list from its yaml file
# returns: OutputList
def load(*, filepath):
    return OutputList(**file.load_yaml(filepath=filepath))

### delete the output list of a submission, if there is one
def delete(*, processing_step, submission_name):
    target = filepath(processing_step=processing_step, submission_name=submission_name)
    if path.is_file(filepath=target):
        path.delete_file(filepath=target)

