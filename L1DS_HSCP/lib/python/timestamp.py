
from datetime import datetime
import time

#######################################################

TIMESTAMP_FORMAT_STRING = "%Y-%m-%d_%H-%M-%S"

### return current timestamp as string in common timestamp format
def current_str():
    return datetime.now().strftime(TIMESTAMP_FORMAT_STRING)

