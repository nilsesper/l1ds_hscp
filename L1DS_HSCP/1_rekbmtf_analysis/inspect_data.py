
from lib.python import console
from lib.python import path
from lib.python import file
from lib.python import arguments
from lib.python import cms_dbs
from lib.python import root
from lib.python import constants

_FILEPATH = os.path.abspath( __file__ ) # absolute path of this file (including the file itself)
_ANALYSIS_CONTROLLER_REPO_RELATIVE_FILEPATH, _ANALYSIS_CONTROLLER_PATH, _ANALYSIS_CONTROLLER_REPO_PATH = path_utils.relative_path_analysis_controller(filepath=_FILEPATH)
console_utils.print_console_header(analysis_controller_filepath=_ANALYSIS_CONTROLLER_REPO_RELATIVE_FILEPATH)

#######################################################

parser = arguments.Parser(add_defaults=True)
parser.add(long="input", type="str", required=True, help="path to input root file", )
parser.add(long="output", type="str", required=True, help="path to output dir", )
args = parser.parse()

verbose = args.verbosity
input_filepath = path.exists_asfile(filepath=args.input)
output_dir = path.exists_asdir(dirpath=args.output)

#######################################################

input_file = root.open_file(filepath=input_filepath)
events = input_file["Events"]
event_branches = events.keys()

console.out(f"root file = {input_filepath}")
console.out(f"event tree branches = {event_branches}")

#######################################################

import hist
import matplotlib.pyplot as plt
import mplhep as hep
from matplotlib.ticker import MaxNLocator, AutoMinorLocator

h_gmt_per_bx = hist.Hist(
    hist.axis.Regular(constants.N_BX_PER_ORBIT + 1, -0.5, constants.N_BX_PER_ORBIT + 0.5, name="bx", label="bunch crossing",
                      underflow=False, overflow=False),
    storage=hist.storage.Weight(),
)

for chunk in events.iterate(["bunchCrossing", "nSkimmedL1Mu"], step_size="100 MB", library="ak"):
    h_gmt_per_bx.fill(bx=chunk["bunchCrossing"], weight=chunk["nSkimmedL1Mu"])

hep.style.use("CMS")
fig, ax = plt.subplots()
hep.histplot(h_gmt_per_bx, ax=ax, histtype="step")
ax.set_ylabel(r"$\sum$ nSkimmedL1Mu")

ax.xaxis.set_major_locator(MaxNLocator(nbins=8, integer=True))
ax.xaxis.set_minor_locator(AutoMinorLocator())

output_plotpath = path.join(paths=[output_dir, "skimmed_gmt_per_bx.png"])
fig.savefig(output_plotpath)

#######################################################

h_stub_per_bx = hist.Hist(
    hist.axis.Regular(constants.N_BX_PER_ORBIT + 1, -0.5, constants.N_BX_PER_ORBIT + 0.5, name="bx", label="bunch crossing",
                      underflow=False, overflow=False),
    storage=hist.storage.Weight(),
)

for chunk in events.iterate(["bunchCrossing", "nL1KBMTFSlow"], step_size="100 MB", library="ak"):
    h_stub_per_bx.fill(bx=chunk["bunchCrossing"], weight=chunk["nL1KBMTFSlow"])

hep.style.use("CMS")
fig, ax = plt.subplots()
hep.histplot(h_stub_per_bx, ax=ax, histtype="step")
ax.set_ylabel(r"$\sum$ nL1KBMTFSlow")

ax.xaxis.set_major_locator(MaxNLocator(nbins=8, integer=True))
ax.xaxis.set_minor_locator(AutoMinorLocator())

output_plotpath = path.join(paths=[output_dir, "skimmed_stub_per_bx.png"])
fig.savefig(output_plotpath)


