
from lib.python import console
from lib.python import path
from lib.python import strings
from lib.python import bash

import yaml

#######################################################

### write to local file
def write(*, filepath, data, verbose=1):
    filepath = path.expanded(path=filepath)
    path.exists_asdir(path=path.dir_of_file(filepath=filepath))
    if verbose >= 1:
        console.out(f"writing to file {filepath}")
    with open(filepath, 'w') as file:
        file.write(data)
    if verbose >= 1:
        console.out(f"done writing to file")

### load from local file
def load(*, filepath, verbose=1):
    filepath = path.exists_asfile(filepath=path.expanded(path=filepath))
    if verbose >= 1:
        console.out(f"reading from file {filepath}")
    with open(filepath, "r") as file:
        content = str(file.read())
    if verbose >= 1:
        console.out(f"done reading from file")
    return content

### copy file to another location
def copy(*, source, target, verbose=1):
    source = path.expanded(path=source)
    path.exists_asfile(filepath=source)
    target = path.expanded(path=target)
    path.exists_asdir(path=path.dir_of_file(filepath=target))
    if verbose >= 1:
        console.out(f"copying file from {source} to {target}")
    return bash.run(command=f'cp {source} {target}\n')

### replace wildcards in text file
def replace_wildcards(*, filepath, wildcards, verbose=1):
    if verbose >= 1:
        console.out(f"replacing wildcards in file {filepath}")
    content = load(filepath=filepath)
    new_content, replace_count = strings.replace_multiple(content=content, replacements=wildcards, verbose=verbose)
    write(filepath=filepath, data=new_content)

### load yaml file, and return dict object
def load_yaml(*, filepath, verbose=1):
    filepath = path.exists_asfile(filepath=path.expanded(path=filepath))
    if verbose >= 1:
        console.out(f"reading from file {filepath}")
    with open(filepath, "r") as file:
        yaml_dict = yaml.safe_load(str(file.read()))
    if verbose >= 1:
        console.out(f"done reading from file")
    return yaml_dict

### write yaml file, from python object (convert to dict first)
def write_yaml(*, filepath, data, verbose=1):
    if verbose >= 1:
        console.out(f"converting data to yaml string")
    yaml_str = yaml.safe_dump(data=data)
    write(filepath=filepath, data=yaml_str)

