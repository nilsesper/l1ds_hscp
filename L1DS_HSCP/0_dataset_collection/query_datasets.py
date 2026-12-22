
from L1DS_HSCP.l1ds_hscp_tools.python import console
from L1DS_HSCP.l1ds_hscp_tools.python import cms_dbs

#######################################################

console.out("[green][bold]all l1 scouting datasets in cms dbs:[/green][/bold]")
console.out(cms_dbs.api.listDatasets(dataset='/L1Scouting*/Run20*/L1SCOUT'))

