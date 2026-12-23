while pgrep -f "sh runall3.sh" >/dev/null; do sleep 5; done
rm -f out/seed-2.png out/seed-6.png out/seed-7.png out/seeds.png
for a in approach seeds; do python3 final.py $a > cache/${a}2.log 2>&1; done; echo done > cache/all4.done
