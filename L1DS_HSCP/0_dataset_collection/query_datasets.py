
from lib.python import console
from lib.python import path
from lib.python import cms_dbs
_relative_script_path = path.find_relative_script_path(scriptfile=__file__)
console.header(relative_script_path=_relative_script_path)

#######################################################

console.out("[green][bold]all l1 scouting datasets in cms dbs:[/green][/bold]")
console.out(cms_dbs.api.listDatasets(dataset='/L1Scouting*/Run20*/L1SCOUT'))

#######################################################

console.footer()
