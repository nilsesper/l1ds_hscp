
from types import SimpleNamespace
import pathlib
import shlex
import numpy as np

#######################################################
###### COMMON: global constants stored in lib/constants.env
###### those constants are shared between bash and python

### load all shared constants and add them as python constants to this file
_constants_env_file = pathlib.Path(__file__).resolve().parents[1] / "constants.env"
COMMON = SimpleNamespace(**dict(item.split("=", 1) for item in shlex.split(_constants_env_file.read_text(), comments=True)))

### convert space-separated strings to lists
COMMON.PROCESSING_STEPS = COMMON.PROCESSING_STEPS.split()

