
from SKIMMING_NILS.src.constants import SKIMMING_NILS

import numpy as np
import numba as nb

#######################################################

### numba can not use classes, therefore copy the value into a normal variable
_DELTA_R_MIN_TRACKS = SKIMMING_NILS.DELTA_R_MIN_TRACKS
_INTERNAL_DEFAULT_INDEX = SKIMMING_NILS.INTERNAL_DEFAULT_INDEX

#######################################################
###### functions to calculate higher-level quantities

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

###### missing energy (met) in the bx which is i_bx before the first stub of the track
# firstbx: bx of the first stub of the track
# the met of a track is stored relative to the bx of the track: track.met_bx0 is in track.bx, track.met_bxm1 is in track.bx-1, ...
### example:
# - track.bx=702, firstbx=700, i_bx=0 yields the met in bx 700, i.e. track.met_bxm2
# - track.bx=702, firstbx=700, i_bx=1 yields the met in bx 699, i.e. track.met_bxm3
### [!] francesco's producer only fills met_bx0 to met_bxm5, the others (met_bxm6 - met_bxm9) are always 0
# -> the met is wrong (0) if track.bx - firstbx + i_bx > 5, has to be fixed before using the met
@nb.njit
def get_met(track, firstbx, i_bx):
    mets = (track.met_bx0, track.met_bxm1, track.met_bxm2, track.met_bxm3, track.met_bxm4, track.met_bxm5, track.met_bxm6, track.met_bxm7, track.met_bxm8, track.met_bxm9)
    i_met = track.bx - firstbx + i_bx
    # not available if outside of the stored bxs, then use the met in the bx of the track (same as francesco)
    if track.bx < firstbx or i_met > 9:
        return mets[0]
    return mets[i_met]

#######################################################
###### functions to select the first and second track from the event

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


