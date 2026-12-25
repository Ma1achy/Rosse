. tools/remote/common.sh
solve lit LitGas 1 240 stop=1.3; picture litcone
(cd "$J" && python3 "$R/tools/remote/lit_small.py" "$W" "$W" "$W/volume.npy"); echo "litcone exit $?"
