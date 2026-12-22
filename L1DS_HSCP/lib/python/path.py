
from lib.python import console

import re
import os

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
def exists_asdir(*, dirpath):
    if not os.path.isdir(dirpath):
        console.error(f"path {dirpath} is no valid existing directory")
    return dirpath

### join path strings together
def join(*, paths):
    return os.path.join(*paths)

