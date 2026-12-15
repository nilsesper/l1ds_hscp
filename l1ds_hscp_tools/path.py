
import re

#######################################################

FORBIDDEN_SYMBOLS = ['/', '\\', '?', '%', '*', ':', '|', '"', '<', '>', '\x7f'] + [chr(i) for i in range(0x00, 0x20)]

FORBIDDEN_RE_PATTERN = re.compile("[" + re.escape("".join(FORBIDDEN_SYMBOLS)) + "]")

# return safe file name string from unsafe string (i.e. a string that includes forbidden symbols for file names)
def make_safe_name(s):
    return FORBIDDEN_RE_PATTERN.sub("-", s)

# check if the file name string is safe (i.e. contains no forbidden symbols for file names)
def is_safe_name(s):
    return (FORBIDDEN_SYMBOLS in s)

