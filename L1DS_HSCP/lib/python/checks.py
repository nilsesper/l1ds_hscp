
from lib.python import console
from lib.python import constants

#######################################################

### check if the processing step is defined in the common constants
# returns: the processing step itself
def check_valid_processing_step(*, processing_step):
    if processing_step not in constants.COMMON.PROCESSING_STEPS:
        console.error(f"processing step {processing_step} is not valid, choose one of {constants.COMMON.PROCESSING_STEPS}")
    return processing_step


