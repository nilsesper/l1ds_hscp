
from lib.python import console
from lib.python import path

#######################################################

### write to local file
def write(*, filepath, data, verbose=1):
    if verbose >= 1:
        console.out(f"writing to file {filepath}")
    with open(filepath, 'w') as file:
        file.write(data)
    if verbose >= 1:
        console.out(f"done writing to file")

### load from local file
def load(*, filepath, verbose=1):
    filepath = path.exists_asfile(filepath)
    if verbose >= 1:
        console.out(f"reading from file {filepath}")
    with open(filepath, "r") as file:
        content = str(file.read())
    if verbose >= 1:
        console.out(f"done reading from file")
    return content

