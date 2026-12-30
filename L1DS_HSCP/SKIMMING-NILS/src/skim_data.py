
from lib.python import console
from lib.python import path
from lib.python import arguments
from lib.python import root
from lib.python import constants
_relative_script_path = path.relative_script_path(scriptfile=__file__)
console.header(relative_script_path=_relative_script_path)

import awkward as ak
import numpy as np

#######################################################

parser = arguments.Parser(add_defaults=True)
parser.add(long="input", type="str", required=True, help="path to input root file", )
parser.add(long="output", type="str", required=True, help="path to output root file", )
parser.add(long="chunk_size", type="str", required=False, default="200 MB", help="amount of data that is loaded at once", )
args = parser.parse()

verbose = args.verbosity
input_filepath = path.exists_asfile(filepath=path.expanded(path=args.input))
output_filepath = path.exists_as_dir_of_file(filepath=path.expanded(path=args.output))

#######################################################

data_type = "data"

###### determine the input and output file format / column names
if data_type == "data":
    input_format = constants.REKBMTF_FRANCESCO.OUTPUT_DATA
    output_cols = constants.SKIMMING_NILS.OUTPUT_DATA.COLUMNS
elif data_type == "sim":
    input_format = constants.REKBMTF_FRANCESCO.OUTPUT_SIM
    output_cols = constants.SKIMMING_NILS.OUTPUT_SIM.COLUMNS

#######################################################

### skim one chunk of events
# events: event columns, e.g. events["run"], one value per event
# tracks: track columns, e.g. tracks["pt"], one list per event with one value per track
# returns: dict of flat numpy arrays, one value per selected event
def skim(*, events, tracks, output_cols):

    console.out(events["run"])
    console.out(tracks["pt"])

    n_skimmed = 0

    ###### prepare and return the output
    skimmed = {name: np.zeros(n_skimmed, dtype=dtype) for name, dtype in output_cols.items()}
    return skimmed

#######################################################

###### prepare the column names
### event columns have the same name in the file, e.g. run
event_cols = list(input_format.EVENT_COLUMNS)
### track columns have a prefix in the file, e.g. pt -> L1KBMTFSlow_pt
track_cols = {name: f"{input_format.TRACK_PREFIX}_{name}" for name in input_format.TRACK_COLUMNS}
### together they form the input columns
input_cols = event_cols + list(track_cols.values())

###### loop over the input file in chunks
console.out(f"open input file {input_filepath}")
input_file = root.open_file(filepath=input_filepath)
input_tree = input_file["Events"]
console.out(f"{input_tree.num_entries} events in input file")

chunks_skimmed = []
for chunk in input_tree.iterate(input_cols, step_size=args.chunk_size, library="ak"):
    events = chunk[event_cols]
    tracks = ak.zip({name: chunk[col] for name, col in track_cols.items()})
    chunk_skimmed = skim(events=events, tracks=tracks)
    chunks_skimmed.append(chunk_skimmed)

###### join the chunks
skimmed = {name: np.concatenate([chunk_skimmed[name] for chunk_skimmed in chunks_skimmed]) for name in output_cols}
console.out(f"skimming done")
console.out(f"{len(skimmed['run'])} events after skimming")

#######################################################

console.footer()
