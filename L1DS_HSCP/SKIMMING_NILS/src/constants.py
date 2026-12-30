
import numpy as np

#######################################################
###### SKIMMING_NILS: processing step specific constants

class SKIMMING_NILS:

    #######################################
    ### constants used in the analysis code

    ### minimum angular distance (delta R = sqrt{phi**2 + eta**2}) between first and second selected track in the skimming logic
    DELTA_R_MIN_TRACKS = 0.1

    #######################################
    ### output file format for data
    class OUTPUT_DATA:
        ### output column names and data types, same as SKIMMING_FRANCESCO
        COLUMNS = {
            ### event info
            "run": np.uint32,
            "luminosityBlock": np.uint32,
            "bunchCrossing": np.uint32,
            "orbitNumber": np.uint32,
            ### filling scheme info, for the bx of the first stub of track 1
            "is_colliding": np.bool_,
            "is_earlier_colliding": np.bool_,
            ### first track
            "idx1": np.int32,           # index of the track in the event, 99 = no such track
            "bxspread1": np.int32,
            "stationspread1": np.int32,
            "nstub1": np.int16,
            "firstbx1": np.int32,
            "pt1": np.float32,
            "eta1": np.float32,
            "phi1": np.float32,
            "qual1": np.int16,
            "charge1": np.int16,
            "recobeta1": np.float32,
            "dxy1": np.float32,
            "hwK1": np.float32,
            "isL1MuMatched1": np.bool_,
            ### second track
            "idx2": np.int32,           # index of the track in the event, 99 = no such track
            "bxspread2": np.int32,
            "stationspread2": np.int32,
            "nstub2": np.int16,
            "firstbx2": np.int32,
            "pt2": np.float32,
            "eta2": np.float32,
            "phi2": np.float32,
            "qual2": np.int16,
            "charge2": np.int16,
            "recobeta2": np.float32,
            "dxy2": np.float32,
            "hwK2": np.float32,
            "isL1MuMatched2": np.bool_,
            ### met in the bx of the first stub of track 1, and in the 5 bxs before
            "met_bx0": np.float32,
            "met_bxm1": np.float32,
            "met_bxm2": np.float32,
            "met_bxm3": np.float32,
            "met_bxm4": np.float32,
            "met_bxm5": np.float32,
        }

    #######################################
    ### output file format for simulation
    class OUTPUT_SIM:
        ### output column names and data types, same as SKIMMING_FRANCESCO
        COLUMNS = {
            ### event info
            "run": np.uint32,
            "luminosityBlock": np.uint32,
            "bunchCrossing": np.uint32,
            "orbitNumber": np.uint32,
            "event": np.uint64,
            "ngen": np.int32,           # number of events in the input file
            ### first track
            "idx1": np.int32,           # index of the track in the event, 99 = no such track
            "bxspread1": np.int32,
            "stationspread1": np.int32,
            "nstub1": np.int16,
            "firstbx1": np.int32,
            "pt1": np.float32,
            "eta1": np.float32,
            "phi1": np.float32,
            "qual1": np.int16,
            "charge1": np.int16,
            "recobeta1": np.float32,
            "dxy1": np.float64,
            "hwK1": np.float64,
            "isL1MuMatched1": np.bool_,
            ### generated particle that is closest to the first track
            "genbeta1": np.float32,
            "genpt1": np.float32,
            "geneta1": np.float32,
            "genPhi1": np.float32,
            "genK1": np.float32,
            "genCharge1": np.float32,
            "genMass1": np.float32,
            "genpdgID1": np.float32,
            ### second track
            "idx2": np.int32,           # index of the track in the event, 99 = no such track
            "bxspread2": np.int32,
            "stationspread2": np.int32,
            "nstub2": np.int16,
            "firstbx2": np.int32,
            "pt2": np.float32,
            "eta2": np.float32,
            "phi2": np.float32,
            "qual2": np.int16,
            "charge2": np.int16,
            "recobeta2": np.float32,
            "dxy2": np.float64,
            "hwK2": np.float64,
            "isL1MuMatched2": np.bool_,
            ### generated particle that is closest to the second track
            "genbeta2": np.float32,
            "genpt2": np.float32,
            "geneta2": np.float32,
            "genPhi2": np.float32,
            "genK2": np.float32,
            "genCharge2": np.float32,
            "genMass2": np.float32,
            "genpdgID2": np.float32,
        }
        ### output columns with several values per event
        LIST_COLUMNS = {
            "L1MET_pt": np.float32,
        }
