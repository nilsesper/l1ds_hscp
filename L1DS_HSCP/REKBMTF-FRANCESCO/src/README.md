## REKBMTF step

### For DATA file

CMSSW directory: `cd CMSSW_15_0_10/src/`

CMSSW subdirectory: `cd L1TriggerScouting/Utilities/python`

CMSSW command: `cmsRun cmssw_config/kbmtFlatTableProducerSlow_noKCorr_cfg.py inputFiles=file:${INPUT_FILE} outputFile=file:${OUTPUT_FILE}`

CMSSW config includes the following path:
- `process.skimMuons`:
    - Extract L1 GMT Muons from scouting dataset, apply some cuts, and fill into `MuonOrbitCollection`, for each BX
    - CMSSW class: `L1TriggerScouting/Utilities/plugins/SkimmerScoutingMuonCollection.cc`
    - Input file event key: (`FinalBxSelectorMuon`, `Muon`)
    - Apply cuts on L1 GMT muon objects: 
        - pT > 14 GeV, defined with parameter `ptmin`
        - |eta| < 0.9, defined with parameter `etamax`
    - Output file event key: (`skimMuons`, `L1MuonSkimmed`)
- `process.kbmtfConvert`
    - Extract BMTF stubs from scouting dataset, and fill into `L1MuKBMTCombinedStubCollection`, for each BX
    - CMSSW class: `L1TriggerScouting/Utilities/plugins/convertToL1MuKBMTCombinedStub.cc`
    - Input file event key: (`FinalBxSelectorBMTFStub`, `BMTFStub`)
    - Produces new objects `L1MuKBMTCombinedStub` for each individual stub, depending on eta information fill different values
    - Output file event key: `kbmtfConvert`
- `process.kbmtfEmulation`
    - Run Kalman Filter Muon Barrel Track Finder algorithm offline on the stubs, apply some cuts, and fill into `L1MuKBMTrackOrbitCollection`, for each BX
    - Use the `bmtfKalmanTrackingOfflineSettingsSlow` settings for the Kalman Filter algorithm
    - CMSSW class: `L1TriggerScouting/Utilities/plugins/L1TMuonBarrelScoutingKalmanTrackProducer.cc`
    - Input file event key: `kbmtfConvert`
    - Accept all stubs of the following BX range as input:
        - Stub BX condition: `stubBX in [curBx-bxL, curBx+bxH]`, defined by parameters `bxL` and `bxH`
        - Currently: `stubBx in [curBx-1, curBx+7]`, i.e. a range of 9 BX
    - Actual Kalman Filter implementation and logic is borrowed from L1 Trigger offline implementation of CMSSW (with Cecile's / Francesco's changes)
        - Kalman Filter track finder defined at `L1Trigger/L1TMuonBarrel/src/L1TMuonBarrelKalmanTrackFinder.cc`
        - Kalman Filter algorithm defined at `L1Trigger/L1TMuonBarrel/src/L1TMuonBarrelKalmanAlgo.cc`
    - Has possibility to do L1 GMT muon object matching, via delta R 
        - Parameter `matchGmt` activates the matching (then only matched tracks are kept in the output)
    - Output file event key: (`kbmtfEmulation`, `L1MuKBMTrack`)
- `process.skimKbmtf`
    - Take offline L1 muon tracks from stubs, apply some cuts, and fill into `L1MuKBMTrackOrbitCollection`, for each BX
    - CMSSW class: `L1TriggerScouting/Utilities/plugins/SkimmerScoutingKBMTFCollection.cc`
    - Input file event key: (`kbmtfEmulation`, `L1MuKBMTrack`)
    - Apply cuts on offline L1 muon tracks from stubs objects: 
        - pT > 14 GeV, defined with parameter `ptmin`
        - |eta| < 0.9, defined with parameter `etamax`
    - Output file event key: (`skimKbmtf`, `L1MuKBMTrackSkimmed`)
- `process.nanoAOD_selection`
    - Take offline L1 muon tracks from stubs, and apply filter
    - CMSSW class: `L1TriggerScouting/Utilities/plugins/TrackFilter.cc`
    - Input file event key: (`kbmtfEmulation`, `L1MuKBMTrack`)
    - Filter condition: At least one track available. Basically only zero cleaning.
    - Output file event key: (`nanoAOD_selection`, `L1MuKBMTrack`)
- `process.scSkimmedMuonTable`
    - Take L1 GMT muons, and fill into `OrbitFlatTable` output format
    - CMSSW class: `L1TriggerScouting/Utilities/plugins/ConverterToOrbitFlatTable.cc`
    - Input file event key: (`skimMuons`, `L1MuonSkimmed`)
    - Add description, i.e. parameter `minpt`
    - Output file event key: `SkimmedL1Mu`
- `process.scSkimmedKbmtfTable`
    - Take offline L1 KBMTF tracks from stubs, and fill into `OrbitFlatTable` output format, also store the individual stubs of the track
    - CMSSW class: `L1TriggerScouting/Utilities/plugins/ConverterScoutingKbmtfTracksToOrbitFlatTable.cc`
    - Input file event key: (`skimKbmtf`, `L1MuKBMTrackSkimmed`)
    - Output file event key: `L1KBMTFSlow`
- Output process: `process.out`
    - Write output into compressed ROOT file, remove empty BX information
    - CMSSW class: `L1TriggerScouting/Utilities/plugins/OrbitNanoAODOutputModule.cc`
    - Store file in CMSSW specified `outputFile`

Input data:
- ROOT file of CMS `L1SCOUT` dataset (zero-bias or selection stream) 

Output data:
- ROOT file with L1 GMT muons and offline L1 muon tracks from scouting in `OrbitFlatTable` format

What actually happens:
- ...

### For SIMULATION file

CMSSW directory: `cd CMSSW_15_0_10/src/`

CMSSW subdirectory: `cd L1TriggerScouting/Utilities/python`

CMSSW command: `cmsRun cmssw_config/kbmtFlatTableProducerSimulation_noKCorr_cfg.py inputFiles=file:${INPUT_FILE} outputFile=file:${OUTPUT_FILE}`

CMSSW config includes the following path:
- `process.esProd`
    - ???
    - CMSSW class: `L1TriggerScouting/Utilities/plugins/`
    - Input file event key: (``, ``)
    - Output file event key: (``, ``)
- `process.scMuonTable`
    - Take simulated L1 GMT Muons and store in `OrbitFlatTable` format
    - CMSSW class: `L1TriggerScouting/Utilities/plugins/ConverterMuonsToFlatTable.cc`
    - Input file event key: (`gmtStage2Digis`, `Muon`)
    - Output file event key: `SkimmedL1Mu`
- `process.scEtSumTable`
    - Take simulated L1 calo MET and store in `OrbitFlatTable` format
    - CMSSW class: `L1TriggerScouting/Utilities/plugins/ConverterEtSumToFlatTable.cc`
    - Input file event key: (`gtStage2Digis`, `EtSum`)
    - Output file event key: `L1MET`
- `process.kbmtfConvert`
    - Produce L1 muon stubs from simulated muon DT hits (DT segments)
    - CMSSW class: `L1Trigger/Utilities/plugins/L1TMuonBarrelKalmanStubProducer.cc`
    - Input file event key: (`bmtfDigis`, `RECO`)
    - Output file event key: `kbmtfConvert`
- `process.kbmtfEmulation`
    - Run Kalman Filter Muon Barrel Track Finder algorithm offline on the stubs
    - Use the `bmtfKalmanTrackingOfflineSettings` settings for the Kalman Filter algorithm
    - CMSSW class: `L1Trigger/Utilities/plugins/L1TMuonBarrelKalmanStubProducer.cc`
    - Input file event key: `kbmtfConvert`
    - Accept all stubs of the following BX range as input:
        - Stub BX condition: `stubBX in [curBx-bxL, curBx+bxH]`, defined by parameters `bxL` and `bxH`
        - Currently: `stubBx in [curBx-1, curBx+9]`, i.e. a range of 11 BX
        - Also has to specify the actual BXs here: -1 to 8
    - Actual Kalman Filter implementation and logic is borrowed from L1 Trigger offline implementation of CMSSW (with Cecile's / Francesco's changes)
        - Kalman Filter track finder defined at `L1Trigger/L1TMuonBarrel/src/L1TMuonBarrelKalmanTrackFinder.cc`
        - Kalman Filter algorithm defined at `L1Trigger/L1TMuonBarrel/src/L1TMuonBarrelKalmanAlgo.cc`
    - Output file event key: (`kbmtfEmulation`, `BMTF`)
- `process.kbmtfOfflineEmulation`
    - Seems to be a duplicate of `process.kbmtfEmulation`
- `process.stubTable`
    - Take simulated stubs and store as `OrbitFlatTable` format
    - CMSSW class: `L1TriggerScouting/Utilities/plugins/ConverterStubsToFlatTable.cc`
    - Input file event key: `kbmtfConvert`
    - Output file event key: `L1Stubs`
- `process.kbmtfTable`
    - Take offline L1 KBMTF tracks from stubs, and fill into `OrbitFlatTable` output format, also store the individual stubs of the track
    - CMSSW class: `L1TriggerScouting/Utilities/plugins/ConverterKbmtfTracksToFlatTable.cc`
    - Input file event key: `kbmtfEmulation`
    - Output file event key: `L1KBMTFSkimmed`
- `process.genTable`
    - Take generated particles, select the desired particles, and fill into `OrbitFlatTable` output format
    - CMSSW class: `L1TriggerScouting/Utilities/plugins/ConverterGenParticlesToFlatTable.cc`
    - Input file event key: `genParticles`
    - Particle selection (OR-ed together):
        - Particle status 1: "particle not decayed or fragmented, represents the final state as given by the generator"
        - PDG ID +- 17: Particle is a `\tau'`
        - PDG ID +- 32: Particle is a `Z'0`
    - Output file event key: `Gen`
- `process.hltTable`
    - Take high-level trigger (HLT) decision, and fill into `OrbitFlatTable` output format
    - CMSSW class: `L1TriggerScouting/Utilities/plugins/ConverterHLTToFlatTable.cc`
    - Input file event key: (`TriggerResults`, `HLT`)
    - Check HLT trigger firing for the following triggers:
        - `HLT_IsoMu24`
        - `HLT_Mu50`
        - `HLT_PFMET120_PFMHT120_IDTight`
        - `HLT_PFHT500_PFMET100_PFMHT100_IDTight`
        - `HLT_PFMETNoMu120_PFMHTNoMu120_IDTight_PFHT60`
        - `HLT_MET105_IsoTrk50`
    - Output file event key: `HLT`
- `process.triggerObjectsTable`
    - Take high-level trigger (HLT) objects, and fill into `OrbitFlatTable` output format
    - CMSSW class: `L1TriggerScouting/Utilities/plugins/ConverterTriggerObjectsToFlatTable.cc`
    - Input file event key: (`TriggerResults`, `HLT`)
    - Take the trigger object information of the triggers `HLT_IsoMu24` or `HLT_Mu50`, if available
    - Output file event key: `TriggerObjects`
- Output process: `process.out`
    - Write output into compressed ROOT file
    - CMSSW class: `L1TriggerScouting/Utilities/plugins/OrbitNanoAODOutputModule.cc`
    - Store file in CMSSW specified `outputFile`


