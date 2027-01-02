import CRABClient
from CRABClient.UserUtilities import config
config = config()

config.General.requestName = "++++CRAB_REQUESTNAME++++"

config.General.workArea = "++++CRAB_WORKAREA++++"
config.General.transferOutputs = True
config.General.transferLogs = False

config.JobType.pluginName = "Analysis"
config.JobType.psetName = "++++CMSSW_CONFIGFILE++++"
config.JobType.allowUndistributedCMSSW = True

config.Data.inputDataset = "++++INPUT_DAS_NAME++++"
config.Data.inputDBS = "global"
config.Data.splitting = "Automatic"

config.Data.lumiMask = "++++INPUT_LUMI_MASK++++"
config.Data.runRange = "++++INPUT_RUN_RANGE++++"

config.Data.outLFNDirBase = "++++CRAB_OUTPUT_DIR++++"

config.Data.publication = False

config.Site.storageSite = "++++CRAB_STORAGE_SITE++++"

config.JobType.numCores = 1
# config.JobType.maxMemoryMB = 2000

# only run at sites that hold the data (no overflow to nearby T2s)
config.Debug.extraJDL = ["My.CMS_ALLOW_OVERFLOW=False"]

# T2_ES_IFCA: 98% of the jobs could not open their input file (30 dec 2026, 2025E)
# T2_US_Caltech: 70% of the jobs crashed while reading their input file over the network (1 jan 2027, 2025E)
config.Site.blacklist = ["T2_ES_IFCA", "T2_US_Caltech"]

