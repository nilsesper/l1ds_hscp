
import numpy as np
import awkward as ak
import numba as nb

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

