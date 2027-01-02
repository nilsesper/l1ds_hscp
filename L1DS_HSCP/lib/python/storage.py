
from lib.python import console
from lib.python import constants
from lib.python import path
from lib.python import bash
from lib.python import strings

import os
import re

#######################################################

### return the storage with the given name, e.g. "EOS_NESPER", stops with an error if it does not exist
# returns: Storage
def get(*, name):
    if not hasattr(constants.STORAGE, name):
        console.error(f"storage {name} is not defined in lib/python/constants/storage.py")
    return getattr(constants.STORAGE, name)

### return the path of a directory in the storage for crab (/store/...)
def store_path(*, name, directory):
    return path.join(paths=[get(name=name).store_path, directory])

### True = normal directory on lxplus, False = only reachable with grid commands (gfal-...)
def is_mounted(*, name):
    return get(name=name).mounted_path != ""

### return the path of a directory on lxplus (/eos/...), or the address for grid commands (davs://...)
def full_path(*, name, directory):
    if is_mounted(name=name):
        return path.join(paths=[get(name=name).mounted_path, directory])
    return get(name=name).grid_url + store_path(name=name, directory=directory)

### create a directory (includes missing parent directories)
def create_directory(*, name, directory):
    target = full_path(name=name, directory=directory)
    if is_mounted(name=name):
        path.create_directory(path=target)
    else:
        bash.run(command=f"gfal-mkdir -p {target}", verbose=0)

### delete a directory, including everything inside
def delete_directory(*, name, directory):
    ### protection: never delete a directory which is not deep enough to be the output of one single submission
    min_depth = len(get(name=name).base_directory.split("/")) + 2
    if len(directory.strip("/").split("/")) < min_depth:
        console.error(f"{directory} is not the output directory of a submission, it is not deleted")
    target = full_path(name=name, directory=directory)
    if is_mounted(name=name):
        path.delete_directory(path=target)
    else:
        bash.run(command=f"gfal-rm -r {target}", verbose=0)

### return all files in a directory and in all its subdirectories
# returns: list of paths relative to the directory, e.g. "L1ScoutingSelection/crab_.../261231_134024/0000/output_1.root"
def list_files(*, name, directory):
    target = full_path(name=name, directory=directory)
    filepaths = []
    if is_mounted(name=name):
        for subdirectory, _, filenames in os.walk(target):
            for filename in filenames:
                filepaths.append(os.path.relpath(path.join(paths=[subdirectory, filename]), target))
    else:
        ### one line of gfal-ls -l looks like this, the first letter is d for directories and - for files:
        # drwxrwxrwx   0 0     0             0 Jul 15 17:55 test_analysis_hscp_l1
        _, output = bash.run(command=f"gfal-ls -l {target}", verbose=0)
        output = strings.remove_colors(content=output)
        for entry_type, entry in re.findall(r"^([d-])\S+ +\d+ +\S+ +\S+ +\d+ +\S+ +\S+ +\S+ +(\S+)", output, re.MULTILINE):
            if entry_type == "d":
                files_in_entry = list_files(name=name, directory=path.join(paths=[directory, entry]))
                filepaths += [path.join(paths=[entry, filepath]) for filepath in files_in_entry]
            else:
                filepaths.append(entry)
    return sorted(filepaths)

### return the path of something inside of the base directory (".../DATA/"), e.g. "REKBMTF_FRANCESCO" -> "l1ds_hscp/nils-v1/DATA/REKBMTF_FRANCESCO"
# protection: stops with an error if the path could leave the base directory, or has unusual characters
def inside_base_directory(*, name, subpath):
    if not re.fullmatch(r"[\w./-]*", subpath) or ".." in subpath or subpath.startswith("/"):
        console.error(f"path {subpath} is not valid, it has to be relative to {get(name=name).base_directory}")
    return os.path.normpath(path.join(paths=[get(name=name).base_directory, subpath]))

### print the content of a directory (only one level) to the terminal
def print_directory(*, name, directory):
    command = "ls -lh" if is_mounted(name=name) else "gfal-ls -l -H"
    bash.run(command=f"{command} {full_path(name=name, directory=directory)}", verbose=0, live=True)

### check if a file or directory exists
def exists(*, name, directory):
    target = full_path(name=name, directory=directory)
    if is_mounted(name=name):
        return os.path.exists(target)
    returnvalue, _ = bash.run(command=f"gfal-stat {target}", verbose=0, always_print_when_retval_not_zero=False, crash_when_retval_not_zero=False)
    return returnvalue == 0

### move or rename a file or directory inside of the same storage, stops with an error if the target exists already
def move(*, name, source, target):
    if exists(name=name, directory=target):
        console.error(f"{target} exists already in {name}, nothing is moved")
    command = "mv" if is_mounted(name=name) else "gfal-rename"
    bash.run(command=f"{command} {full_path(name=name, directory=source)} {full_path(name=name, directory=target)}", verbose=0)

