
from lib.python import path
from lib.python import console
_relative_script_path = path.relative_script_path(scriptfile=__file__)
console.header(relative_script_path=_relative_script_path)

#######################################################

# from pathlib import Path
# name = "L1DS_HSCP"
# print(f"===== {name}/{str(Path(__file__).resolve()).rpartition(f'/{name}/')[2]} =====", flush=True)

console.out("test script")
console.out(f"base_path: {path.base_path()}")

#######################################################

console.footer()
