
### load all shared constants, defined in lib/constants.env
import pathlib
import shlex

_constants_env_file = pathlib.Path(__file__).resolve().parents[1] / "constants.env"
globals().update(item.split("=", 1) for item in shlex.split(_constants_env_file.read_text(), comments=True))

