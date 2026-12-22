
from lib.python import path
from lib.python import console

#######################################################

# from pathlib import Path
# name = "L1DS_HSCP"
# print(f"===== {name}/{str(Path(__file__).resolve()).rpartition(f'/{name}/')[2]} =====", flush=True)

_relative_script_path = path.find_relative_script_path(scriptfile=__file__)
console.header(relative_script_path=_relative_script_path)
console.out("test script output")
console.footer()

