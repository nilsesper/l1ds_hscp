from lib.python import console
from lib.python import path
from lib.python import arguments
from lib.python import root
_relative_script_path = path.relative_script_path(scriptfile=__file__)
console.header(relative_script_path=_relative_script_path)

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

input_file = root.open_file(filepath=input_filepath)
input_tree = input_file["Events"]


#######################################################

console.footer()
