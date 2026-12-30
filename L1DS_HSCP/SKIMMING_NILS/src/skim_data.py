
from lib.python import console
from lib.python import path
from lib.python import arguments
from lib.python import root
from lib.python import constants
_relative_script_path = path.relative_script_path(scriptfile=__file__)
console.header(relative_script_path=_relative_script_path)

from REKBMTF_FRANCESCO.constants import REKBMTF_FRANCESCO
from SKIMMING_NILS.constants import SKIMMING_NILS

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
    input_format = constants.REKBMTF_FRANCESCO.OUTPUT_DATA
    output_cols = constants.SKIMMING_NILS.OUTPUT_DATA.COLUMNS
elif data_type == "sim":
    input_format = constants.REKBMTF_FRANCESCO.OUTPUT_SIM
    output_cols = constants.SKIMMING_NILS.OUTPUT_SIM.COLUMNS

#######################################################
###### loop over all events, and write the selected ones into output
# output: numpy array with one row per event, and all output columns -> passed as reference, the function is writing into it
# returns: number of selected events
@nb.njit
def loop_events(events, tracks, output):
    n_selected = 0

    ### loop over each event, i.e. each bunch crossing where the KBMTF algorithm has run
    for i_event in range(len(events)):
        event = events[i_event]
        event_tracks = tracks[i_event]

        ### find the best track: largest bx spread, then most stubs, then largest pt (in full GeV)
        i_best = -1
        # the track tuple used here for ranking is (bx_spread, nstub, pt)
        best = (-1, -1, -1)
        # loop over each track and iteratively find the best one
        for i_track in range(len(event_tracks)):
            track = event_tracks[i_track]
            # determine first bx and bxspread
            firstbx, bxspread = get_firstbx_bxspread(track=track)
            # tuple comparison works lexicographical, i.e. considering the elements in order. if the first elements are equal, compare the next one, etc.
            # therefore, it reproduces the original skimming logic in c++ from cecile, because we use the track tuple (bx_spread, nstub, pt)
            current = (int(bxspread), int(track.nStub), int(track.pt))
            if current > best:
                i_best = i_track
                best = current

        ### only keep events, where the best track has stubs in more than one bx
        if i_best == -1 or best[0] == 0:
            continue

        # *** if the program arrived here, the event should be kept ***

        ### collect all relevant information
        track1 = event_tracks[i_best]
        firstbx1, bxspread1 = get_firstbx_bxspread(track=track1)
        stationspread1 = get_stationspread(track=track1)

        ### fill the output object row -> output object is passed to the function as reference, the function is writing into it
        row = output[n_selected]
        # general event info
        row.run = event.run
        row.luminosityBlock = event.luminosityBlock
        row.orbitNumber = event.orbitNumber
        row.bunchCrossing = event.bunchCrossing
        # first (best) track
        row.idx1 = i_best
        row.firstbx1 = firstbx1
        row.bxspread1 = bxspread1
        row.stationspread1 = stationspread1
        row.nstub1 = track1.nStub
        row.pt1 = track1.pt
        row.eta1 = track1.eta
        # second (second-best) track

        # keep track of selected events in order to reduce the output data object to the correct size later, for now it has to be fixed size because of the numba implementation
        n_selected += 1
    return n_selected

### skim one chunk of events
def skim(*, events, tracks, output_cols):
    ### prepare empty output
    output = np.zeros(len(events), dtype=list(output_cols.items()))
    ### loop over events, use numba for fast event-looping
    n_selected = loop_events(events, tracks, output)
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
    chunk_output = skim(events=chunk_events, tracks=chunk_tracks, output_cols=output_cols)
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

#######################################################

console.footer()
