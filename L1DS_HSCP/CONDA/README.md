
## `L1DS_HSCP/CONDA/`: Python CONDA environment

### Install CONDA environment
- Make sure that you have CONDA installed. You can check this by typing `conda`, and checking if you get an error.
- Install the environment based on the specification in the `conda_env.yaml` file, and specify the location where it should be installed:
    ```
    ./CONDA/install_env.sh /eos/user/n/nesper/conda/envs/nils-v1
    ```

> [!CAUTION]
> The path to the CONDA environment is hardcoded in the file [`../lib/constants_common.py`](../lib/constants_common.py), as the variable `CONDA_ENV_DIR`.
> Please modify this path accordingly after having installed the CONDA environment in your specified directory.

### Export CONDA environment
- If you added some packages to the environment you can update (overwrite) the existing environment `conda_env.yaml` file, to keep it up to date:
    ```
    ./CONDA/export_env.sh
    ```

