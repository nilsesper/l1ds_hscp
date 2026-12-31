
from lib.python import console

import os
import subprocess

#######################################################

### environment variables that a clean env keeps
CLEAN_ENV_KEEP = ["HOME", "USER", "LOGNAME", "TERM", "LANG", "KRB5CCNAME", "X509_USER_PROXY"]

### run console command as subprocess in the terminal / bash
# command: bash command string to be executed
# copy_env: if True, copy current bash env, else use clear env
def run(*, command="", copy_env=False, verbose=1, print_cmd=True, print_cmdout=True, always_print_when_retval_not_zero=True, crash_when_retval_not_zero=True, live=False):
    # print info
    already_printed_cmd = False
    if verbose >= 1:
        console.out(f"attempting to execute bash command")
        if print_cmd == True and len(command) > 0:
            for bash_command_line in command.split("\n"):
                if bash_command_line != "":
                    console.out(bash_command_line)
        already_printed_cmd = True
    # prepare cmd string
    bash_command_chained = ""
    is_first = True
    for bash_command_line in command.split("\n"):
            if bash_command_line != "":
                if is_first == False:
                    bash_command_chained += " && "    
                bash_command_chained += f"{bash_command_line}"
                is_first = False
    subprocess_cmd_str = f"script -q -e -c '{bash_command_chained}' /dev/null"
    # copy env if desired
    if copy_env == True:
        # get current env
        cur_env = os.environ.copy()
        # run command with env
        completed_process = subprocess.run(
            subprocess_cmd_str,
            shell=True,
            #check=True,
            executable="/bin/bash",
            env=cur_env,
            capture_output=(not live),
            text=True,
        )
    else:
        clean_env = {name: os.environ[name] for name in CLEAN_ENV_KEEP if name in os.environ}  # new
        clean_env["PATH"] = "/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"                     # new
        clean_env["SHELL"] = "/bin/bash"                                                       # new
        # run command with env
        completed_process = subprocess.run(
            subprocess_cmd_str,
            shell=True,
            #check=True,
            executable="/bin/bash",
            env=clean_env,                                                                     # new
            capture_output=(not live),
            text=True,
        )
    # extract info
    returnvalue = completed_process.returncode
    cmdout = completed_process.stdout or ""
    # stderr remains always empty due to the construction
    # print info
    if verbose >= 1 or (always_print_when_retval_not_zero == True and returnvalue != 0):
        console.out(f"completed bash command with return value {returnvalue}")
        if print_cmd == True and len(command) > 0 and already_printed_cmd == False: # only print cmd once...
            for bash_command_line in command.split("\n"):
                if bash_command_line != "":
                    console.out(bash_command_line)
        if print_cmdout == True and len(cmdout) > 0:
            for cmdout_line in cmdout.split("\n"):
                if cmdout_line != "":
                    if returnvalue == 0:
                        console.out(cmdout_line)
                    else:
                        console.out(cmdout_line)
    # raise exception if desired
    if crash_when_retval_not_zero == True and returnvalue != 0:
        console.error(f"bash command completed with nonzero return value {returnvalue}")
    # return info
    return returnvalue, cmdout

