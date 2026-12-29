#!/usr/bin/env bash
set -e
# Join tumx session with given name, if not existing create it.

# # Usage: [script-name].sh SESSION_NAME
# if [ $# -ne 1 ]; then
#     echo "Usage: $0 SESSION_NAME" >&2
#     exit 1
# fi
# name="$1"
 
name="l1ds_hscp"

# test if tmux is there
command -v tmux > /dev/null || { echo "Error: tmux is not installed." >&2; exit 1; }
 
# enable scolling
tmux set -g mouse on
# increase line buffer size
set-option -g history-limit 50000

# -A: attach if the session exists, else create it (and attach)
exec tmux new-session -A -s "$name"

# INFO: exit a running tmux session with CTRL+B + D

