S=${SPP:-16}
r() { n=$1; shift; "$B" blip $n.ppm spp=$S calm=0 "$@"; }
r b-whole w=1840 h=838 ev=1.4 with=1 wide=432 lens=45 az=181 el=1 sunup=52 sunaz=165 lx=4 lz=2 bx=10
r b-far w=1500 h=828 ev=1.0 with=1 wide=250 lens=40 az=182 el=3 sunup=50 sunaz=170
r b-head w=1500 h=828 ev=1.2 with=1 wide=235 lens=28 az=200 el=-9 sunup=44 sunaz=155 lx=22 ly=30 lz=12
r b-rods w=1500 h=828 ev=2.0 with=1 lens=22 ex=-110 ey=88 ez=-8 lx=-25 ly=58 lz=10 sunup=3 sunaz=116
r b-corner w=1500 h=700 ev=2.0 with=1 lens=22 ex=-150 ey=92 ez=1 lx=-25 ly=61 lz=4 sunup=-5 sunaz=113
r b-prow w=1500 h=828 ev=1.4 with=1 wide=120 lens=40 az=165 el=10 sunup=44 sunaz=165 lx=15 ly=80 lz=12
