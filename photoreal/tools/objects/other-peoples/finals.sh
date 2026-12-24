# All final pictures: bash finals.sh ; about an hour on four cores. Log in out/go.log
rm -f out/go.log out/more.log
sh go.sh "umbrel-door weft-door toll-door latch-door thrum-door pend-door pend-town thrum-city umbrel-air weft-air toll-town latch-nest" size=1600x1000 spp=30 
X="size=1600x1000 spp=16" bash more.sh
