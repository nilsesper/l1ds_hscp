
from lib.python import console
from lib.python import path
from lib.python import arguments
from lib.python import root
from lib.python import constants
_relative_script_path = path.relative_script_path(scriptfile=__file__)
console.header(relative_script_path=_relative_script_path)

from REKBMTF_FRANCESCO.src.constants import REKBMTF_FRANCESCO
from SKIMMING_NILS.src.constants import SKIMMING_NILS
import SKIMMING_NILS.src.logic as skimming_logic

import awkward as ak
import numpy as np
import numba as nb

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
    input_format = REKBMTF_FRANCESCO.OUTPUT_DATA
    output_cols = SKIMMING_NILS.OUTPUT_DATA.COLUMNS
elif data_type == "sim":
    input_format = REKBMTF_FRANCESCO.OUTPUT_SIM
    output_cols = SKIMMING_NILS.OUTPUT_SIM.COLUMNS

###### process one chunk of events, and write the selected events into output, and reduce the output size to the number of filled events
def process_chunk(*, events, tracks, output_cols):
    ### prepare output, one row per event, all columns filled with their default values
    output = np.empty(len(events), dtype=[(name, dtype) for name, (dtype, default) in output_cols.items()])
    for name, (dtype, default) in output_cols.items():
        output[name] = default
    ### loop over events, use numba for fast event-looping
    if data_type == "data":
        n_selected = skimming_logic.skim_events_data(events=events, tracks=tracks, output=output)
    elif data_type == "sim":
        n_selected = skimming_logic.skim_events_sim(events=events, tracks=tracks, output=output)
    ### collect output
    output = output[:n_selected].copy()  # drop the unused rows, to save memory
    skimmed = {name: output[name] for name in output_cols}
    return skimmed

#######################################################

###### prepare the column names
### event columns have the same name in the file, e.g. run
event_cols = list(input_format.EVENT_COLUMNS)
### track columns have a prefix in the file, e.g. pt -> L1KBMTFSlow_pt
track_cols = {name: f"{input_format.TRACK_PREFIX}_{name}" for name in input_format.TRACK_COLUMNS}
### together they form the input columns
input_cols = event_cols + list(track_cols.values())

###### open the input file
console.out(f"open input file {input_filepath}")
input_file = root.open_file(filepath=input_filepath)
input_tree = input_file["Events"]
n_input_events = input_tree.num_entries
console.out(f"{n_input_events} events in input file")

###### loop over the input file in chunks
console.out(f"start processing the events in chunks of {args.chunk_size}")
chunks_output = []
n_chunk_events_cumulative = 0
for chunk in input_tree.iterate(input_cols, step_size=args.chunk_size, library="ak"):
    ### get relevant data from event
    chunk_events = chunk[event_cols]
    chunk_tracks = ak.zip({name: chunk[col] for name, col in track_cols.items()})
    ### log status
    n_chunk_events = len(chunk_events['run'])
    console.out2(f"processing events {n_chunk_events_cumulative}-{n_chunk_events_cumulative + n_chunk_events}")
    ### process chunk events
    chunk_output = process_chunk(events=chunk_events, tracks=chunk_tracks, output_cols=output_cols)
    ### temporarily store chunk output
    chunks_output.append(chunk_output)
    ### keep track of the already processed events
    n_chunk_events_cumulative += n_chunk_events
console.out(f"done processing the events")

###### join the chunks
console.out(f"collecting the output")
output = {name: np.concatenate([chunk_output[name] for chunk_output in chunks_output]) for name in output_cols}
n_output_events = len(output['run'])
console.out(f"{n_output_events} events after processing")

###### store output root file
console.out(f"writing to file {output_filepath}")
root.write_flat_dict_to_file(filepath=output_filepath, dict=output)

#######################################################

console.footer()
