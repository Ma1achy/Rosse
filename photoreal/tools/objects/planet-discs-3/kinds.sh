for k in $1; do python3 try.py $k 25 640 > cache/try-$k.txt 2>&1; done; touch cache/kinds.done
