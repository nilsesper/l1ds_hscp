from lib.python import console
from lib.python import path
from lib.python import arguments
from lib.python import cms_dbs
_relative_script_path = path.relative_script_path(scriptfile=__file__)
console.header(relative_script_path=_relative_script_path)

import json
import re
import urllib.request

### Find run ranges for a dataset, such that each crab task stays below the crab limit of 10000 jobs.
### The number of jobs is calculated in the same way as crab does it for splitting = "Automatic":
###   events per job = 0.75 * minutes * 60 * throughput   (CRABServer: TaskWorker/Actions/PreDAG.py)
###   lumisections are filled into jobs until this is reached   (WMCore: JobSplitting/EventAwareLumiBased.py)

#######################################################

parser = arguments.Parser(add_defaults=True)
parser.add(long="dataset", type="str", required=True, help="das name of the dataset", )
parser.add(long="lumi_mask", type="str", required=True, help="url or path of the lumi mask json (e.g. golden json)", )
parser.add(long="throughput", type="float", required=True, help="events per second of one job, see 'average throughput' in crab status of an earlier task", )
parser.add(long="max_jobs", type="int", required=False, default=8000, help="maximum number of jobs per task, crab limit is 10000", )
parser.add(long="minutes", type="int", required=False, default=480, help="target job runtime = config.Data.unitsPerJob, crab default is 480", )
args = parser.parse()

verbose = args.verbosity

if not 1 <= args.max_jobs <= 10000:
    console.error("--max_jobs must be between 1 and 10000 (crab limit)")
if not 180 <= args.minutes <= 2700:
    console.error("--minutes must be between 180 and 2700 (crab limits)")
if args.throughput <= 0:
    console.error("--throughput must be larger than 0")

events_per_job = int(int(0.75 * args.minutes) * args.throughput * 60)

#######################################################

### load lumi mask from url or local file, return {run: set of good lumisections}
def load_lumi_mask(*, source):
    if source.startswith("http"):
        with urllib.request.urlopen(source) as response:
            mask = json.load(response)
    else:
        with open(path.exists_asfile(filepath=source), "r") as mask_file:
            mask = json.load(mask_file)
    return {int(run): {lumi for first, last in blocks for lumi in range(first, last+1)} for run, blocks in mask.items()}

### get all valid files of the dataset from dbs, return list of {"events": number of events, "lumis": {run: [lumisections]}}
def load_files(*, dataset):
    files = {}
    blocks = set()
    for file_obj in cms_dbs.api.listFiles(dataset=dataset, detail=True):
        if file_obj["is_file_valid"]:
            files[file_obj["logical_file_name"]] = {"events": file_obj["event_count"], "lumis": {}}
            blocks.add(file_obj["block_name"])
    if len(files) == 0:
        console.error(f"no valid files found in dataset {dataset}")
    console.out(f"found {len(files)} files in {len(blocks)} blocks")
    for i_block, block in enumerate(sorted(blocks)):
        if i_block % 50 == 0:
            console.out(f"loading lumisections of block {i_block+1} / {len(blocks)}")
        for lumi_obj in cms_dbs.api.listFileLumis(block_name=block):
            if lumi_obj["logical_file_name"] in files:
                lumis = files[lumi_obj["logical_file_name"]]["lumis"]
                lumis.setdefault(lumi_obj["run_num"], []).extend(lumi_obj["lumi_section_num"])
    ### crab sorts the files by their lowest run number
    return sorted([f for f in files.values() if len(f["lumis"]) > 0], key=lambda f: min(f["lumis"]))

### count the jobs crab would create for the runs first_run to last_run, return number of jobs and of lumisections
def count_jobs(*, files, mask, first_run, last_run):
    n_jobs = 0
    used_lumis = set()
    lumis_in_job = 0
    events_in_job = 0
    for f in files:
        good_lumis = [(run, lumi) for run in sorted(f["lumis"]) if first_run <= run <= last_run and run in mask
                      for lumi in sorted(f["lumis"][run]) if lumi in mask[run]]
        if len(good_lumis) == 0:
            continue
        n_lumis_in_file = sum(len(lumis) for lumis in f["lumis"].values())
        events_per_lumi = int(round(f["events"] / n_lumis_in_file))
        ### number of lumisections that fit into a new job / into the rest of the current job
        if events_per_lumi > 0:
            max_lumis_new_job = max(events_per_job // events_per_lumi, 1)
            max_lumis = max(lumis_in_job + max(events_per_job - events_in_job, 0) // events_per_lumi, 1)
        else:
            max_lumis_new_job = n_lumis_in_file
            max_lumis = max(lumis_in_job + n_lumis_in_file, 1)
        lumis_from_file = 0
        for run_lumi in good_lumis:
            ### a lumisection which is split over several files is only counted once
            if run_lumi in used_lumis:
                continue
            used_lumis.add(run_lumi)
            ### start a new job if there is none yet, or if the current one is full
            if n_jobs == 0 or lumis_in_job == max_lumis:
                n_jobs += 1
                lumis_in_job = 0
                lumis_from_file = 0
                events_in_job = 0
                max_lumis = max_lumis_new_job
            lumis_in_job += 1
            lumis_from_file += 1
        events_in_job += events_per_lumi * lumis_from_file
    return n_jobs, len(used_lumis)

### group consecutive runs into parts with at most max_jobs jobs, return list of lists of runs
def group_runs(*, jobs_per_run, max_jobs):
    parts = [[]]
    n_jobs = 0
    for run in sorted(jobs_per_run):
        if len(parts[-1]) > 0 and n_jobs + jobs_per_run[run] > max_jobs:
            parts.append([])
            n_jobs = 0
        parts[-1].append(run)
        n_jobs += jobs_per_run[run]
    return parts

#######################################################

mask = load_lumi_mask(source=args.lumi_mask)
files = load_files(dataset=args.dataset)

###### count jobs per run
files_per_run = {}
for f in files:
    for run in f["lumis"]:
        files_per_run.setdefault(run, []).append(f)
jobs_per_run = {}
for run in sorted(files_per_run):
    n_jobs, _ = count_jobs(files=files_per_run[run], mask=mask, first_run=run, last_run=run)
    if n_jobs > 0:
        jobs_per_run[run] = n_jobs
if len(jobs_per_run) == 0:
    console.error("dataset and lumi mask have no lumisections in common, there is nothing to process")
largest_run = max(jobs_per_run, key=jobs_per_run.get)
if jobs_per_run[largest_run] > args.max_jobs:
    console.error(f"run {largest_run} alone needs {jobs_per_run[largest_run]} jobs, use a larger --minutes")

###### find the smallest number of parts, then make the parts as equal in size as possible
n_parts = len(group_runs(jobs_per_run=jobs_per_run, max_jobs=args.max_jobs))
low, high = jobs_per_run[largest_run], args.max_jobs
while low < high:
    middle = (low + high) // 2
    if len(group_runs(jobs_per_run=jobs_per_run, max_jobs=middle)) <= n_parts:
        high = middle
    else:
        low = middle + 1
parts = group_runs(jobs_per_run=jobs_per_run, max_jobs=high)
###### make the run ranges consecutive, from the first to the last run of the dataset
first_runs = [min(files_per_run)] + [runs[0] for runs in parts[1:]]
last_runs = [first_run - 1 for first_run in first_runs[1:]] + [max(files_per_run)]
run_ranges = list(zip(first_runs, last_runs))

###### print result
n_jobs, n_lumis = count_jobs(files=files, mask=mask, first_run=first_runs[0], last_run=last_runs[-1])
console.out(f"events per job = {events_per_job}")
console.out(f"full dataset: runs {first_runs[0]}-{last_runs[-1]}, {n_lumis} lumisections, {n_jobs} jobs")
console.out(f"split into {len(run_ranges)} parts:")
n_lumis_parts = 0
for first_run, last_run in run_ranges:
    n_jobs_part, n_lumis_part = count_jobs(files=files, mask=mask, first_run=first_run, last_run=last_run)
    n_lumis_parts += n_lumis_part
    console.out(f"  runs {first_run}-{last_run}: {n_lumis_part} lumisections, {n_jobs_part} jobs")

###### print entries for input_cfg.yaml, e.g. /L1ScoutingSelection/Run2025G-v1/L1SCOUT -> ScoutingSelection_2025G
primary, processed = args.dataset.split("/")[1:3]
label = f"{re.sub('^L1', '', primary)}_{re.sub('^Run', '', processed).split('-')[0]}"
print()
print(f'# data_type: "data"')
print(f'# input_das_name: "{args.dataset}"')
print(f'# input_lumi_mask: "{args.lumi_mask}"')
for first_run, last_run in run_ranges:
    print(f'# data_label: "{label}_{first_run}-{last_run}"')
    print(f'# input_run_range: "{first_run}-{last_run}"')
print()
if args.minutes != 480:
    console.out(f"set config.Data.unitsPerJob = {args.minutes} in data_crab_cfg.py, otherwise crab uses 480")

#######################################################

console.footer()

