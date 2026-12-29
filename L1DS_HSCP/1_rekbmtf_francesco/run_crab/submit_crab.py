
from lib.python import console
from lib.python import path
from lib.python import file
from lib.python import arguments
from lib.python import cms_dbs
from lib.python import root
from lib.python import constants
from lib.python import timestamp
_relative_script_path = path.find_relative_script_path(scriptfile=__file__)
console.header(relative_script_path=_relative_script_path)

#######################################################

parser = arguments.Parser(add_defaults=True)
parser.add(long="input", type="str", required=True, help="path to input root file", )
parser.add(long="output", type="str", required=True, help="path to output dir", )
args = parser.parse()

verbose = args.verbosity
input_filepath = path.exists_asfile(filepath=args.input)
output_dir = path.exists_asdir(dirpath=args.output)

#######################################################

timestamp_str = timestamp.current_str()

###### prepare crab working directory


#######################################################

console.footer()
