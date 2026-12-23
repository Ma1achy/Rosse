#!/bin/bash
# pics.sh SHEET COLUMNS WORLD "options" groups... : draws and joins; meant to run in the background
cd "$(dirname "$0")"; S=$1; C=$2; W=$3; O=$4; shift 4; ./run.sh $W "$O" "$@" | cut -c1-170; python3 sheet.py out/$S.png $C ${SW:-1000} $(echo "$@" | tr ', ' '\n\n')
