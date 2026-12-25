. tools/remote/common.sh
solve far0 YoungStar 14 256 refine=.6 n0=2000. side=0; solve far1 YoungStar 14 256 refine=.6 n0=2000. side=1
(cd tools/objects/live-jets && python3 bake.py "$R/out/young-far.flow" "$W/far0.npz" "$W/far1.npz" young-star-far); echo "far exit $?"
solve front Front 1 152 refine=.36 stop=.5
(cd tools/objects/live-jets && python3 bake.py "$R/out/front.flow" front "$W/front.npz"); echo "front exit $?"
for s in 0 1; do solve near$s YoungStar 12 400 length=64. n0=2500. amb=.05 wide=.28 tmax=40 side=$s; done
(cd tools/objects/live-jets && python3 bake.py "$R/out/young-near.flow" "$W/near0.npz" "$W/near1.npz" young-star-near); echo "near exit $?"
picture youngstar_middle; (cd "$J" && python3 "$R/tools/remote/middle.py" "$W" "$W"); echo "middle exit $?"
