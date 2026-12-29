
# L1DS_HSCP
This is the base directory of the analysis framework codebase.

- Each subdirectory contains the relevant scripts, and its own `README.md` file with instructions
- The analysis steps are executed in the following order:
    - [`SIMULATION/`](SIMULATION/) or [`DATASET-COLLECTION/`](DATASET-COLLECTION/)
    - [`REKBMTF-FRANCESCO/`](REKBMTF-FRANCESCO/) or [`REKBMTF-CECILE/`](REKBMTF-CECILE/)
    - [`SKIMMING/`](SKIMMING/)
    - [`DUPLICATE-REMOVAL/`](DUPLICATE-REMOVAL/)
    - [`CATEGORIZATION/`](CATEGORIZATION/)
    - [`LIMIT-SETTING/`](LIMIT-SETTING/)

### Once when installing
- Set up the [`CONDA/`](CONDA/) environment (specific installation script is included in the CONDA subdirectory)
- Initialize and compile the CMSSW instances (specific installation scripts are included in the subdirectories above)

### In each new terminal
- Source the environment with `source env.sh`, before running any analysis script

