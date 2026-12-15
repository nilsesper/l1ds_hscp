
################################################
###### some definitions
# path to the conda environment
CONDA_ENV_DIR="/eos/home-n/nesper/conda/envs/nils-v1"

################################################
echo "Start sourcing the environment."

################################################
###### locate initial working directory, from which this script was called
echo "Locating the current working directory"
INITIAL_WDIR="`pwd`";
echo "    The initial working directory is ${INITIAL_WDIR}"

################################################
###### locate the scripts directory
echo "Locating the scripts directory"
# find script abs path when not executing but sourcing the script
# (taken from https://stackoverflow.com/questions/4774054/reliable-way-for-a-bash-script-to-get-the-full-path-to-itself)
SCRIPT_DIR="${BASH_SOURCE[0]}";
while([ -h "${SCRIPT_DIR}" ]); do
    cd "`dirname "${SCRIPT_DIR}"`"
    SCRIPT_DIR="$(readlink "`basename "${SCRIPT_DIR}"`")";
done
cd "`dirname "${SCRIPT_DIR}"`" > /dev/null
SCRIPT_DIR="`pwd`";
echo "    This script is located at ${SCRIPT_DIR}"

################################################
###### conda environment
echo "Activating conda environment at ${CONDA_ENV_DIR}"
# initialize conda
eval "$(/usr/bin/conda shell.bash hook)"
# activate conda environment
conda activate ${CONDA_ENV_DIR}

################################################
# ###### python path preparation, to include the custom code as libraries
echo "Adding variables to PYTHONPATH."
# l1ds_hscp_tools library base path
PATH_l1ds_hscp_tools="${SCRIPT_DIR}/l1ds_hscp_tools"
export PYTHONPATH="${PYTHONPATH}:${PATH_l1ds_hscp_tools}"
echo "  PYTHONPATH += ${PATH_l1ds_hscp_tools}"

################################################
###### go back to the initial working directory, to not break anything
echo "Going back to the initial working directory ${INITIAL_WDIR}"
cd ${INITIAL_WDIR}

################################################
echo "Done sourcing the environment"

