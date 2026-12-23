# every kept picture, one after the other: sh batch.sh "<views>" [width]
for v in $1; do n=$(echo $v | tr ':' '-'); python3 views.py $v ${2:-1600} > cache/b-$n.txt 2>&1 || echo "FAILED $v"; done; echo done > cache/batch.done
