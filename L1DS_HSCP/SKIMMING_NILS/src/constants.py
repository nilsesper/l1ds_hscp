
import numpy as np

#######################################################
###### SKIMMING_NILS: processing step specific constants

class SKIMMING_NILS:

    #######################################
    ### constants used in the analysis code

    ### internal default index, if no object can be addressed with the index
    INTERNAL_DEFAULT_INDEX = 99

    ### minimum angular distance (delta R = sqrt{phi**2 + eta**2}) between first and second selected track in the skimming logic
    DELTA_R_MIN_TRACKS = 0.1

    #######################################
    ### output file format for data
    class OUTPUT_DATA:
        ### output columns, same as SKIMMING_FRANCESCO, but additionally with isL1MuMatched1/2
        # name: (data type, default value)
        COLUMNS = {
            ### event info
            "run": (np.uint32, 0),
            "luminosityBlock": (np.uint32, 0),
            "bunchCrossing": (np.uint32, 0),
            "orbitNumber": (np.uint32, 0),
            ### filling scheme info, for the bx of the first stub of track 1
            "is_colliding": (np.bool_, False),
            "is_earlier_colliding": (np.bool_, False),
            ### first track
            "idx1": (np.int32, 99),  # index of the track in the event, 99 = no such track
            "bxspread1": (np.int32, -1),
            "stationspread1": (np.int32, -1),
            "nstub1": (np.int16, -99),
            "firstbx1": (np.int32, -10),
            "pt1": (np.float32, -99),
            "eta1": (np.float32, -99),
            "phi1": (np.float32, -99),
            "qual1": (np.int16, -99),
            "charge1": (np.int16, -99),
            "recobeta1": (np.float32, -99),
            "dxy1": (np.float32, -99),
            "hwK1": (np.float32, -99),
            "isL1MuMatched1": (np.bool_, False),
            ### second track
            "idx2": (np.int32, 99),  # index of the track in the event, 99 = no such track
            "bxspread2": (np.int32, -1),
            "stationspread2": (np.int32, -1),
            "nstub2": (np.int16, -99),
            "firstbx2": (np.int32, -10),
            "pt2": (np.float32, -99),
            "eta2": (np.float32, -99),
            "phi2": (np.float32, -99),
            "qual2": (np.int16, -99),
            "charge2": (np.int16, -99),
            "recobeta2": (np.float32, -99),
            "dxy2": (np.float32, -99),
            "hwK2": (np.float32, -99),
            "isL1MuMatched2": (np.bool_, False),
            ### met in the bx of the first stub of track 1, and in the 5 bxs before
            "met_bx0": (np.float32, -99),
            "met_bxm1": (np.float32, -99),
            "met_bxm2": (np.float32, -99),
            "met_bxm3": (np.float32, -99),
            "met_bxm4": (np.float32, -99),
            "met_bxm5": (np.float32, -99),
        }

    #######################################
    ### output file format for simulation
    class OUTPUT_SIM:
        ### output columns, same as SKIMMING_FRANCESCO, but with hwK1/2 instead of HwK1/2
        # name: (data type, default value)
        COLUMNS = {
            ### event info
            "run": (np.uint32, 0),
            "luminosityBlock": (np.uint32, 0),
            "bunchCrossing": (np.uint32, 0),
            "orbitNumber": (np.uint32, 0),
            "event": (np.uint64, 0),
            "ngen": (np.int32, 0),  # number of events in the input file
            ### first track
            "idx1": (np.int32, 99),  # index of the track in the event, 99 = no such track
            "bxspread1": (np.int32, -1),
            "stationspread1": (np.int32, -1),
            "nstub1": (np.int16, -99),
            "firstbx1": (np.int32, -10),
            "pt1": (np.float32, -99),
            "eta1": (np.float32, -99),
            "phi1": (np.float32, -99),
            "qual1": (np.int16, -99),
            "charge1": (np.int16, -99),
            "recobeta1": (np.float32, -99),
            "dxy1": (np.float64, -99),
            "hwK1": (np.float64, -99),
            "isL1MuMatched1": (np.bool_, False),
            ### generated particle that is closest to the first track
            "genbeta1": (np.float32, -99),
            "genpt1": (np.float32, -99),
            "geneta1": (np.float32, -99),
            "genPhi1": (np.float32, -99),
            "genK1": (np.float32, -99),
            "genCharge1": (np.float32, -99),
            "genMass1": (np.float32, -99),
            "genpdgID1": (np.float32, -99),
            ### second track
            "idx2": (np.int32, 99),  # index of the track in the event, 99 = no such track
            "bxspread2": (np.int32, -1),
            "stationspread2": (np.int32, -1),
            "nstub2": (np.int16, -99),
            "firstbx2": (np.int32, -10),
            "pt2": (np.float32, -99),
            "eta2": (np.float32, -99),
            "phi2": (np.float32, -99),
            "qual2": (np.int16, -99),
            "charge2": (np.int16, -99),
            "recobeta2": (np.float32, -99),
            "dxy2": (np.float64, -99),
            "hwK2": (np.float64, -99),
            "isL1MuMatched2": (np.bool_, False),
            ### generated particle that is closest to the second track
            "genbeta2": (np.float32, -99),
            "genpt2": (np.float32, -99),
            "geneta2": (np.float32, -99),
            "genPhi2": (np.float32, -99),
            "genK2": (np.float32, -99),
            "genCharge2": (np.float32, -99),
            "genMass2": (np.float32, -99),
            "genpdgID2": (np.float32, -99),
        }
        ### output columns with several values per event, without default value
        # name: data type
        LIST_COLUMNS = {
            "L1MET_pt": np.float32,
        }

