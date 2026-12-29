
from lib.python import console
from lib.python import path
from lib.python import cms_dbs
from lib.python import arguments
_relative_script_path = path.relative_script_path(scriptfile=__file__)
console.header(relative_script_path=_relative_script_path)

#######################################################

parser = arguments.Parser(add_defaults=True)
parser.add(long="dataset", type="str", required=True, help="dataset name from dbs", )
args = parser.parse()

dataset_name = args.dataset

#######################################################

run_range = cms_dbs.run_range(dataset=dataset_name)
console.out(f"the dataset {dataset_name} includes the following run (min,max) range: {run_range}")

#######################################################

console.footer()
