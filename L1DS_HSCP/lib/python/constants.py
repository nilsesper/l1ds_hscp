
from types import SimpleNamespace
import pathlib
import shlex

#######################################################
###### COMMON: global constants stored in lib/constants.env
###### those constants are shared between bash and python

### load all shared constants and add them as python constants to this file
_constants_env_file = pathlib.Path(__file__).resolve().parents[1] / "constants.env"
COMMON = SimpleNamespace(**dict(item.split("=", 1) for item in shlex.split(_constants_env_file.read_text(), comments=True)))

### convert space-separated strings to lists
COMMON.PROCESSING_STEPS = COMMON.PROCESSING_STEPS.split()

#######################################################
###### CONVERSION: constants for unit conversions

CONVERSION = SimpleNamespace(
    ### bx to nanosecond conversion
    BX_TO_NS = 25,
    ### no of bxs in lhc orbit
    N_BX_PER_ORBIT = 3564,
)

#######################################################
###### SKIMMING-NILS: processing step specific constants

SKIMMING_NILS = SimpleNamespace(
    ### name of reKBMTF file keys, which hold the tracks
    TRACK_KEYS = 0,
)


