from lib.python import console
from lib.python import path
from lib.python import arguments
from lib.python import root
from lib.python import constants
_relative_script_path = path.relative_script_path(scriptfile=__file__)
console.header(relative_script_path=_relative_script_path)

import awkward as ak
import numpy as np

#######################################################

parser = arguments.Parser(add_defaults=True)
parser.add(long="input", type="str", required=True, help="path to input root file", )
parser.add(long="output", type="str", required=True, help="path to output root file", )
parser.add(long="chunk_size", type="str", required=False, default="200 MB", help="amount of data that is loaded at once", )
args = parser.parse()

verbose = args.verbosity
input_filepath = path.exists_asfile(filepath=path.expanded(path=args.input))
output_filepath = path.exists_as_dir_of_file(filepath=path.expanded(path=args.output))

#######################################################

def skim(*, events, output_cols):
    n_skimmed = 0

    ###### prepare the output
    skimmed = {name: np.zeros(n_skimmed, dtype=dtype) for name, dtype in output_cols.keys()}

    return skimmed

#######################################################

input_file = root.open_file(filepath=input_filepath)
input_tree = input_file["Events"]
input_cols = constants.REKBMTF_FRANCESCO.OUTPUT_DATA.

output_cols = constants.SKIMMING_NILS.OUTPUT_DATA.COLUMNS

chunks_skimmed = []
for chunk_events in input_tree.iterate(input_cols, step_size=args.chunk_size, library="ak"):
    chunk_skimmed = skim(events=chunk_events, output_cols=output_cols)
    chunks_skimmed.append(chunk_skimmed)

#######################################################

console.footer()
