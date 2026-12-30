
import rich
import sys
import os
import subprocess

### print to terminal
def out(s):
    rich.print(f"{s}")

### print to terminal (indented, like "info2")
def out2(s):
    rich.print(f"    {s}")

### raise exception in terminal, the program is stopped
def error(s):
    raise Exception(f"{color.red}\n{s}{color.reset}")

### console text foreground colors
class color:
    # resets fg and bg
    reset ='\033[0m'
    # normal
    black ='\033[0;30m'
    red ='\033[0;31m'
    green ='\033[0;32m'
    yellow ='\033[0;33m'
    blue ='\033[0;34m'
    purple ='\033[0;35m'
    cyan ='\033[0;36m'
    white ='\033[0;37m'
    # bold
    bold_black ='\033[1;30m'
    bold_red ='\033[1;31m'
    bold_green ='\033[1;32m'
    bold_yellow ='\033[1;33m'
    bold_blue ='\033[1;34m'
    bold_purple ='\033[1;35m'
    bold_cyan ='\033[1;36m'
    bold_white ='\033[1;37m'

### console text background colors
class bgcolor:
    # resets fg and bg
    reset ='\033[0m'
    # normal
    black ='\033[0;40m'
    red ='\033[0;41m'
    green ='\033[0;42m'
    yellow ='\033[0;43m'
    blue ='\033[0;44m'
    purple ='\033[0;45m'
    cyan ='\033[0;46m'
    white ='\033[0;47m'

### suppress print statements (redirect from stdout away to devnull)
# usage: execute code where print should be suppressed inside "with noprint():"
class noprint:
    # when entering "with"
    def __enter__(self):
        self.original_stdout = sys.stdout
        sys.stdout = open(os.devnull, 'w')
    # when exiting "with"
    def __exit__(self, exc_type, exc_val, exc_tb):
        sys.stdout.close()
        sys.stdout = self.original_stdout

### print header with relative file path
def header(*, relative_script_path=None, verbose=1):
    print(f"{color.cyan}++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++{color.reset}")
    if relative_script_path is not None:
        if len(relative_script_path) < 52:
                relative_script_path += " "*(52-len(relative_script_path))
    else:
        relative_script_path = 52*" "
    print(f"{color.cyan}+++{color.bold_white} L1DS_HSCP{color.white}/{relative_script_path} {color.cyan}+++{color.reset}")
    print(f"{color.cyan}++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++{color.reset}")

### print footer
def footer(*, verbose=1):
    print(f"{color.cyan}++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++{color.reset}")

### environment variables that a clean env keeps
CLEAN_ENV_KEEP = ["HOME", "USER", "LOGNAME", "TERM", "LANG", "KRB5CCNAME", "X509_USER_PROXY"]

### run console command as subprocess in the terminal / bash
# command: bash command string to be executed
# copy_env: if True, copy current bash env, else use clear env
def command(*, command="", copy_env=False, verbose=1, print_cmd=True, print_cmdout=True, always_print_when_retval_not_zero=True, crash_when_retval_not_zero=True, live=False):
    # print info
    already_printed_cmd = False
    if verbose >= 1:
        out(f"attempting to execute bash command")
        if print_cmd == True and len(command) > 0:
            for bash_command_line in command.split("\n"):
                if bash_command_line != "":
                    out(bash_command_line)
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
        out(f"completed bash command with return value {returnvalue}")
        if print_cmd == True and len(command) > 0 and already_printed_cmd == False: # only print cmd once...
            for bash_command_line in command.split("\n"):
                if bash_command_line != "":
                    out(bash_command_line)
        if print_cmdout == True and len(cmdout) > 0:
            for cmdout_line in cmdout.split("\n"):
                if cmdout_line != "":
                    if returnvalue == 0:
                        out(cmdout_line)
                    else:
                        out(cmdout_line)
    # raise exception if desired
    if crash_when_retval_not_zero == True and returnvalue != 0:
        error(f"bash command completed with nonzero return value {returnvalue}")
    # return info
    return returnvalue, cmdout

