
from lib.python import bash
from lib.python import path
from lib.python import strings

#######################################################

### return the id of the current git commit, with "-dirty" at the end if there are changes which are not committed yet
def current_commit():
    _, output = bash.run(command=f"git -C {path.base_path()} describe --always --dirty --abbrev=40 --exclude=*", verbose=0)
    return strings.remove_colors(content=output).strip()

