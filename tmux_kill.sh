#!/usr/bin/env bash
set -e
# Kill the tmux session with the given name.

# # Usage: [script-name].sh SESSION_NAME
# if [ $# -ne 1 ]; then
#     echo "Usage: $0 SESSION_NAME" >&2
#     exit 1
# fi
# name="$1"

name="l1ds_hscp"

command -v tmux > /dev/null || { echo "Error: tmux is not installed." >&2; exit 1; }

# the "=" makes tmux match the exact session name, not a name prefix
if ! tmux has-session -t "=$name" 2> /dev/null; then
    echo "Error: no tmux session named '$name'." >&2
    exit 1
fi

tmux kill-session -t "=$name"
echo "Killed tmux session '$name'."
