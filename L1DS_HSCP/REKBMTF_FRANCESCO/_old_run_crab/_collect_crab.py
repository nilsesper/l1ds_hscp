from lib.python import console
from lib.python import checks
from lib.python import path
from lib.python import file
from lib.python import arguments
from lib.python import constants
from lib.python import bash
_relative_script_path = path.relative_script_path(scriptfile=__file__)
console.header(relative_script_path=_relative_script_path)
base_path = path.base_path()

import glob
import os
import uproot

#######################################################

parser = arguments.Parser(add_defaults=True)
parser.add(long="submission", type="str", required=True, help="path to crab submission directory", )
parser.add(long="jobs", type="int", required=True, help="number of finished jobs, as shown by crab status", )
parser.add(long="size", type="float", required=False, help="maximum size of one merged file in GB", default=5., )
args = parser.parse()

submission_path = path.exists_asdir(path=path.expanded(path=args.submission))

#######################################################

PROCESSING_STEP = checks.check_valid_processing_step(processing_step="REKBMTF_FRANCESCO")

### count orbits and events in a list of files. unreadable files give an error here
def count(filepaths):
    n_orbits, n_events = 0, 0
    for filepath in filepaths:
        with uproot.open(filepath) as root_file:
            n_orbits += int(root_file["LuminosityBlocks"]["nOrbits"].array(library="np").sum())
            n_events += root_file["Events"].num_entries
    return n_orbits, n_events

###### find all output files (failed jobs are one level deeper in failed/, and are not matched)
input_filepaths = sorted(glob.glob(path.join(paths=[submission_path, "crab_output", "*", "*", "*", "[0-9]*", "output_*.root"])))
console.out(f"found {len(input_filepaths)} files, expected {args.jobs}")
if len(input_filepaths) != args.jobs:
    console.error("number of files and finished jobs is different")

###### put the files into groups, each one becomes a merged file
groups = [[]]
group_size = 0
for filepath in input_filepaths:
    size = os.path.getsize(filepath) / 1e9
    if len(groups[-1]) > 0 and group_size + size > args.size:
        groups.append([])
        group_size = 0
    groups[-1].append(filepath)
    group_size += size

###### merge each group, and compare the content before and after
merged_path = path.join(paths=[submission_path, "merged"])
path.create_directory(path=merged_path)
for i_group, group in enumerate(groups):
    filelist_filepath = path.join(paths=[merged_path, f"merged_{i_group}.txt"])
    merged_filepath = path.join(paths=[merged_path, f"merged_{i_group}.root"])
    file.write(filepath=filelist_filepath, data="\n".join(group) + "\n")

    command_str = f""
    command_str += f"source /cvmfs/cms.cern.ch/cmsset_default.sh \n"
    command_str += f"cd {base_path}/../CMSSW/{PROCESSING_STEP}/{constants.COMMON.REKBMTF_FRANCESCO_CMSSW}/src \n"
    command_str += f"cmsenv \n"
    command_str += f"hadd -ff {merged_filepath} @{filelist_filepath} \n"
    _, _ = bash.run(command=command_str, copy_env=False, live=True)

    count_before, count_after = count(group), count([merged_filepath])
    console.out(f"merged {len(group)} files: orbits, events = {count_after}")
    if count_before != count_after:
        console.error(f"content changed while merging: {count_before} before, {count_after} after")

#######################################################

console.footer()