
from lib.python import file
from lib.python import path
import lib.python.crab.objects as crab_objects
import lib.python.crab.logic as crab_logic

import sys

submission_path = path.expanded(path=sys.argv[1])
config = file.load_yaml(filepath=path.join(paths=[submission_path, "task_cfg.yaml"]))
task = crab_objects.Task(**config, processing_step="REKBMTF_FRANCESCO", submission_path=submission_path)
print(crab_logic.get_status(task=task))
