
# L1DS_HSCP
This is the base directory of the analysis framework codebase.

## Getting started
Run everything from inside `L1DS_HSCP/`.
- Install the conda environment, see [`CONDA/README.md`](CONDA/README.md)
- In every new terminal:
    ```
    source env.sh
    ```
- The analysis steps are executed in the following order:
    - [`SIMULATION`](SIMULATION/) or [`DATASET-COLLECTION`]
    - [`REKBMTF-FRANCESCO`](REKBMTF-FRANCESCO/) or [`REKBMTF-CECILE`](REKBMTF-CECILE/)
    - [`SKIMMING`](SKIMMING/)
    - [`DUPLICATE-REMOVAL`](DUPLICATE-REMOVAL/)
    - [`CATEGORIZATION`](CATEGORIZATION/)
    - [`LIMIT-SETTING`](LIMIT-SETTING/)
- Each subdirectory contains the relevant scripts, and its own `README.md` file with instructions

