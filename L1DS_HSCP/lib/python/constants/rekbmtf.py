
from types import SimpleNamespace
import numpy as np

#######################################################
###### REKBMTF-CECILE: processing step specific constants

REKBMTF_CECILE = SimpleNamespace(

    #######################################
    ### output file format for data
    OUTPUT_DATA = SimpleNamespace(
        ### output event column names and data types
        EVENT_COLUMNS = {
            "run": np.uint32,
            "luminosityBlock": np.uint32,
            "bunchCrossing": np.uint32,
            "orbitNumber": np.uint32,
        },
        ### output KBMTF track column prefix, names, and data types
        TRACK_PREFIX = "L1KBMTFSkimmed",
        TRACK_COLUMNS = {
            "pt": np.float32,
            "eta": np.float32,
            "phi": np.float32,
            "bx": np.int32,
            "hwCharge": np.int16,
            "hwQual": np.int16,
            "hwDXY": np.int16,
            "hwK": np.int16,
            "processor": np.int16,
            "ptUnconstrained": np.float32,
            "etaAtVtx": np.float32,
            "phiAtVtx": np.float32,
            "nStub": np.int16,
            ### first stub, the stubs are ordered from the outermost to the innermost station
            "s1Station": np.int16,
            "s1Sector": np.int16,
            "s1Wheel": np.int16,
            "s1HwQual": np.int16,
            "s1Bx": np.int16,
            ### second stub
            "s2Station": np.int16,
            "s2Sector": np.int16,
            "s2Wheel": np.int16,
            "s2HwQual": np.int16,
            "s2Bx": np.int16,
            ### third stub, only filled if nStub >= 3
            "s3Station": np.int16,
            "s3Sector": np.int16,
            "s3Wheel": np.int16,
            "s3HwQual": np.int16,
            "s3Bx": np.int16,
            ### fourth stub, only filled if nStub = 4
            "s4Station": np.int16,
            "s4Sector": np.int16,
            "s4Wheel": np.int16,
            "s4HwQual": np.int16,
            "s4Bx": np.int16,
            ### met in the bx of the track, and in the 9 bxs before
            "met_bx0": np.float32,
            "met_bxm1": np.float32,
            "met_bxm2": np.float32,
            "met_bxm3": np.float32,
            "met_bxm4": np.float32,
            "met_bxm5": np.float32,
            "met_bxm6": np.float32,
            "met_bxm7": np.float32,
            "met_bxm8": np.float32,
            "met_bxm9": np.float32,
        },
        ### output l1 muon (gmt) column prefix, names, and data types
        MUON_PREFIX = "SkimmedL1Mu",
        MUON_COLUMNS = {
            "pt": np.float32,
            "eta": np.float32,
            "phi": np.float32,
            "hwCharge": np.int32,       # 0 = not valid
            "hwQual": np.int32,
            "hwDXY": np.int32,
            "tfMuonIndex": np.int32,    # bmtf muons are 36-71
            "ptUnconstrained": np.float32,
            "etaAtVtx": np.float32,
            "phiAtVtx": np.float32,
        },
    ),

    #######################################
    ### output file format for simulation
    OUTPUT_SIM = SimpleNamespace(
        ### output event column names and data types
        EVENT_COLUMNS = {
            "run": np.uint32,
            "luminosityBlock": np.uint32,
            "bunchCrossing": np.uint32,
            "orbitNumber": np.uint32,
            "event": np.uint64,
        },
        ### output KBMTF track column prefix, names, and data types
        TRACK_PREFIX = "L1KBMTFSkimmed",
        TRACK_COLUMNS = {
            "pt": np.float32,
            "eta": np.float32,
            "phi": np.float32,
            "hwCharge": np.int16,
            "hwQual": np.int16,
            "hwDXY": np.int16,
            "hwK": np.int16,
            "processor": np.int16,
            "ptUnconstrained": np.float32,
            "etaAtVtx": np.float32,
            "phiAtVtx": np.float32,
            "nStub": np.int16,
            ### first stub, the stubs are ordered from the outermost to the innermost station
            "s1Station": np.int16,
            "s1Sector": np.int16,
            "s1Wheel": np.int16,
            "s1Bx": np.int16,
            ### second stub
            "s2Station": np.int16,
            "s2Sector": np.int16,
            "s2Wheel": np.int16,
            "s2Bx": np.int16,
            ### third stub, only filled if nStub >= 3
            "s3Station": np.int16,
            "s3Sector": np.int16,
            "s3Wheel": np.int16,
            "s3Bx": np.int16,
            ### fourth stub, only filled if nStub = 4
            "s4Station": np.int16,
            "s4Sector": np.int16,
            "s4Wheel": np.int16,
            "s4Bx": np.int16,
        },
        ### output l1 muon (gmt) column prefix, names, and data types
        MUON_PREFIX = "SkimmedL1Mu",
        MUON_COLUMNS = {
            "pt": np.float32,
            "eta": np.float32,
            "phi": np.float32,
            "hwCharge": np.int16,
            "hwQual": np.int16,
            "hwDXY": np.int16,
            "processor": np.int16,      # not usable, always 1
            "ptUnconstrained": np.float32,
            "etaAtVtx": np.float32,
            "phiAtVtx": np.float32,
        },
    ),

)

#######################################################
###### REKBMTF-FRANCESCO: processing step specific constants

REKBMTF_FRANCESCO = SimpleNamespace(

    #######################################
    ### output file format for data
    OUTPUT_DATA = SimpleNamespace(
        ### output event column names and data types
        EVENT_COLUMNS = {
            "run": np.uint32,
            "luminosityBlock": np.uint32,
            "bunchCrossing": np.uint32,
            "orbitNumber": np.uint32,
        },
        ### output KBMTF track column prefix, names, and data types
        TRACK_PREFIX = "L1KBMTFSlow",
        TRACK_COLUMNS = {
            "pt": np.float32,
            "eta": np.float32,
            "phi": np.float32,
            "bx": np.int32,
            "hwCharge": np.int16,
            "hwQual": np.int16,
            "hwDXY": np.float32,        # absolute value
            "hwDXY_s": np.float32,      # with sign
            "hwK": np.float32,
            "processor": np.int16,
            "ptUnconstrained": np.float32,
            "etaAtVtx": np.float32,
            "phiAtVtx": np.float32,
            "energy loss": np.float64,  # the name really has a space
            "beta": np.float32,
            "deltaBX": np.int16,
            "nStub": np.int16,
            ### first stub, the stubs are ordered from the outermost to the innermost station
            "s1Station": np.int16,
            "s1Sector": np.int16,
            "s1Wheel": np.int16,
            "s1HwQual": np.int16,
            "s1HwPhiB": np.int16,
            "s1Bx": np.int16,
            ### second stub
            "s2Station": np.int16,
            "s2Sector": np.int16,
            "s2Wheel": np.int16,
            "s2HwQual": np.int16,
            "s2HwPhiB": np.int16,
            "s2Bx": np.int16,
            ### third stub, only filled if nStub >= 3
            "s3Station": np.int16,
            "s3Sector": np.int16,
            "s3Wheel": np.int16,
            "s3HwQual": np.int16,
            "s3HwPhiB": np.int16,
            "s3Bx": np.int16,
            ### fourth stub, only filled if nStub = 4
            "s4Station": np.int16,
            "s4Sector": np.int16,
            "s4Wheel": np.int16,
            "s4HwQual": np.int16,
            "s4HwPhiB": np.int16,
            "s4Bx": np.int16,
            ### met in the bx of the track, and in the 9 bxs before
            "met_bx0": np.float32,
            "met_bxm1": np.float32,
            "met_bxm2": np.float32,
            "met_bxm3": np.float32,
            "met_bxm4": np.float32,
            "met_bxm5": np.float32,
            "met_bxm6": np.float32,
            "met_bxm7": np.float32,
            "met_bxm8": np.float32,
            "met_bxm9": np.float32,
        },
        ### output l1 muon (gmt) column prefix, names, and data types
        MUON_PREFIX = "SkimmedL1Mu",
        MUON_COLUMNS = {
            "pt": np.float32,
            "eta": np.float32,
            "phi": np.float32,
            "hwCharge": np.int32,       # 0 = not valid
            "hwQual": np.int32,
            "hwDXY": np.int32,
            "tfMuonIndex": np.int32,    # bmtf muons are 36-71
            "ptUnconstrained": np.float32,
            "etaAtVtx": np.float32,
            "phiAtVtx": np.float32,
        },
    ),

    #######################################
    ### output file format for simulation
    OUTPUT_SIM = SimpleNamespace(
        ### output event column names and data types
        EVENT_COLUMNS = {
            "run": np.uint32,
            "luminosityBlock": np.uint32,
            "bunchCrossing": np.uint32,
            "orbitNumber": np.uint32,
            "event": np.uint64,
        },
        ### output KBMTF track column prefix, names, and data types
        TRACK_PREFIX = "L1KBMTFSkimmed",
        TRACK_COLUMNS = {
            "pt": np.float32,
            "eta": np.float32,
            "phi": np.float32,
            "hwCharge": np.int16,
            "hwQual": np.int16,
            "hwDXY": np.float64,        # absolute value
            "hwK": np.float64,
            "processor": np.int16,
            "ptUnconstrained": np.float32,
            "etaAtVtx": np.float32,
            "phiAtVtx": np.float32,
            "eLoss": np.float64,
            "beta": np.float32,
            "nStub": np.int16,
            ### first stub, the stubs are ordered from the outermost to the innermost station
            "s1Station": np.int16,
            "s1Sector": np.int16,
            "s1Wheel": np.int16,
            "s1PhiB": np.int16,
            "s1Bx": np.int16,
            ### second stub
            "s2Station": np.int16,
            "s2Sector": np.int16,
            "s2Wheel": np.int16,
            "s2PhiB": np.int16,
            "s2Bx": np.int16,
            ### third stub, only filled if nStub >= 3
            "s3Station": np.int16,
            "s3Sector": np.int16,
            "s3Wheel": np.int16,
            "s3PhiB": np.int16,
            "s3Bx": np.int16,
            ### fourth stub, only filled if nStub = 4
            "s4Station": np.int16,
            "s4Sector": np.int16,
            "s4Wheel": np.int16,
            "s4PhiB": np.int16,
            "s4Bx": np.int16,
        },
        ### output l1 muon (gmt) column prefix, names, and data types
        MUON_PREFIX = "SkimmedL1Mu",
        MUON_COLUMNS = {
            "pt": np.float32,
            "eta": np.float32,
            "phi": np.float32,
            "hwCharge": np.int16,
            "hwQual": np.int16,
            "hwDXY": np.int16,
            "processor": np.int16,      # not usable, always 1
            "ptUnconstrained": np.float32,
            "etaAtVtx": np.float32,
            "phiAtVtx": np.float32,
        },
    ),
    
)
