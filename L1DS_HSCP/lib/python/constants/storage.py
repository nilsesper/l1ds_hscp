
import dataclasses

#######################################################
###### places where output files can be stored

### one storage. the same file has two paths: store_path/... for crab, and mounted_path/... on lxplus
@dataclasses.dataclass(kw_only=True, frozen=True)
class Storage:
    crab_site: str          # name of the site for crab
    store_path: str         # path for crab, has to start with /store/
    mounted_path: str       # the same directory as normal path on lxplus, empty if it is not mounted there
    grid_url: str           # address for grid commands (gfal-...), only needed if it is not mounted on lxplus
    base_directory: str     # directory for all outputs, relative to the two paths above
    quota_command: str      # command to show the quota, empty if there is none

### all storages, the names (e.g. "EOS_NESPER") are used in the config files
class STORAGE:

    EOS_NESPER = Storage(
        crab_site="T3_CH_CERNBOX",
        store_path="/store/user/nesper",
        mounted_path="/eos/user/n/nesper",
        grid_url="",
        base_directory="l1ds_hscp/nils-v1/DATA",
        quota_command="eos root://eosuser.cern.ch quota",
    )

    T2_RWTH_NESPER = Storage(
        crab_site="T2_DE_RWTH",
        store_path="/store/user/nesper",
        mounted_path="",
        grid_url="davs://grid-webdav.physik.rwth-aachen.de:2889",
        base_directory="l1ds_hscp/nils-v1/DATA",
        quota_command="",
    )

