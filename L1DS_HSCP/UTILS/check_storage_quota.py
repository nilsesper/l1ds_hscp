
from lib.python import console
from lib.python import path
from lib.python import storage
_relative_script_path = path.relative_script_path(scriptfile=__file__)
console.header(relative_script_path=_relative_script_path)

#######################################################

for name in storage.names():
    console.out(f"{name}:")
    storage.print_quota(name=name)

#######################################################

console.footer()
