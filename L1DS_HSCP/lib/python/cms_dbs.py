
from dbs.apis.dbsClient import DbsApi

ADDRESS = 'https://cmsweb.cern.ch/dbs/prod/global/DBSReader'

api = DbsApi(ADDRESS)

### return sorted list of all run numbers in a dataset (exact name, no wildcards)
def runs(*, dataset):
    return sorted(run for obj in api.listRuns(dataset=dataset) for run in obj["run_num"])

### return run range (min, max) in a dataset
def run_range(*, dataset):
    run_list = runs(dataset=dataset)
    min_max = f"{run_list[0]}-{run_list[-1]}"
    return min_max

