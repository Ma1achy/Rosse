while pgrep -f "sh runall.sh" >/dev/null; do sleep 5; done
python3 final.py gap > cache/gap2.log 2>&1; rm -f out/bands.png; python3 final.py bands > cache/bands2.log 2>&1; python3 speed.py > cache/speed.log 2>&1; echo done > cache/all.done
