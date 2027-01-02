
from lib.python import console
from lib.python import path
from lib.python import arguments
from lib.python import storage
_relative_script_path = path.relative_script_path(scriptfile=__file__)
console.header(relative_script_path=_relative_script_path)

#######################################################

parser = arguments.Parser(add_defaults=True)
parser.add(long="storage", type="str", required=True, help="name of the storage, e.g. EOS_NESPER", )
parser.add(long="command", type="str", required=True, help="ls, rm or mv", )
parser.add(long="path", type="str", required=False, default="", help="path relative to the base directory of the storage (.../DATA/), for rm only directories", )
parser.add(long="target", type="str", required=False, help="only for mv: new path, also relative to the base directory", )
args = parser.parse()

#######################################################

directory = storage.inside_base_directory(name=args.storage, subpath=args.path)
console.out(f"{args.command} {storage.full_path(name=args.storage, directory=directory)}")

if args.command == "ls":
    storage.print_directory(name=args.storage, directory=directory)

elif args.command == "rm":
    if console.confirm(question="DELETE this directory, including everything inside?"):
        storage.delete_directory(name=args.storage, directory=directory)

elif args.command == "mv":
    if args.target is None:
        console.error("mv needs --target")
    target = storage.inside_base_directory(name=args.storage, subpath=args.target)
    if console.confirm(question=f"move it to {storage.full_path(name=args.storage, directory=target)}?"):
        storage.move(name=args.storage, source=directory, target=target)

else:
    console.error(f"command {args.command} is not valid, choose one of ls, rm, mv")

#######################################################

console.footer()
