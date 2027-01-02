
#######################################################
###### commonly shared constants between bash and python
### [!] this file is read by python AND bash, so only use lines like NAME="value":
###     - no spaces around the =
###     - always with quotes
###     - no $, ` or \ in the value
###     - no other python or bash code

### hardcoded absolute path to conda environment
### [!] has to be adapted by the user after the first installation
CONDA_ENV_DIR="/eos/user/n/nesper/conda/envs/nils-v1"

### minimum time the voms proxy must be valid, if less it is renewed and a password is asked (hours:minutes)
VOMS_MIN_VALID="48:00"

### timestamp format: yyyymmdd_hhmmss
TIMESTAMP_FORMAT_STRING="%Y%m%d_%H%M%S"

### name of repository code "L1DS_HSCP"
CODE_BASE_DIR="L1DS_HSCP"
### name of crab submission base path "CRAB" (wrt "../L1DS_HSCP")
CRAB_BASE_DIR="CRAB"
### name of htcondor submission base path "CRAB" (wrt "../L1DS_HSCP")
HTCONDOR_BASE_DIR="HTCONDOR"
### name of cmssw instances base path "CMSSW" (wrt "../L1DS_HSCP")
CMSSW_BASE_DIR="CMSSW"
### name of data storage base path "DATA" (wrt "../L1DS_HSCP")
DATA_BASE_DIR="DATA"
### name of the base path for the lists of output files "OUTPUT_LISTS" (wrt "../L1DS_HSCP")
OUTPUT_LISTS_BASE_DIR="OUTPUT_LISTS"

### names of all processing steps, one per line (no spaces inside a name)
PROCESSING_STEPS="""
    SIMULATION_CECILE
    DATASET_COLLECTION_NILS
    REKBMTF_FRANCESCO
    REKBMTF_CECILE
    SKIMMING_FRANCESCO
    SKIMMING_NILS
    CATEGORIZATION_FRANCESCO
    COMBINE_FRANCESCO
"""

### cmssw version of different processing steps
REKBMTF_FRANCESCO_CMSSW="CMSSW_15_0_10"
REKBMTF_CECILE_CMSSW="CMSSW_14_0_18"
SKIMMING_FRANCESCO_CMSSW="CMSSW_15_0_10"

### xrootd prefix cern
XROOTD_PREFIX_EOS="root://eosuser.cern.ch/"
XROOTD_PREFIX_REDIRECTOR="root://xrootd-cms.infn.it/"

