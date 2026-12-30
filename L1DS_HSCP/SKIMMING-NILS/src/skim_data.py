from lib.python import console
from lib.python import path
from lib.python import arguments
_relative_script_path = path.relative_script_path(scriptfile=__file__)
console.header(relative_script_path=_relative_script_path)

#######################################################

parser = arguments.Parser(add_defaults=True)
parser.add(long="input", type="str", required=True, help="path to input root file", )
parser.add(long="output", type="str", required=True, help="path to output root file", )
parser.add(long="chunk_size", type="str", required=False, default="200 MB", help="amount of data that is loaded at once", )
args = parser.parse()

verbose = args.verbosity
input_filepath = path.exists_asfile(filepath=args.input)
output_filepath = path.expanded(path=args.output)
output_file_dir = path.exists_asdir(path.dir_of_file(filepath=output_filepath))

#######################################################



#######################################################

console.footer()
