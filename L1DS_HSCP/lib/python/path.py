
from lib.python import console
from lib.python import constants

import re
import os
import pathlib
import shutil

#######################################################

FORBIDDEN_SYMBOLS = ['/', '\\', '?', '%', '*', ':', '|', '"', '<', '>', '\x7f'] + [chr(i) for i in range(0x00, 0x20)]

FORBIDDEN_RE_PATTERN = re.compile("[" + re.escape("".join(FORBIDDEN_SYMBOLS)) + "]")

### return safe file name string from unsafe string (i.e. a string that includes forbidden symbols for file names)
def make_safe_name(s):
    return FORBIDDEN_RE_PATTERN.sub("-", s)

### check if the file name string is safe (i.e. contains no forbidden symbols for file names)
def is_safe_name(s):
    return (FORBIDDEN_SYMBOLS in s)

### check if path exists already as a file
def exists_asfile(*, filepath):
    if not os.path.isfile(filepath):
        console.error(f"path {filepath} is no valid existing file")
    return filepath

### check if path exists already as a directory
def exists_asdir(*, path):
    if not os.path.isdir(path):
        console.error(f"path {path} is no valid existing directory")
    return path

### check if path where the file is exists, not the file itself (to validate an output directory of a file that is yet to be created)
def exists_as_dir_of_file(*, filepath):
    file_dir = exists_asdir(path=dir_of_file(filepath=filepath))
    return filepath

### absolute, expanded path
def expanded(*, path):
    return os.path.abspath(path)

### join path strings together
def join(*, paths):
    return os.path.join(*paths)

### return the script directory relative to the repo directory name defined at constants.COMMON.CODE_BASE_DIR ("{REPO_BASEDIR}/L1DS_HSCP/")
def relative_script_path(*, scriptfile):
    relative_script_path = str(pathlib.Path(scriptfile).resolve()).rpartition(f'/{constants.COMMON.CODE_BASE_DIR}/')[2]
    return relative_script_path

### return the absolute path of {REPO_BASEDIR}/L1DS_HSCP/, no matter which script calls it and from where
def base_path():
    return str(pathlib.Path(__file__).resolve().parents[2])

### return absolute path of the directory of the specified filepath, does not check whether the file exists
def dir_of_file(*, filepath):
    return os.path.dirname(expanded(path=filepath))

### create directory at given path (includes missing parent folders)
# exist_ok: if True, it is no error if the directory exists already
def create_directory(*, path, exist_ok=False):
    return os.makedirs(path, exist_ok=exist_ok)

### delete directory at given path, including everything inside
def delete_directory(*, path):
    shutil.rmtree(exists_asdir(path=path))

### check if there is a file at the given path, without stopping the script if not
# returns: True or False
def is_file(*, filepath):
    return os.path.isfile(filepath)

### delete file at given path
def delete_file(*, filepath):
    os.remove(exists_asfile(filepath=filepath))

### check if there is a file or a directory at the given path, without stopping the script if not
# returns: True or False
def exists(*, path):
    return os.path.exists(path)

### return the path without unnecessary parts, e.g. "DATA/STEP/." -> "DATA/STEP" (the path stays relative, in contrast to expanded)
def normalized(*, path):
    return os.path.normpath(path)

### return all files in a directory and in all its subdirectories
# returns: sorted list of paths relative to the directory, empty if the directory does not exist
def list_files(*, path):
    filepaths = []
    for subdirectory, _, filenames in os.walk(path):
        for filename in filenames:
            filepaths.append(os.path.relpath(join(paths=[subdirectory, filename]), path))
    return sorted(filepaths)

### return the size of a file in bytes
def file_size(*, filepath):
    return os.path.getsize(exists_asfile(filepath=filepath))


