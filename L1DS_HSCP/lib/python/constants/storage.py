
import dataclasses

#######################################################
###### places where output files can be stored

### one storage. the same file has two paths: store_path/... for crab, and mounted_path/... on lxplus
@dataclasses.dataclass(kw_only=True, frozen=True)
class Storage:
    crab_site: str          # name of the site for crab
    store_path: str         # path for crab, has to start with /store/
    mounted_path: str       # the same directory as normal path on lxplus
    base_directory: str     # directory for all outputs, relative to the two paths above

### all storages, the names (e.g. "CERNBOX") are used in the config files
class STORAGE:
    EOS_NESPER = Storage(
        crab_site="T3_CH_CERNBOX",
        store_path="/store/user/nesper",
        mounted_path="/eos/user/n/nesper",
        base_directory="l1ds_hscp/nils-v1/DATA",
    )

