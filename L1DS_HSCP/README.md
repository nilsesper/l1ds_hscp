
# `L1DS_HSCP/`
This is the base directory of the analysis code framework.

- Each subdirectory contains the relevant scripts, and its own `README.md` file with instructions
- The analysis steps are executed in the following order:
    - Simulation or dataset collection:
        - [`SIMULATION/`](SIMULATION/)*
        - [`DATASET-COLLECTION/`](DATASET-COLLECTION/)*
    - Offline rerunning of the Kalman Muon Barrel Track Finder (KBMTF) algorithm on the scouted L1 trigger stubs:
        - [`REKBMTF-FRANCESCO/`](REKBMTF-FRANCESCO/)
        - [`REKBMTF-CECILE/`](REKBMTF-CECILE/)*
    - Skimming of the KBMTF tracks, and calculation of higher-level quantities, and duplicate removal:
        - [`SKIMMING-FRANCESCO/`](SKIMMING-FRANCESCO/)*
        - [`SKIMMING-NILS/`](SKIMMING-NILS/)*
    - Actual analysis of flat format files, applications of cuts and corrections, categorization of events, and filling of histograms:
        - [`CATEGORIZATION-FRANCESCO/`](CATEGORIZATION-FRANCESCO/)*
    - Fitting, statistical analysis, and limit setting with COMBINE tool:
        - [`COMBINE-FRANCESCO/`](CATEGORIZATION-FRANCESCO/)*

*: Not ready yet

### Once when installing
- Set up the [`CONDA/`](CONDA/) environment (specific installation script is included in the CONDA subdirectory)
- Initialize and compile the CMSSW instances (specific installation scripts are included in the subdirectories above)

### In each new terminal
- Source the environment with `source env.sh`, before running any analysis script

