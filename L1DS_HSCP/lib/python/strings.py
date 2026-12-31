
from lib.python import console

import re

#######################################################

### replace multiple specific substrings in file if possible with the specified replacements
# content: one large string as file content
# wildcards: {wildcard: meaning / replacement value}
def replace_multiple(*, content, replacements, verbose=1):
    new_content = content
    counter = 0
    for wildcard, wildcard_replacement in replacements.items():
        counter += new_content.count(wildcard)
        new_content = new_content.replace(wildcard, wildcard_replacement)
    if verbose >= 1:
        console.out(f"replaced {counter} substrings")
    return new_content, counter

### remove the invisible color codes of the terminal from a string, and the \r at the end of the lines
def remove_colors(*, content):
    return re.sub(r"\x1b\[[0-9;]*m", "", content).replace("\r", "")

