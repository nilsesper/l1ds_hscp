
from SKIMMING_NILS.src.constants import SKIMMING_NILS
import SKIMMING_NILS.src.logic as skimming_logic

import numba as nb

#######################################################

### numba can not use classes, therefore copy the value into a normal variable
_DELTA_R_MIN_TRACKS = SKIMMING_NILS.DELTA_R_MIN_TRACKS
_INTERNAL_DEFAULT_INDEX = SKIMMING_NILS.INTERNAL_DEFAULT_INDEX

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
        i_best, best_bxspread, best_nstub, best_pt = skimming_logic.find_best_track(event_tracks)
        ###### find the second best track
        i_second_best, second_best_bxspread, second_best_nstub, second_best_pt = skimming_logic.find_second_best_track(event_tracks, i_best)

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
            firstbx1, bxspread1 = skimming_logic.get_firstbx_bxspread(track=track1)
            stationspread1 = skimming_logic.get_stationspread(track=track1)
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
            firstbx2, bxspread2 = skimming_logic.get_firstbx_bxspread(track=track2)
            stationspread2 = skimming_logic.get_stationspread(track=track2)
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

        ### missing energy (met) in the bx of the first stub of the best track, and in the 5 bxs before
        if i_best != _INTERNAL_DEFAULT_INDEX:
            track1 = event_tracks[i_best]
            row.met_bx0 = skimming_logic.get_met(track1, firstbx1, 0)
            row.met_bxm1 = skimming_logic.get_met(track1, firstbx1, 1)
            row.met_bxm2 = skimming_logic.get_met(track1, firstbx1, 2)
            row.met_bxm3 = skimming_logic.get_met(track1, firstbx1, 3)
            row.met_bxm4 = skimming_logic.get_met(track1, firstbx1, 4)
            row.met_bxm5 = skimming_logic.get_met(track1, firstbx1, 5)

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
            firstbx, bxspread = skimming_logic.get_firstbx_bxspread(track=track)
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
        firstbx1, bxspread1 = skimming_logic.get_firstbx_bxspread(track=track1)
        stationspread1 = skimming_logic.get_stationspread(track=track1)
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
        firstbx2, bxspread2 = gskimming_logic.et_firstbx_bxspread(track=track2)
        stationspread2 = skimming_logic.get_stationspread(track=track2)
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


