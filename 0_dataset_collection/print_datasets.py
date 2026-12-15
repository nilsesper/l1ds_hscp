
from l1ds_hscp_tools import console
from l1ds_hscp_tools import cms_dbs

#######################################################

console.out("[green][bold]all l1 scouting datasets in cms dbs:[/green][/bold]")
console.out(cms_dbs.api.listDatasets(dataset='/L1Scouting*/Run20*/L1SCOUT'))

