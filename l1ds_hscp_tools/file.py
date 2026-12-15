
from l1ds_hscp_tools import console

import os

#######################################################

### write data to file
def write(*, filepath, data, verbose=1):
    if verbose >= 1:
        console.error(f"writing data to file {filepath}")
    with open(filepath, 'w') as file:
        file.write(data)
    if verbose >= 1:
        console.error(f"done writing to file")

### check if file exists already
def exists(filepath):
    return os.path.isfile(filepath)

