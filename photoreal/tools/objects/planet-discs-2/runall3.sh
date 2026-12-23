while pgrep -f "sh runall2.sh" >/dev/null; do sleep 5; done
for a in broken heavy young; do python3 final.py $a > cache/${a}2.log 2>&1; done; echo done > cache/all3.done
