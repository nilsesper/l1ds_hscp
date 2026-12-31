
from lib.python import constants

from datetime import datetime
import time

#######################################################

### return current timestamp as string in common timestamp format
def current_str():
    return datetime.now().strftime(constants.common.TIMESTAMP_FORMAT_STRING)

