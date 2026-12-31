
from lib.python import path
from lib.python import file
from lib.python import classes
from lib.python import constants
from lib.python import console

import lib.python.crab.objects as crab_objects

import glob

#######################################################

### return the absolute path of the directory which contains all crab submissions of a processing step ("{REPO_BASEDIR}/CRAB/{processing_step}/")
def base_path(*, processing_step):
    if processing_step not in constants.COMMON.PROCESSING_STEPS:
        console.error(f"processing step {processing_step} is not valid, choose one of {constants.COMMON.PROCESSING_STEPS}")
    return path.expanded(path=path.join(paths=[path.base_path(), "..", constants.COMMON.CRAB_BASE_DIR, processing_step]))

### find all crab submissions of a processing step, i.e. all directories in base_path() which contain a task config file
# returns: list of task configs (sorted by directory name)
def find_tasks(*, processing_step):
    config_filepaths = sorted(glob.glob(path.join(paths=[base_path(processing_step=processing_step), "*", constants.CRAB.TASK_CONFIG_FILENAME])))
    tasks = []
    for config_filepath in config_filepaths:
        task = crab_objects.Task(**file.load_yaml(filepath=config_filepath, verbose=0))
        ### the submission path is written at submission time, check that the directory was not moved or renamed since then
        submission_path = path.dir_of_file(filepath=config_filepath)
        if task.submission_path != submission_path:
            console.error(f"submission path in {config_filepath} is {task.submission_path}, but the file is in {submission_path}")
        tasks.append(task)
    return tasks

