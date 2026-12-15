
import re

# return safe file system (file / directory name) string from unsafe string
def make_safe(s):
    return re.sub(r"[/\\?%*:|\"<>\x7F\x00-\x1F]", "-", s)

