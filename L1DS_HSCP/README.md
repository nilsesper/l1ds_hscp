
# `L1DS_HSCP/`
This is the base directory of the analysis code framework.

- Each subdirectory contains the relevant scripts, and its own `README.md` file with instructions
- The analysis steps are executed in the following order:
    - [`SIMULATION/`](SIMULATION/)* or [`DATASET-COLLECTION/`](DATASET-COLLECTION/)*
    - [`REKBMTF-FRANCESCO/`](REKBMTF-FRANCESCO/) or [`REKBMTF-CECILE/`](REKBMTF-CECILE/)*
    - [`SKIMMING-FRANCESCO/`](SKIMMING-FRANCESCO/)* or [`SKIMMING-NILS/`](SKIMMING-NILS/)*
    - [`CATEGORIZATION/`](CATEGORIZATION/)*
    - [`LIMIT-SETTING/`](LIMIT-SETTING/)*
`*`: Not ready yet

### Once when installing
- Set up the [`CONDA/`](CONDA/) environment (specific installation script is included in the CONDA subdirectory)
- Initialize and compile the CMSSW instances (specific installation scripts are included in the subdirectories above)

### In each new terminal
- Source the environment with `source env.sh`, before running any analysis script

