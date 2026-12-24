"""Every picture: record, view, camera. x, y: metres east and north of the record's place; edge=A: the middle of the picture A degrees above the planet's edge.
expo: how bright a white card in full starlight would be; 1 is just white."""
LEO = 'alt=410000 shafts=1 aa=3'
COAST = 'sky=600:1200,170:1400,48:1500:5:-15 shade=18:640:5:-18,70:640,400:512 pano=1 ax=6500 ay=-22000 landfar=400000'
MARSG = 'x=2000 y=-6000 pano=1'
S = {
 # --- an Earth-like world
 'earth-globe': ('plume', 'x=0 y=900000 alt=17000000 pitch=-90 fov=57 sun=50 saz=70 sky=11000:2200 aa=4 shafts=0 roll=12', dict(expo=1.7)),
 'earth-dayline': ('earth', 'x=-2500000 y=-3000000 alt=15000000 pitch=-90 fov=63 sun=4 saz=100 sky=11000:2200 aa=4 shafts=0 roll=-15', dict(expo=2.2)),
 'earth-edge-day': ('earth', f'x=0 y=-1500000 {LEO} edge=-5 az=20 fov=46 sun=42 saz=120 sky=2600:2600:0:900', dict(expo=1.6)),
 'earth-edge-plume': ('plume', f'x=-900000 y=1100000 {LEO} edge=-5 az=150 fov=46 sun=42 saz=60 sky=2600:2600:0:-500', dict(expo=1.6)),
 'earth-edge-dust': ('plume', f'x=2300000 y=900000 {LEO} edge=-7 az=205 fov=50 sun=48 saz=60 sky=2600:2600:1900:-300', dict(expo=1.6)),
 'earth-edge-close': ('plume', f'x=-900000 y=1100000 {LEO} edge=0.5 az=150 fov=6 sun=42 saz=60 sky=2600:2600:0:-500', dict(expo=1.6)),
 'earth-edge-sunrise': ('earth', f'x=0 y=-1500000 {LEO} edge=0.4 az=285 fov=14 sun=-19.2 saz=285 sky=2600:2600:-2200:-900', dict(expo=.22)),
 'earth-edge-dusk': ('earth', f'x=0 y=-1500000 {LEO} edge=0.4 az=285 fov=14 sun=-21.4 saz=285 sky=2600:2600:-2200:-900', dict(expo=7.)),
 'earth-edge-night': ('earth', f'x=0 y=-1500000 {LEO} edge=1.5 az=60 fov=40 sun=-34 saz=265 glow=1 moon=38:60:6e-7 sky=2600:2600:1200:-800', dict(expo=1.1e6, stars=1.)),
 'earth-10km': ('earth', 'x=17000 y=-56000 alt=10000 az=343 pitch=-9 fov=60 sun=38 saz=250 sky=900:1100,220:1400:0:10 shade=90:640:0:-20,260:512,900:400 finest=3 pano=1 ax=8000 ay=-40000', dict(expo=2.1)),
 'earth-10km-dusk': ('earth', 'x=17000 y=-56000 alt=10000 az=275 pitch=-2 fov=60 sun=1.5 saz=280 sky=900:1100,220:1400:0:10 shade=90:640:0:-20,260:512,900:400 finest=3 pano=1 ax=8000 ay=-40000', dict(meter=1.)),
 'earth-ground': ('earth', f'x=8800 y=-24600 alt=300 abs=1 az=335 pitch=-3 fov=62 sun=24 saz=250 {COAST}', dict(meter=.8)),
 'earth-low-sun': ('earth', f'x=8800 y=-24600 alt=45 az=292 pitch=8 fov=62 sun=9 saz=291 {COAST}', dict(meter=.8)),
 'earth-valley': ('earth', 'pages=$W/valley x=13500 y=22600 alt=1780 abs=1 az=347 pitch=-7 fov=64 sun=8 saz=124 fog=230:0.02:5000 sky=300:700,60:700 shade=30:300,150:300 pano=1 ax=12500 ay=29000 landfar=400000', dict(meter=1.)),
 'earth-shafts': ('earth', 'pages=$W/valley x=12500 y=25000 alt=1250 abs=1 az=130 pitch=8 fov=64 sun=12 saz=124 fog=230:0.0022:5000 sky=300:700,60:700 shade=30:300,150:300 pano=1 ax=12500 ay=29000 landfar=400000', dict(meter=.8)),
 'earth-belt': ('earth', f'x=6000 y=-30000 alt=420 abs=1 az=80 pitch=7 fov=58 sun=-1.8 saz=262 clouds=0 {COAST}', dict(meter=.55, sat=1.2)),
 # --- Mars: the front of a dust storm
 'mars-globe': ('mars', 'x=600000 y=-300000 alt=7000000 pitch=-90 fov=69 sun=25 saz=100 shafts=0', dict(expo=3.2)),
 'mars-edge': ('mars', 'x=700000 y=500000 alt=320000 edge=-6 az=222 fov=46 sun=24 saz=280 shafts=0', dict(expo=2.4)),
 'mars-edge-close': ('mars', 'x=700000 y=500000 alt=320000 edge=1. az=222 fov=9 sun=24 saz=280 shafts=0', dict(expo=2.6)),
 'mars-10km': ('mars', f'{MARSG} storm=-56:-5:260:2.6 fieldname=marsg alt=10000 az=283 pitch=-11 fov=62 sun=16 saz=230', dict(expo=2.8)),
 'mars-ground': ('mars', f'{MARSG} storm=-56:-5:260:2.6 fieldname=marsg alt=1.8 az=283 pitch=4 fov=50 sun=4 saz=276', dict(meter=.05, toe=1.15)),
 # --- Titan
 'titan-globe': ('titan', 'x=0 y=-300000 alt=9000000 pitch=-90 fov=58 sun=28 saz=80 roll=20', dict(expo=2.2)),
 'titan-edge': ('titan', 'alt=1500000 edge=2 az=60 fov=30 sun=22 saz=140', dict(expo=2.4)),
 'titan-edge-close': ('titan', 'alt=1500000 edge=9 az=60 fov=11 sun=4 saz=40', dict(expo=2.2)),
 'titan-10km': ('titan', f'pages=$W/mars2 recolour=1 {MARSG} alt=10000 az=283 pitch=-32 fov=62 sun=30 saz=276', dict(meter=.7)),
 'titan-ground': ('titan', f'pages=$W/mars2 recolour=1 {MARSG} alt=1.8 az=283 pitch=2 fov=62 sun=30 saz=276', dict(meter=.6)),
 # --- Venus
 'venus-globe': ('venus', 'x=0 y=0 alt=17000000 pitch=-90 fov=57 sun=35 saz=85 roll=-10', dict(expo=1.15)),
 'venus-edge': ('venus', 'alt=500000 edge=-3 az=30 fov=36 sun=30 saz=100', dict(expo=1.0)),
 'venus-edge-close': ('venus', 'alt=350000 edge=2.2 az=30 fov=4 sun=3 saz=60', dict(expo=1.)),
 'venus-10km': ('venus', f'pages=$W/mars2 recolour=1 {MARSG} alt=10000 az=283 pitch=-55 fov=62 sun=50 saz=276', dict(meter=1.)),
 'venus-ground': ('venus', f'pages=$W/mars2 recolour=1 {MARSG} alt=1.8 az=283 pitch=2 fov=62 sun=50 saz=276', dict(meter=1.)),
 'venus-tops': ('venus', 'alt=74000 abs=1 az=60 pitch=-4 fov=60 sun=8 saz=75', dict(expo=.8)),
 # --- a hot hydrogen giant; it has no ground, so its "ground" is a view from inside the haze
 'hot-globe': ('hot', 'x=88000000 y=8000000 alt=260000000 pitch=-90 fov=51 sun=90 saz=0', dict(expo=2.2)),
 'hot-night': ('hot', 'x=241000000 y=3000000 alt=260000000 pitch=-90 fov=51 sun=90 saz=0', dict(expo=9000.)),
 'hot-edge': ('hot', 'x=80000000 alt=12000000 edge=-3 az=60 fov=36 sun=90 saz=0', dict(expo=2.6)),
 'hot-inside': ('hot', 'x=114000000 alt=1500000 abs=1 az=275 pitch=2 fov=62 sun=90 saz=0', dict(expo=2.)),
 # --- a moon with thin air
 'moon-globe': ('moon', 'alt=4200000 pitch=-90 fov=63 sun=25 saz=80', dict(expo=3.)),
 'moon-edge': ('moon', 'alt=200000 edge=1 az=75 fov=36 sun=2 saz=80', dict(expo=2.2)),
 'moon-10km': ('moon', 'x=2000 y=-6000 alt=10000 az=283 pitch=-4 fov=62 sun=5 saz=276', dict(expo=3.5)),
 'moon-ground': ('moon', 'x=2000 y=-6000 alt=1.8 az=283 pitch=6 fov=62 sun=-1.5 saz=276', dict(expo=2.5, stars=1.)),
 # --- after an eruption
 'ash-globe': ('ash', 'x=4000000 y=-2600000 alt=15000000 pitch=-90 fov=64 sun=35 saz=90 sky=11000:2200 aa=4 shafts=0', dict(expo=1.5)),
 'ash-edge': ('ash', f'x=2600000 y=-3000000 {LEO} edge=-4 az=75 fov=40 sun=14 saz=60 sky=3400:2800:4200:-2800', dict(expo=1.7)),
 'ash-edge-close': ('ash', f'x=2600000 y=-3000000 {LEO} edge=0.6 az=75 fov=9 sun=-15 saz=75 sky=3400:2800:4200:-2800', dict(expo=.22)),
 'ash-10km': ('ash', 'x=17000 y=-56000 alt=10000 az=275 pitch=-2 fov=60 sun=2 saz=280 sky=900:1100,220:1400:0:10 shade=90:640:0:-20,260:512,900:400 finest=3 pano=1 ax=8000 ay=-40000', dict(meter=1.)),
 'ash-ground': ('ash', f'x=8800 y=-24600 alt=120 abs=1 az=290 pitch=9 fov=62 sun=-3.5 saz=280 {COAST}', dict(meter=1.)),
}
