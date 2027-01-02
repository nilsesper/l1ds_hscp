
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

### return the content of one directory (only one level), only for storages which are not mounted on lxplus
# returns: list of (type, size in bytes, name), type = "d" for directories and "-" for files
def _list_grid_directory(*, name, directory):
    _, output = bash.run(command=f"gfal-ls -l {full_path(name=name, directory=directory)}", verbose=0)
    output = strings.remove_colors(content=output)
    ### one line of gfal-ls -l looks like this:
    # drwxrwxrwx   0 0     0             0 Jul 15 17:55 test_analysis_hscp_l1
    entries = re.findall(r"^([d-])\S+ +\d+ +\S+ +\S+ +(\d+) +\S+ +\S+ +\S+ +(\S+)", output, re.MULTILINE)
    return [(entry_type, int(size), entry) for entry_type, size, entry in entries]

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
        for entry_type, _, entry in _list_grid_directory(name=name, directory=directory):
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

### return the number of files and their total size in a directory and in all its subdirectories
# returns: number of files, size in bytes
def used_space(*, name, directory):
    n_files, n_bytes = 0, 0
    if is_mounted(name=name):
        for subdirectory, _, filenames in os.walk(full_path(name=name, directory=directory)):
            n_files += len(filenames)
            n_bytes += sum(os.path.getsize(path.join(paths=[subdirectory, filename])) for filename in filenames)
    else:
        for entry_type, size, entry in _list_grid_directory(name=name, directory=directory):
            if entry_type == "d":
                n_files_entry, size = used_space(name=name, directory=path.join(paths=[directory, entry]))
                n_files += n_files_entry
            else:
                n_files += 1
            n_bytes += size
    return n_files, n_bytes

### print the quota of a storage, or only the used space if there is no command to ask for the quota
def print_quota(*, name):
    if get(name=name).quota_command != "":
        bash.run(command=get(name=name).quota_command, verbose=0, live=True)
        return
    directory = get(name=name).base_directory
    if not exists(name=name, directory=directory):
        console.out2(f"{directory} does not exist yet")
        return
    n_files, n_bytes = used_space(name=name, directory=directory)
    console.out2(f"quota not known, used in {directory}: {n_bytes / 1e9:.1f} GB in {n_files} files")

### return the names of all defined storages
def names():
    return [name for name in vars(constants.STORAGE) if not name.startswith("_")]


