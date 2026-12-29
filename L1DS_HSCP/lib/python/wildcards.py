
from lib.python import console

#######################################################

### replace wildcards (specific substriings) in file if possible with the specified wildcard replacements
# content: one large string as file content
# wildcards: {wildcard: meaning / replacement value}
def replace_wildcards(*, content, wildcards):
    new_content = content
    for wildcard, wildcard_replacement in wildcards.items():
        new_content = new_content.replace(wildcard, wildcard_replacement)
    return new_content

