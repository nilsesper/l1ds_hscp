
from SKIMMING_NILS.src.constants import SKIMMING_NILS

import numpy as np
import awkward as ak
import numba as nb

#######################################################

### numba can not use classes, therefore copy the value into a normal variable
_DELTA_R_MIN_TRACKS = SKIMMING_NILS.DELTA_R_MIN_TRACKS
_INTERNAL_DEFAULT_INDEX = 99

#######################################################
###### logic for selection and calculation of higher-level quantities

###### firstbx (earliest bx) and bxspread (stub bxs relative to first bx) of one track
# there are 2-4 stubs per track
# the non-existing 3rd and 4th stubs have the default value bx=-99
# the stubs are ordered from the outermost to the innermost station
### example:
#         stations outer ----> inner (but if < 4 stubs, not all stations are hit ofc)
# - 4 stubs in bxs [702,701,701,700] yields the firstbx=700, bxspread=2110
@nb.njit
def get_firstbx_bxspread(track):
    stub_bxs = (track.s1Bx, track.s2Bx, track.s3Bx, track.s4Bx)

    ### firstbx: minimum bx of all stubs of the track (not relative, but absolute bx value)
    firstbx = stub_bxs[0]
    for i_stub in range(track.nStub):
        firstbx = min(firstbx, stub_bxs[i_stub])

    ### bxspread: 1000 * (stub1.bx - firstbx) + 100 * (stub2.bx - firstbx) + 10 * (stub3.bx - firstbx) + 1 * (stub4.bx - firstbx)
    ### summarizes information about the stub timing of the 2-4 stubs of the track
    # the non-existing 3rd and 4th stubs have the default bxspread digits 0
    # because of inner order of kbmtf algo, the stub order is always outer station -> inner station
    # therefore a good track coming from the interaction point has outer bx >= inner bx
    bxspread = 0
    digit = (1000, 100, 10, 1)
    for i_stub in range(track.nStub):
        bxspread += digit[i_stub] * (stub_bxs[i_stub] - firstbx)

    return firstbx, bxspread

###### stationspread (stub stations) of one track
# summarizes which stations the 2-4 stubs of the track are in
# the non-existing 3rd and 4th stubs have the default value station=-1, therefore only loop over the existing stubs
### example:
# - 4 stubs in stations [4,3,2,1] yields stationspread=4321
# - 2 stubs in stations [3,1]     yields stationspread=3100
@nb.njit
def get_stationspread(track):
    stub_stations = (track.s1Station, track.s2Station, track.s3Station, track.s4Station)

    stationspread = 0
    digit = (1000, 100, 10, 1)
    for i_stub in range(track.nStub):
        stationspread += digit[i_stub] * stub_stations[i_stub]
    
    return stationspread

###### angular distance delta R between two tracks
@nb.njit
def get_delta_r(track_a, track_b):
    delta_eta = float(track_a.eta) - float(track_b.eta)
    delta_phi = float(track_a.phi) - float(track_b.phi)
    # phi is an angle, therefore bring the difference into the range [-pi, pi)
    delta_phi = (delta_phi + np.pi) % (2 * np.pi) - np.pi
    # calculate distance delta R
    delta_r = np.sqrt(delta_eta**2 + delta_phi**2)
    return delta_r

###### find the best track in the event: largest bx spread, then most stubs, then largest pt (in full GeV)
@nb.njit
def find_best_track(tracks):
    i_best = _INTERNAL_DEFAULT_INDEX
    # the track tuple used here for ranking is (bx_spread, nstub, pt)
    best = (-1, -1, -1)
    # loop over each track and iteratively find the best one
    for i_track in range(len(tracks)):
        track = tracks[i_track]
        # determine first bx and bxspread
        firstbx, bxspread = get_firstbx_bxspread(track=track)
        # tuple comparison works lexicographical, i.e. considering the elements in order. if the first elements are equal, compare the next one, etc.
        # therefore, it reproduces the original skimming logic in c++ from cecile, because we use the track tuple (bx_spread, nstub, pt)
        current = (int(bxspread), int(track.nStub), int(track.pt))
        if current > best:
            i_best = i_track
            best = current
    ### return best track index and other best track quantities
    best_bxspread, best_nstub, best_pt = best
    return i_best, best_bxspread, best_nstub, best_pt

###### find the second best track in the event: same ranking as for the best track, but only consider tracks with delta R > 0.1 to the best track
# i_best: index of the best track, has to exist (not _INTERNAL_DEFAULT_INDEX)
@nb.njit
def find_second_best_track(tracks, i_best):
    i_second_best = _INTERNAL_DEFAULT_INDEX
    # the track tuple used here for ranking is (bx_spread, nstub, pt)
    second_best = (-1, -1, -1)
    # only loop if first track was found
    if i_best != _INTERNAL_DEFAULT_INDEX:
        best_track = tracks[i_best]
        # loop over each track and iteratively find the second best one
        for i_track in range(len(tracks)):
            track = tracks[i_track]
            # skip best track (first and second best track must never be similar, no matter the delta R cut specified below)
            if i_track == i_best:
                continue
            # skip tracks which are too close to the best track
            delta_r_to_best = get_delta_r(track, best_track)
            if delta_r_to_best <= _DELTA_R_MIN_TRACKS:
                continue
            firstbx, bxspread = get_firstbx_bxspread(track=track)
            current = (int(bxspread), int(track.nStub), int(track.pt))
            if current > second_best:
                i_second_best = i_track
                second_best = current
    second_best_bxspread, second_best_nstub, second_best_pt = second_best
    return i_second_best, second_best_bxspread, second_best_nstub, second_best_pt

#######################################################
###### event loop with output passed as reference
# events, tracks: objects from current event read from input file
# output: numpy array with one row per event, and all output columns -> passed as reference, the function is writing into it
# data_type: "data" or "sim"
# returns: number of selected events

#################################
###### for data files, with the keys as specified in SKIMMING_NILS/src/constants.py in OUTPUT_DATA
@nb.njit
def skim_events_data(events, tracks, output):
    n_selected = 0

    ###### loop over each event, i.e. each bunch crossing where the KBMTF algorithm has run
    for i_event in range(len(events)):
        event = events[i_event]
        event_tracks = tracks[i_event]

        ###### find the best track
        i_best, best_bxspread, best_nstub, best_pt = find_best_track(event_tracks)
        ###### find the second best track
        i_second_best, second_best_bxspread, second_best_nstub, second_best_pt = find_second_best_track(event_tracks, i_best)

        ###### apply implicit cuts here
        # ### only keep events with at least one track
        # if i_best == _INTERNAL_DEFAULT_INDEX:
        #     continue
        # ### only keep events with tracks over at least 2 bxs
        # if best_bxspread == 0:
        #     continue

        # *** if the program arrived here, the event should be kept in the output ***

        ###### fill the output object row -> output object is passed to the function as reference, the function is writing into it
        row = output[n_selected]

        ### basic event info
        row.run = event.run
        row.luminosityBlock = event.luminosityBlock
        row.orbitNumber = event.orbitNumber
        row.bunchCrossing = event.bunchCrossing

        ### auxiliary event info
        row.is_colliding = False
        row.is_earlier_colliding = False

        ### first (best) track if available, else the default values stay
        if i_best != _INTERNAL_DEFAULT_INDEX:
            track1 = event_tracks[i_best]
            firstbx1, bxspread1 = get_firstbx_bxspread(track=track1)
            stationspread1 = get_stationspread(track=track1)
            row.idx1 = i_best
            row.firstbx1 = firstbx1
            row.bxspread1 = bxspread1
            row.stationspread1 = stationspread1
            row.nstub1 = track1.nStub
            row.pt1 = track1.pt
            row.eta1 = track1.eta
            row.phi1 = track1.phi
            row.qual1 = track1.hwQual
            row.charge1 = track1.hwCharge
            row.recobeta1 = track1.beta
            row.dxy1 = track1.hwDXY
            row.hwK1 = track1.hwK
            row.isL1MuMatched1 = False

        ### second (second-best) track if available, else the default values stay
        if i_second_best != _INTERNAL_DEFAULT_INDEX:
            track2 = event_tracks[i_second_best]
            firstbx2, bxspread2 = get_firstbx_bxspread(track=track2)
            stationspread2 = get_stationspread(track=track2)
            row.idx2 = i_second_best
            row.firstbx2 = firstbx2
            row.bxspread2 = bxspread2
            row.stationspread2 = stationspread2
            row.nstub2 = track2.nStub
            row.pt2 = track2.pt
            row.eta2 = track2.eta
            row.phi2 = track2.phi
            row.qual2 = track2.hwQual
            row.charge2 = track2.hwCharge
            row.recobeta2 = track2.beta
            row.dxy2 = track2.hwDXY
            row.hwK2 = track2.hwK
            row.isL1MuMatched2 = False

        ### missing energy (met) of current and last bxs
        row.met_bx0 = 0
        row.met_bxm1 = 0
        row.met_bxm2 = 0
        row.met_bxm3 = 0
        row.met_bxm4 = 0
        row.met_bxm5 = 0

        # keep track of selected events in order to reduce the output data object to the correct size later, for now it has to be fixed size because of the numba implementation
        n_selected += 1
    return n_selected



#################################
###### for simulation files, with the keys as specified in SKIMMING_NILS/src/constants.py in OUTPUT_DATA
@nb.njit
def skim_events_sim(events, tracks, output):
    n_selected = 0

    ###### loop over each event, i.e. each bunch crossing where the KBMTF algorithm has run
    for i_event in range(len(events)):
        event = events[i_event]
        event_tracks = tracks[i_event]

        ###### find the best track: largest bx spread, then most stubs, then largest pt (in full GeV)
        i_best = 99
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
        best_bxspread, best_nstub, best_pt = best

        ###### find the second best track
        i_secondbest = 99

        ###### apply implicit cuts here
        ### only keep events with at least one track
        if i_best == 99:
            continue
        ### only keep events with tracks over at least 2 bxs
        if best_bxspread == 0:
            continue

        # *** if the program arrived here, the event should be kept ***

        ###### fill the output object row -> output object is passed to the function as reference, the function is writing into it
        row = output[n_selected]

        ### basic event info
        row.run = event.run
        row.luminosityBlock = event.luminosityBlock
        row.orbitNumber = event.orbitNumber
        row.bunchCrossing = event.bunchCrossing

        ### auxiliary event info
        row.is_colliding = False
        row.is_earlier_colliding = False

        ### first (best) track
        track1 = event_tracks[i_best]
        firstbx1, bxspread1 = get_firstbx_bxspread(track=track1)
        stationspread1 = get_stationspread(track=track1)
        row.idx1 = i_best
        row.firstbx1 = firstbx1
        row.bxspread1 = bxspread1
        row.stationspread1 = stationspread1
        row.nstub1 = track1.nStub
        row.pt1 = track1.pt
        row.eta1 = track1.eta
        row.phi1 = track1.phi
        row.qual1 = track1.hwQual
        row.charge1 = track1.hwCharge
        row.recobeta1 = track1.beta
        row.dxy1 = track1.hwDXY
        row.hwK1 = track1.hwK
        row.isL1MuMatched1 = False
        row.genbeta1 = 0
        row.genpt1 = 0
        row.geneta1 = 0
        row.genPhi1 = 0
        row.genK1 = 0
        row.genCharge1 = 0
        row.genMass1 = 0
        row.genpdgID1 = 0

        ### second (second-best) track
        track2 = event_tracks[i_secondbest]
        firstbx2, bxspread2 = get_firstbx_bxspread(track=track2)
        stationspread2 = get_stationspread(track=track2)
        row.idx2 = i_secondbest
        row.firstbx2 = firstbx2
        row.bxspread2 = bxspread2
        row.stationspread2 = stationspread2
        row.nstub2 = track2.nStub
        row.pt2 = track2.pt
        row.eta2 = track2.eta
        row.phi2 = track2.phi
        row.qual2 = track2.hwQual
        row.charge2 = track2.hwCharge
        row.recobeta2 = track2.beta
        row.dxy2 = track2.hwDXY
        row.hwK2 = track2.hwK
        row.isL1MuMatched2 = False
        row.genbeta2 = 0
        row.genpt2 = 0
        row.geneta2 = 0
        row.genPhi2 = 0
        row.genK2 = 0
        row.genCharge2 = 0
        row.genMass2 = 0
        row.genpdgID2 = 0

        ### missing energy (met) of current and last bxs
        # ***

        # keep track of selected events in order to reduce the output data object to the correct size later, for now it has to be fixed size because of the numba implementation
        n_selected += 1
    return n_selected

