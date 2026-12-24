# Every sheet of the document, one after another: sh sheets.sh
mkdir -p out/final; q="frost-spade noon-engine warm-slate stay-cradle shade-sledge rolling-jar rock-swimmer weight-purse sun-spoon turning-garden ring-wing noon-hoop crossing-kite five-foot-drill wall-layer rope-walker rot-stove tail-boat asked-clay night-hauler"
sh quiz.sh "$q" out/final/quiz.png
node outlines.ts out/o.pgm && python3 label.py out/o.pgm out/o.json out/final/outlines.png "36 things of six peoples as outlines, each with its maker at work and a person (offline drawing; every box has its own scale)"
node run.ts out all grey=1 spp=16 as=grey; node run.ts out seeds spp=20 > out/seeds.log
for n in rolling-jar noon-engine gust-drill; do sh times.sh $n; done
node run.ts out kin n=noon-engine spp=16 as=kin-noon-engine with=far-knocker:bell:pillar:0:0.0:2.2:0.8; node run.ts out kin n=stir-lamp spp=16 as=kin-stir-lamp with=foot-telephone:throat:float:0:0:0.45:0.4; node run.ts out six n=shade-sledge spp=16 as=six-sledge
echo sheets done
