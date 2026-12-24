#!/bin/sh
# dive.sh DIR name...: linear light to pictures, with the balance each place asks for (DIR/name.txt)
d=$1; shift; for n in "$@"; do python3 -W ignore develop.py $d/$n.lin $d/$n.png --auto 1 $(cat $d/$n.txt) $EXTRA; done
