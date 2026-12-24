#!/bin/sh
# sheet.sh FILM EVERY COLUMNS [extra]: a contact sheet of every n-th frame, for a look without waiting for the film.
SHEET=$2 ./target/release/motion-film $1 out/draft $4 && for f in out/draft/$1*.mp4; do ffmpeg -loglevel error -y -i $f -vf "scale=640:-2,tile=$3x$((${5:-24}/$3))" -frames:v 1 ${f%.mp4}.png; done
