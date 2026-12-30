from lib.python import console
from lib.python import path
from lib.python import arguments
_relative_script_path = path.relative_script_path(scriptfile=__file__)
console.header(relative_script_path=_relative_script_path)

import json
import awkward as ak
import numba as nb
import numpy as np
import uproot

#######################################################

### Skimming and duplicate removal of the REKBMTF output for data
### --rekbmtf francesco: reproduces ModFinalSelection_SlowData.py and RemoveDuplicate.cc
### --rekbmtf cecile:    reproduces FinalSelection_SlowData.py    and RemoveDuplicate.cc

### differences between the outputs of the REKBMTF steps
REKBMTF_VERSIONS = {
    "francesco": {
        "tracks": "L1KBMTFSlow",    # name of the track collection
        "hw_dtype": np.float32,     # type of hwDXY and hwK
        "pt_from_hwK": False,       # use the pt column
        "has_beta": True,
    },
    "cecile": {
        "tracks": "L1KBMTFSkimmed",
        "hw_dtype": np.int16,
        "pt_from_hwK": True,        # calculate the pt from hwK, see pt_from_hwK()
        "has_beta": False,
    },
}

#######################################################

parser = arguments.Parser(add_defaults=True)
parser.add(long="input", type="str", required=True, help="path to input root file", )
parser.add(long="output", type="str", required=True, help="path to output root file", )
parser.add(long="rekbmtf", type="str", required=True, help=f"which REKBMTF step produced the input: {', '.join(REKBMTF_VERSIONS)}", )
parser.add(long="filling_schemes", type="str", required=True, help="path to json file from convert_filling_schemes.py", )
parser.add(long="chunk_size", type="str", required=False, default="200 MB", help="amount of data that is loaded at once", )
args = parser.parse()

input_filepath = path.exists_asfile(filepath=args.input)
output_filepath = path.expanded(path=args.output)
if args.rekbmtf not in REKBMTF_VERSIONS:
    console.error(f"unknown argument value --rekbmtf {args.rekbmtf}, use one of {list(REKBMTF_VERSIONS)}")
rekbmtf_version = REKBMTF_VERSIONS[args.rekbmtf]

#######################################################

### name of the track collection
TRACKS = rekbmtf_version["tracks"]

### minimum delta R between first and second track
MIN_DELTA_R = 0.1

### number of bxs before the first stub that are checked for collisions
N_EARLIER_BX = 4

### two rows are the same particle, if they are closer than this
DUPLICATE_MAX_BX = 5
DUPLICATE_MAX_ETA = 0.1

### idx if there is no such track. has to be larger than any real idx, see remove_duplicates
NO_TRACK = 99

### properties of the selected tracks which are copied: output name -> (input name, output type)
TRACK_COLUMNS = {
    "nstub": ("nStub", np.int16),
    "eta": ("eta", np.float32),
    "phi": ("phi", np.float32),
    "dxy": ("hwDXY", rekbmtf_version["hw_dtype"]),
    "qual": ("hwQual", np.int16),
    "charge": ("hwCharge", np.int16),
    "hwK": ("hwK", rekbmtf_version["hw_dtype"]),
}
if rekbmtf_version["has_beta"]:
    TRACK_COLUMNS["recobeta"] = ("beta", np.float32)

### met in the bx of the track, and in the 9 bxs before
MET_COLUMNS = ["met_bx0"] + [f"met_bxm{i}" for i in range(1, 10)]
### met in the bx of the first stub and in the 5 bxs before is stored
N_MET_OUTPUT = 6

EVENT_COLUMNS = ["run", "luminosityBlock", "bunchCrossing", "orbitNumber"]
INPUT_COLUMNS = EVENT_COLUMNS + [f"{TRACKS}_{name}" for name in
    [column for column, _ in TRACK_COLUMNS.values()] + MET_COLUMNS + ["pt", "bx"]
    + [f"s{i}Bx" for i in range(1, 5)] + [f"s{i}Station" for i in range(1, 5)]]

#######################################################

### pt from the curvature hwK, only used for ceciles rekbmtf_version (same as Get_newpt in basic_sel.cpp)
def pt_from_hwK(*, hwK):
    k = hwK.astype(np.float32) - 9
    k = np.minimum(np.abs(np.where(k == 0, 1, k)), 2047).astype(np.float32) * np.float32(1.25 / 2**13)
    k = (0.8569 * k.astype(np.float64) / (1.0 + 0.1144 * k.astype(np.float64))).astype(np.float32)
    return np.clip((2.0 / k.astype(np.float64)).astype(np.float32), 8, 2000) / np.float32(2)

### bx of the first stub, and bx and station pattern, for all tracks
### the stubs are ordered from the outermost to the innermost station, each one is one digit
def stub_patterns(*, n_stub, stub_bx, stub_station):
    is_used = np.arange(4) < np.maximum(n_stub, 2)[:, None]
    digits = np.array([1000, 100, 10, 1])
    first_bx = np.where(is_used, stub_bx, np.iinfo(np.int32).max).min(axis=1)
    bx_spread = ((stub_bx - first_bx[:, None]) * digits * is_used).sum(axis=1)
    station_spread = (stub_station * digits * is_used).sum(axis=1)
    return first_bx, bx_spread, station_spread

### select the best track of one event: largest bx spread, then most stubs, then largest pt (in full GeV)
### only use tracks with a minimum distance to the track "other", if it is given
@nb.njit
def best_track(start, stop, bx_spread, n_stub, pt, eta, phi, other):
    best = -1
    for i in range(start, stop):
        if other >= 0:
            delta_phi = (phi[i] - phi[other] + np.pi) % (2 * np.pi) - np.pi
            if np.sqrt((eta[i] - eta[other])**2 + delta_phi**2) <= MIN_DELTA_R:
                continue
        if best < 0 or (bx_spread[i], n_stub[i], int(pt[i])) > (bx_spread[best], n_stub[best], int(pt[best])):
            best = i
    return best

### select up to two tracks per event, returns their positions in the track arrays, or -1
@nb.njit
def select_tracks(offsets, bx_spread, n_stub, pt, eta, phi):
    n_events = len(offsets) - 1
    first = np.full(n_events, -1, dtype=np.int64)
    second = np.full(n_events, -1, dtype=np.int64)
    for i in range(n_events):
        first[i] = best_track(offsets[i], offsets[i+1], bx_spread, n_stub, pt, eta, phi, -1)
        if first[i] >= 0:
            second[i] = best_track(offsets[i], offsets[i+1], bx_spread, n_stub, pt, eta, phi, first[i])
    return first, second

### select one row for each group of duplicates: largest bx spread, then most stubs, then smallest idx2
### the smallest idx2 prefers rows with a second track, because NO_TRACK is larger than any real idx
@nb.njit
def remove_duplicates(run, lumi, orbit, bx, eta, bx_spread, n_stub, idx2):
    keep = []
    for i in range(len(run)):
        is_duplicate = (i > 0 and run[i] == run[i-1] and lumi[i] == lumi[i-1] and orbit[i] == orbit[i-1]
            and abs(np.int64(bx[i]) - np.int64(bx[i-1])) < DUPLICATE_MAX_BX and abs(eta[i] - eta[i-1]) < DUPLICATE_MAX_ETA)
        if not is_duplicate:
            keep.append(i)
        else:
            best = keep[-1]
            if (bx_spread[i], n_stub[i], -idx2[i]) > (bx_spread[best], n_stub[best], -idx2[best]):
                keep[-1] = i
    return np.array(keep, dtype=np.int64)

### check for each event, if the bx is colliding, and if it or one of the bxs before is colliding
### runs that are not in the filling scheme map count as non-colliding
def check_colliding(*, run, bx, filling_schemes):
    is_colliding = np.zeros(len(run), dtype=bool)
    is_earlier_colliding = np.zeros(len(run), dtype=bool)
    for this_run in np.unique(run):
        scheme = filling_schemes["run_to_scheme"].get(str(this_run))
        colliding_bxs = filling_schemes["scheme_to_bx"].get(scheme, [])
        in_run = (run == this_run)
        is_colliding[in_run] = np.isin(bx[in_run], colliding_bxs)
        for i in range(N_EARLIER_BX + 1):
            is_earlier_colliding[in_run] |= np.isin(bx[in_run] - i, colliding_bxs)
    return is_colliding, is_earlier_colliding

#######################################################

### skim one chunk of events, return dict of flat arrays with one row per selected event
def skim(*, events, filling_schemes):

    ### flat arrays of all tracks, the tracks of event i are at offsets[i] to offsets[i+1]
    n_tracks = ak.to_numpy(ak.num(events[f"{TRACKS}_pt"]))
    offsets = np.concatenate([[0], np.cumsum(n_tracks)])
    def tracks(name):
        return ak.to_numpy(ak.flatten(events[f"{TRACKS}_{name}"]))

    ### pt and patterns of all tracks
    pt = pt_from_hwK(hwK=tracks("hwK")) if version["pt_from_hwK"] else tracks("pt")
    n_stub = tracks("nStub")
    stub_bx = np.stack([tracks(f"s{i}Bx") for i in range(1, 5)], axis=1).astype(np.int32)
    stub_station = np.stack([tracks(f"s{i}Station") for i in range(1, 5)], axis=1).astype(np.int32)
    first_bx, bx_spread, station_spread = stub_patterns(n_stub=n_stub, stub_bx=stub_bx, stub_station=stub_station)

    ### select up to two tracks, and only keep events with at least one track over more than one bx
    first, second = select_tracks(offsets, bx_spread, n_stub, pt, tracks("eta"), tracks("phi"))
    keep = np.zeros(len(first), dtype=bool)
    for selected in [first, second]:
        has_track = (selected >= 0)
        keep[has_track] |= (bx_spread[selected[has_track]] > 0)
    first, second = first[keep], second[keep]

    ### fill the output
    output = {name: ak.to_numpy(events[name])[keep] for name in EVENT_COLUMNS}
    for number, selected in [("1", first), ("2", second)]:
        has_track = (selected >= 0)
        ### value of the selected track, or default if there is none
        def select(values, default, dtype):
            column = np.full(len(selected), default, dtype=dtype)
            column[has_track] = values[selected[has_track]]
            return column
        output[f"idx{number}"] = np.where(has_track, selected - offsets[:-1][keep], NO_TRACK).astype(np.int32)
        output[f"bxspread{number}"] = select(bx_spread, -1, np.int32)
        output[f"stationspread{number}"] = select(station_spread, -1, np.int32)
        output[f"firstbx{number}"] = select(first_bx, -10, np.int32)
        output[f"pt{number}"] = select(pt, -99, np.float32)
        for name, (column, dtype) in TRACK_COLUMNS.items():
            output[f"{name}{number}"] = select(tracks(column), -99, dtype)

    ### the met columns are relative to the bx of the track, shift them to the bx of the first stub
    met = np.stack([tracks(name)[first] for name in MET_COLUMNS], axis=1)
    shift = tracks("bx")[first].astype(np.int64) - first_bx[first]
    for i in range(N_MET_OUTPUT):
        is_valid = (shift >= 0) & (shift + i < len(MET_COLUMNS))
        output[MET_COLUMNS[i]] = met[np.arange(len(met)), np.where(is_valid, shift + i, 0)]

    ### filling scheme
    output["is_colliding"], output["is_earlier_colliding"] = check_colliding(run=output["run"], bx=output["firstbx1"], filling_schemes=filling_schemes)
    return output

#######################################################

with open(path.exists_asfile(filepath=args.filling_schemes), "r") as json_file:
    filling_schemes = json.load(json_file)

###### skim the input file in chunks
chunks = []
n_events = 0
with uproot.open(input_filepath) as root_file:
    tree = root_file["Events"]
    for events in tree.iterate(INPUT_COLUMNS, step_size=args.chunk_size, library="ak"):
        chunks.append(skim(events=events, filling_schemes=filling_schemes))
        n_events += len(events)
        console.out(f"skimmed {n_events} / {tree.num_entries} events")
if n_events == 0:
    console.error("the input file has no events")
output = {name: np.concatenate([chunk[name] for chunk in chunks]) for name in chunks[0]}
n_skimmed = len(output["run"])

###### remove duplicates, for the full file at once, as they could be in different chunks
keep = remove_duplicates(output["run"], output["luminosityBlock"], output["orbitNumber"], output["bunchCrossing"],
    output["eta1"], output["bxspread1"], output["nstub1"], output["idx2"])
output = {name: values[keep] for name, values in output.items()}

console.out(f"events in input file:         {n_events}")
console.out(f"events after skimming:        {n_skimmed}")
console.out(f"events without duplicates:    {len(keep)}")
known_runs = np.isin(output["run"], [int(run) for run in filling_schemes["run_to_scheme"]])
if not known_runs.all():
    console.out(f"[yellow]no filling scheme for runs {np.unique(output['run'][~known_runs]).tolist()}, they count as non-colliding[/yellow]")

###### store output
console.out(f"writing to file {output_filepath}")
with uproot.recreate(output_filepath) as root_file:
    root_file.mktree("Events", {name: values.dtype for name, values in output.items()})
    root_file["Events"].extend(output)

#######################################################

console.footer()