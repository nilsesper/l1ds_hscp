
from lib.python import console
from lib.python import path
from lib.python import file
from lib.python import arguments
from lib.python import cms_dbs
_relative_script_path = path.find_relative_script_path(scriptfile=__file__)
console.header(relative_script_path=_relative_script_path)

import json

#######################################################

parser = arguments.Parser(add_defaults=True)
parser.add(long="dataset", type="str", required=True, default="/L1Scouting*/Run20*/L1SCOUT", help="dataset name (potentially including wildcards) that should be queried", )
args = parser.parse()

verbose = args.verbosity
dataset_query = args.dataset
# example dataset_query values:
#   "/L1Scouting/Run2024A-v1/L1SCOUT"
#   "/L1Scouting*/Run20*/L1SCOUT"

#######################################################

DATASET_INFO_FILE_NAME = "dataset-info_{}.json"
dataset_info = {}
# structure of dataset_info:
# {
#     n_runs: 0
#     n_files: 0
#     n_events: 0
#     runs: {
#         run_num:
#             n_files: 0
#             n_events: 0 
#             files: {
#                 logical_file_name: {
#                     n_events: 0
#                 }
#             }
#         }
#     }
# }

console.out(f"starting query for dataset wildcard = {dataset_query}")
console.out("")

if len(dataset_query) == 0:
    console.error("invalid dataset query")

dataset_objs = cms_dbs.api.listDatasets(dataset=dataset_query)
if not dataset_objs:
    console.error(f"no dataset found for query {dataset_query}")

n_datasets = len(dataset_objs)

for i_dataset, dataset_obj in enumerate(dataset_objs):
    dataset_name = dataset_obj["dataset"]
    console.out(f"query {i_dataset+1} / {n_datasets} ({(i_dataset+1)/n_datasets*100:.2f} %)")
    console.out(f"dataset name = {dataset_name}")

    dataset_info[dataset_name] = {"runs": {}, "n_runs": 0, "n_files": 0, "n_events": 0, }

    summary = cms_dbs.api.listFileSummaries(dataset=dataset_name)[0]
    n_events = summary["num_event"]
    n_blocks = summary["num_block"]
    n_files = summary["num_file"]
    n_lumis = summary["num_lumi"]
    if verbose >= 1:
        console.out(f"dataset summary = {summary}")

    _n_blocks = len(cms_dbs.api.listBlocks(dataset=dataset_name))

    file_names = set()
    lumis = set() # (run, lumi) pairs
    _n_events = 0
    for dataset_run_obj in cms_dbs.api.listRuns(dataset=dataset_name):

        for run_num in dataset_run_obj["run_num"]:

            dataset_info[dataset_name]["runs"][run_num] = {"files": {}, "n_files": 0, "n_events": 0, }
            dataset_info[dataset_name]["n_runs"] += 1

            for file_obj in cms_dbs.api.listFileArray(dataset=dataset_name, run_num=run_num, detail=True):
                logical_file_name = file_obj["logical_file_name"]
                file_names.add(logical_file_name)

                dataset_info[dataset_name]["runs"][run_num]["files"][logical_file_name] = { "n_events": 0, }
                dataset_info[dataset_name]["runs"][run_num]["n_files"] += 1
                dataset_info[dataset_name]["n_files"] += 1

                for lumi_obj in cms_dbs.api.listFileLumis(logical_file_name=logical_file_name):
                    run = lumi_obj["run_num"]
                    if run != run_num:
                        console.out(f"[red]the files of run = {run_num} should have only events from this run as well, not from run = {run}[/red]")
                    lumi_list = lumi_obj["lumi_section_num"]
                    count_list = lumi_obj["event_count"]

                    for i_lumi in range(len(lumi_list)):
                        lumi = lumi_list[i_lumi]
                        count = count_list[i_lumi]
                        lumis.add((run, lumi))
                        _n_events += count

                        dataset_info[dataset_name]["runs"][run_num]["files"][logical_file_name]["n_events"] += count
                        dataset_info[dataset_name]["runs"][run_num]["n_events"] += count
                        dataset_info[dataset_name]["n_events"] += count

    _n_files = len(file_names)
    _n_lumis = len(lumis)
    runs = list(set([lumi[0] for lumi in lumis]))
    _n_runs = len(runs)

    ### assert correct content
    if n_events != _n_events:
        console.out(f"[red]n_events = {n_events} from dataset file summary does not match n_events = {_n_events} from all found files[/red]")
    if n_blocks != _n_blocks:
        console.out(f"[red]n_blocks = {n_blocks} from dataset file summary does not match n_blocks = {_n_blocks} from all found files[/red]")
    if n_files != _n_files:
        console.out(f"[red]n_files = {n_files} from dataset file summary does not match n_files = {_n_files} from all found files[/red]")
    if n_lumis != _n_lumis:
        console.out(f"[red]n_lumis = {n_lumis} from dataset file summary does not match n_lumis = {_n_lumis} from all found files[/red]")

    ### print summary
    if verbose >= 1:
        console.out(f"query result: n_events = {_n_events}, n_blocks = {_n_blocks}, n_runs = {_n_runs}, n_files = {_n_files}, n_lumis = {_n_lumis}")
    console.out("")

### prepare json string
console.out("creating json string")
dataset_info_json = json.dumps(dataset_info, indent=4)

### prepare output file name
identifier_string = dataset_query
# remove leading slash
if identifier_string[0] == "/" and len(identifier_string) > 1:
    identifier_string = identifier_string[1:]
# make string safe
identifier_string = path.make_safe_name(identifier_string)
# merge identifier string with filename template
dataset_info_filename = DATASET_INFO_FILE_NAME.format(identifier_string)

## store file
console.out(f"writing dataset info file as {dataset_info_filename}")
file.write(filepath=dataset_info_filename, data=dataset_info_json, verbose=verbose)

#######################################################

console.footer()
