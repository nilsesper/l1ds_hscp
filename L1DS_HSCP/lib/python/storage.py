
from lib.python import console
from lib.python import constants
from lib.python import path

#######################################################

### return the storage with the given name, e.g. "EOS_NESPER", stops with an error if it does not exist
# returns: Storage
def get(*, name):
    if not hasattr(constants.STORAGE, name):
        console.error(f"storage {name} is not defined in lib/python/constants/storage.py")
    return getattr(constants.STORAGE, name)

### return the path of a directory in the storage for crab (/store/...)
def store_path(*, name, directory):
    return path.join(paths=[get(name=name).store_path, directory])

### return the path of a directory in the storage on lxplus (/eos/...)
def mounted_path(*, name, directory):
    return path.join(paths=[get(name=name).mounted_path, directory])

