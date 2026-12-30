
## `L1DS_HSCP/`
This is the base directory of the analysis code framework.

- The analysis is divided in several processing steps
- The processing steps are executed in the following order:
    - Simulation or dataset collection:
        - [`SIMULATION_CECILE/`](SIMULATION_CECILE/)*
        - [`DATASET_COLLECTION_NILS/`](DATASET_COLLECTION_NILS/)*
    - Offline rerunning of the Kalman Muon Barrel Track Finder (KBMTF) algorithm on the scouted L1 trigger stubs:
        - [`REKBMTF_FRANCESCO/`](REKBMTF_FRANCESCO/)*
        - [`REKBMTF_CECILE/`](REKBMTF_CECILE/)*
    - Skimming of the KBMTF tracks, and calculation of higher-level quantities, and duplicate removal:
        - [`SKIMMING_FRANCESCO/`](SKIMMING_FRANCESCO/)*
        - [`SKIMMING_NILS/`](SKIMMING_NILS/)*
    - Actual analysis of flat format files, applications of cuts and corrections, categorization of events, and filling of histograms:
        - [`CATEGORIZATION_FRANCESCO/`](CATEGORIZATION_FRANCESCO/)*
    - Fitting, statistical analysis, and limit setting with COMBINE tool:
        - [`COMBINE_FRANCESCO/`](CATEGORIZATION_FRANCESCO/)*
- Each subdirectory contains the relevant scripts, and its own `README.md` file with instructions

*: Not ready yet

### Once when installing
- Set up the [`CONDA/`](CONDA/) environment (installation instructions are included in the CONDA directory)
- Initialize and compile the CMSSW instances (installation scripts are included in the processing steps above, in the subdirectories `[PROCESSING_STEP]/cmssw_setup/create_*_CMSSW.sh`)

### In each new terminal
- Source the environment before running anything with
    ```
    source env.sh
    ```

