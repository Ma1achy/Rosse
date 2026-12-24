#!/bin/sh
# develop.sh IN.lin OUT.png [bias=stops ...]
exec python3 "$(dirname "$0")/picture.py" "$@"
