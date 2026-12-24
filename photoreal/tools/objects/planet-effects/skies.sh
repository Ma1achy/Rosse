#!/bin/sh
# sh skies.sh [NAME ...]    the domes every picture stands under, made by sky/ from sky-light's, planet-air's and planet-clouds' code. EL:AZ:GAIN[:KELVIN]; the full moon is a sun 400,000 times fainter.
B=sky/target/release/effects-sky; A=../sky-light/out; mkdir -p out/sky; want="$*"
s() { n=$1; shift; { [ -z "$want" ] || echo " $want " | grep -q " $n "; } && $B out/sky/$n.sky $A "$@" | tail -1; }
s noon suns=50:0:1 heaps=150 w=2560 h=800 spp=1
s low suns=9:0:1 heaps=90 w=2048 h=700 spp=1
s dawn suns=2.2:0:1 heaps=60 w=2048 h=700 spp=1
s set suns=-0.6:0:1 w=2048 h=700 spp=1
s dusk suns=-4:0:1 w=1024 h=512 night=1
s blue suns=-9:0:1 w=1024 h=512 night=1
s night suns=-35:0:1 w=1024 h=512 night=1
s moon suns=38:0:2.5e-6:5200 w=1024 h=512 night=1
s two suns=38:0:0.62:5900,13:75:0.30:3700 heaps=80 w=2048 h=700 spp=1
s clear20 suns=20:0:1 w=1024 h=512
s clear45 suns=45:0:1 w=1024 h=512
s sea suns=5:0:1 air=sea heaps=40 w=2048 h=700 spp=1
s hazy suns=24:0:1 air=hazy w=1024 h=512
