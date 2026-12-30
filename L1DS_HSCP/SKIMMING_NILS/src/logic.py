
import numpy as np
import awkward as ak
import numba as nb

#######################################################
#######################################################
###### logic for selection and calculation of higher-level quantities

####################################
### firstbx (earliest bx) and bxspread (stub bxs relative to first bx) of one track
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

####################################
### stationspread (stub stations) of one track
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


#######################################################
#######################################################
###### event loop with output passed as reference
# output: numpy array with one row per event, and all output columns -> passed as reference, the function is writing into it
# returns: number of selected events
@nb.njit
def skim_events(events, tracks, output):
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

