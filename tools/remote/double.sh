. tools/remote/common.sh
solve doubleA RadioJets 21 144 kind=double refine=.5; solve doubleB RadioJets 22 144 kind=double refine=.5
(cd tools/objects/live-jets && python3 bake_radio.py "$R/out/double.flow" double "$W/doubleB.npz" "$W/doubleA.npz"); echo "double exit $?"
