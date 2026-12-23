sh batch.sh "one:main one:companion one:snow one:giants one:broken kinds"
python3 proplyd.py 1600 > cache/b-proplyd.txt 2>&1
python3 baked.py 480 > cache/baked.txt 2>&1
