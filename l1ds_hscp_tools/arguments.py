
from l1ds_hscp_tools import console

import argparse

TYPE_STRING_DICT = {
    "int": int,
    "float": float,
    "str": str,
    "bool": bool,
}
TYPE_STRINGS = TYPE_STRING_DICT.keys()

### wrapper class for argparse with some commonly used command line argument options
class Parser:
    ### constructor, with option to add default arguments
    def __init__(self, *, add_defaults=True):
        self._parser = argparse.ArgumentParser()
        self._is_parsed = False
        if add_defaults:
            self.add_defaults()

    ### add custom command line argument
    def add(self, short=None, long="", type=None, default=None, required=True, help=None):
        if type in TYPE_STRINGS:
            if help is not None and default is not None:
                help = f"{help}. default = {default}"
            if short is not None:
                self._parser.add_argument(f"-{short}", f"--{long}", type=TYPE_STRING_DICT[type], default=default, help=help, required=required)
            else:
                self._parser.add_argument(f"--{long}", type=TYPE_STRING_DICT[type], default=default, help=help, required=required)
        elif type == "flag":
            if help is not None:
                help = f"{help}. default = {False}"
            if short is not None:
                self._parser.add_argument(f"-{short}", f"--{long}", action="store_true", default=default, help=help)
            else:
                self._parser.add_argument(f"--{long}", action="store_true", default=default, help=help)
        elif type == "count_flag":
            if help is not None:
                help = f"{help}. default = {0}"
            if short is not None:
                self._parser.add_argument(f"-{short}", f"--{long}", action="count", default=0, help=help)
            else:
                self._parser.add_argument(f"--{long}", action="count", default=0, help=help)

    ### function which adds the hardcoded default arguments
    def add_defaults(self):
        ### verbosity (number of "v" given in argument determines verbosity index)
        self.add(short="v", long="verbosity", type="count_flag", help="output print verbosity. increases by one with each -v flag that is given")

    ### parse arguments from command line (based on the added arguments with the functions above), and return usual argparse args object
    def parse(self):
        if not self._is_parsed:
            args = self._parser.parse_args()
            self._is_parsed = False
            return args
        else:
            console.error("can not parse already parsed command line arguments")


