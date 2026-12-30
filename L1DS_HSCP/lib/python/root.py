
from lib.python import console
from lib.python import path

import uproot
import vector
import awkward as ak
import numpy as np

#######################################################

### open root file and return uproot object
def open_file(*, filepath):
    path.exists_asfile(filepath=filepath)
    root_file = uproot.open(filepath)
    return root_file

### write flat dict of arrays into flat tree inside root file
def write_flat_dict_to_file(*, filepath, dict, tree_name="Events"):
    filepath = path.exists_as_dir_of_file(filepath=path.expanded(path=filepath))
    with uproot.recreate(filepath) as root_file:
        root_file.mktree(tree_name, {name: values.dtype for name, values in dict.items()})
        root_file[tree_name].extend(dict)

#######################################################

# import ROOT

# ### recursively write nested dict into rootfile, using TDirectories
# # allowed input_dictionary value types:
# # - pyroot TObject derived objects
# # - RootHist objects
# def _recursive_rootfile_write(*, input_dictionary, rootdirectory):
#     for name, item in input_dictionary.items():
#         # dictionary -> further recursive looping
#         if isinstance(item, dict):
#             # Reuse existing directory if present
#             subdir = rootdirectory.GetDirectory(name)
#             if not subdir:
#                 subdir = rootdirectory.mkdir(name)
#             _recursive_rootfile_write(item, subdir)
#         # root object
#         elif isinstance(item, ROOT.TObject):
#             rootdirectory.cd()
#             item.Write(name, ROOT.TObject.kOverwrite)
#         # # RootHist object -> store as roothist
#         # elif isinstance(item, hist_utils.StructRootHist):
#         #     rootdirectory.cd()
#         #     rootitem = item.roothist
#         #     rootitem.Write(name, ROOT.TObject.kOverwrite)
#         # plain number (int/float) -> store as double
#         elif isinstance(item, float) or isinstance(item, int):
#             rootdirectory.cd()
#             rootitem = ROOT.TParameter("double")(name, float(item))
#             rootitem.Write(name, ROOT.TObject.kOverwrite)
#         # other objects
#         else:
#             raise TypeError(f"Unsupported object at '{name}': {type(item).__name__}")

# ### recursively read nested rootfile into nested dict, using TDirectories
# def _recursive_rootfile_read(*, rootdirectory):
#     output_dictionary = {}
#     for key in rootdirectory.GetListOfKeys():
#         name = key.GetName()
#         obj = key.ReadObj()
#         # directory -> further recursive looping
#         if obj.InheritsFrom(ROOT.TDirectory.Class()):
#             output_dictionary[name] = _recursive_rootfile_read(obj)
#         else:
#             # tparameter double object -> convert to float
#             if isinstance(obj, ROOT.TParameter("double")):
#                 out_obj = float(obj.GetVal())
#                 output_dictionary[name] = out_obj
#             # # roothist object -> convert to RootHist object
#             # elif isinstance(obj, ROOT.TH1):
#             #     obj.SetDirectory(0) # detach from file to prevent segmentation errors
#             #     out_obj = hist_utils.create_RootHist_from_rootobj(roothist=obj)
#             #     output_dictionary[name] = out_obj
#             # other objects
#             else:
#                 output_dictionary[name] = obj
#     return output_dictionary

# #######################################################

# ### store (nested) dict with items (histograms, numbers) into root file (with internal directory structure)
# def store_dict_as_rootfile(*, input_dictionary, rootfile_path, check_exists=True, verbose=1):
#     if verbose >= 1:
#         console.out(f"attempting to store data in root file {rootfile_path}")
#     # if desired: check if file exists
#     if check_exists:
#         if file.exists(rootfile_path):
#             console.error(f"aborted because the target root file \"{rootfile_path}\" already exists")
#     # open rootfile
#     rootfile = ROOT.TFile(rootfile_path, "RECREATE")
#     # write rootfile contents
#     _recursive_rootfile_write(input_dictionary=input_dictionary, rootdirectory=rootfile)
#     # close rootfile
#     rootfile.Close()
#     if verbose >= 1:
#         console.out(f"done writing to root file")

# ### read (nested) dict with items (histograms, numbers) from root file (with internal directory structure)
# def read_dict_from_rootfile(*, rootfile_path, verbose=1):
#     if verbose >= 1:
#         console.out(f"attempting to read data from root file {rootfile_path}")
#     # open rootfile
#     rootfile = ROOT.TFile.Open(rootfile_path)
#     # read rootfile contents
#     output_dictionary = _recursive_rootfile_read(rootdirectory=rootfile)
#     # close rootfile
#     rootfile.Close()
#     if verbose >= 1:
#         console.out(f"done reading from root file")
#     return output_dictionary


