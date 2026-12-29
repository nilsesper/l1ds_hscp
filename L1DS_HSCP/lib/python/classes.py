
from types import SimpleNamespace

### convert dict to class object
def from_dict(*, dict):
    return SimpleNamespace(**dict)

### convert class object to dict
def to_dict(*, object):
    return dict(vars(object))


