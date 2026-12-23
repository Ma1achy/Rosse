"""Every picture: record, view, camera. x, y: km east and north... in metres from the site of the record; edge=A: A degrees above the planet's edge."""
LEO = 'alt=410000 sky=2600:2400,900:1600 shafts=1 glow=1'
S = {
 # an Earth-like world from orbit
 'earth-globe': ('earth', 'x=-2500000 y=-3500000 alt=15000000 pitch=-90 fov=46 sun=20 saz=150 sky=11000:3200 shafts=0 roll=20', dict(expo=1.6)),
 'earth-edge-day': ('earth', f'x=0 y=-1500000 {LEO} edge=-5 az=20 fov=46 sun=42 saz=120', dict(expo=1.6)),
 'earth-edge-close': ('earth', f'x=0 y=-1500000 {LEO} edge=0.2 az=20 fov=7 sun=42 saz=120', dict(expo=1.6)),
}
