
#######################################################
###### constants for the submission to crab

class CRAB:
    ### name of the config file inside of each crab submission directory, it describes exactly this one crab task
    TASK_CONFIG_FILENAME = "task_cfg.yaml"

    ### states on the crab server in which no job can run (anymore), so there is nothing to kill
    STOPPED_STATES = ["KILLED", "SUBMITFAILED"]
    
    ### after sending a kill request: ask for the status every X seconds, and give up after N tries
    KILL_WAIT_SECONDS = 30
    KILL_WAIT_TRIES = 20

