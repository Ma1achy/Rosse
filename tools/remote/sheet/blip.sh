S=${SPP:-12}
r() { n=$1; shift; "$B" blip $n.ppm spp=$S calm=0 "$@"; }
r b-far w=1500 h=828 ev=1.0 with=1 wide=250 lens=40 az=182 el=3 sunup=50 sunaz=170
r b-head w=1500 h=828 ev=1.2 with=1 wide=235 lens=28 az=200 el=-9 sunup=44 sunaz=155 lx=22 ly=30 lz=12
r b-rods w=1500 h=828 ev=2.0 with=1 lens=20 ex=-80 ey=80 ez=15 lx=20 ly=58 lz=27 sunup=46 sunaz=200
r b-corner w=1500 h=828 ev=1.2 with=1 lens=22 ex=-68 ey=74 ez=4 lx=25 ly=52 lz=6 sunup=20 sunaz=44
