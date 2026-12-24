#!/bin/sh
# try.sh NAME SHOT key=value ... : draws to out/NAME.raw and a plain out/NAME.png
cd "$(dirname "$0")"; mkdir -p out; n=$1; s=$2; shift 2; ./target/release/reptiles $s out/$n.raw "$@" && python3 plain.py out/$n.raw out/$n.png ${GAIN:-1.6}
