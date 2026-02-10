#!/bin/bash
set -e

# Default command if no arguments provided
if [ $# -eq 0 ]; then
    exec python scheduler.py --now
else
    # Execute the command passed as arguments
    exec "$@"
fi