"""Candidates + position guard. Coordinates are J2000 degrees typed from memory (good to ~0.02 deg), NOT read from the pages."""
import math
BANNED={'NGC628':(24.17,15.78),'NGC1300':(49.92,-19.41),'NGC891':(35.64,42.35),'NGC5457':(210.80,54.35),'NGC3034':(148.97,69.68),
'NGC3031':(148.89,69.07),'NGC4676':(191.54,30.73),'NGC3351':(160.99,11.70),'NGC4321':(185.73,15.82),'NGC2403':(114.21,65.60),
'NGC4594':(189.998,-11.62),'NGC5907':(228.97,56.33),'NGC5055':(198.96,42.03),'NGC4736':(192.72,41.12),'NGC5236':(204.25,-29.87),'NGC5474':(211.26,53.66)}
E='esahubble';O='eso';N='noirlab'
# name, ra, dec, kind, host, id, link status (search = page surfaced by web search under that object name), facts surfaced by search
T=[('M51',202.47,47.20,'grand design Sbc',E,'heic0506a','FoV 9.56x6.64 arcmin; ACS B435 V555 Ha658 I814'),
('NGC2841',140.51,50.98,'flocculent Sb, tilted',E,'heic1104a','FoV 2.58x2.02 arcmin; WFC3 U336 V547 Ha657 I814'),
('NGC4414',186.61,31.22,'flocculent Sc, tilted',E,'opo9925a','WFPC2, 3 filters; 60 Mly (51 Mly on potw2444a)'),
('NGC5866',226.62,55.76,'edge-on S0',E,'opo0624b','ACS blue/green/red; 44 Mly'),
('NGC4526',188.51,7.70,'S0, tilted, dust disc',E,'potw1442a','FoV 2.60x2.26 arcmin; 3120x2715 px; WFPC2'),
('NGC1672',71.43,-59.25,'barred SBb',E,'heic0706a','FoV 4.42x3.17 arcmin'),
('UGC12158',340.55,19.99,'barred SBb',E,'potw1035a','FoV 2.33x2.00 arcmin'),
('NGC2525',121.41,-11.43,'barred SBc',E,'heic2018b','FoV 2.42x2.59 arcmin'),
('NGC3370',161.77,17.27,'unbarred Sc',E,'opo0324b','ACS; 90 Mly'),
('NGC1309',50.53,-15.40,'Sbc face-on',E,'opo0607a','100 Mly'),
('NGC5584',215.60,-0.39,'Scd',E,'potw1112a','70 Mly'),
('NGC3344',160.88,24.92,'Sbc weak bar',E,'heic1803a','20 Mly; id inferred from news page heic1803'),
('NGC634',24.58,35.36,'Sa tilted',E,'potw1122a','ACS; 250 Mly'),
('NGC1566',65.00,-54.94,'grand design Sbc',E,'potw1422a','2014 release (chosen because older than PHANGS)'),
('NGC4302',185.43,14.60,'edge-on Sc (with NGC4298)',E,'heic1709a','mosaic, Jan 2017'),
('NGC4565',189.09,25.99,'edge-on Sb',E,'potw1228a','40 Mly'),
('NGC4631',190.53,32.54,'edge-on Sd',E,'potw1146a','19 Mly'),
('M106',184.74,47.30,'tilted Sbc',E,'heic1302a','Hubble + amateur data mix; >20 Mly'),
('NGC1132',43.22,-1.27,'giant elliptical',E,'heic0804a','300 Mly (320 in release text)'),
('NGC3923',177.76,-28.81,'shell elliptical',E,'potw1519a','90 Mly'),
('NGC1316',50.67,-37.21,'dusty early type',E,'opo0511a',''),
('M87',187.71,12.39,'giant elliptical',E,'opo1018a','55 Mly; page is a multi-image panel, needs care'),
('NGC1232',47.44,-20.58,'face-on Sc',O,'eso9845d','VLT FORS1 U360 10min, B420 6min, R600 2.5min; 60 Mly'),
('NGC1365',53.40,-36.14,'barred SBb',O,'eso9920f','VLT FORS1 B V R; about 7x7 arcmin; id-to-FORS1 match unconfirmed'),
('NGC1097',41.58,-30.27,'barred SBb',O,'eso0438d','VLT VIMOS B V R, Dec 2004'),
('NGC1398',54.72,-26.34,'barred ringed SBab',O,'potw1801a','VLT FORS2; 65 Mly'),
('NGC6744',287.44,-63.86,'face-on Sbc',O,'eso1118a','MPG/ESO 2.2m WFI; 30 Mly'),
('NGC253',11.89,-25.29,'tilted Sc',O,'eso0902a','MPG/ESO 2.2m WFI, four filters'),
('NGC4945',196.36,-49.47,'near edge-on',O,'eso9922a','MPG/ESO 2.2m WFI, 1999'),
('M33',23.46,30.66,'flocculent Scd',N,'noao-m33lgs_ubvIha','Mayall 4m Mosaic, U B V I Ha'),
('NGC6946',308.72,60.15,'face-on Scd',N,'noao-ngc6946kpno','Mayall 4m Mosaic, U B V I Ha, 2008'),
('NGC7331',339.27,34.42,'tilted Sb',N,'noao-02325','Mayall 4m, 1975 exposure'),
('M31',10.68,41.27,'tilted Sb',N,'noao-m31lgs_ubvIha','Mayall 4m Mosaic, U B V I Ha; about 600 Mpx: only smallest size')]
# Legacy Survey cutouts: exact pixel scale by request, layer ls-dr9 (grz -> B,G,R). Availability of coverage unchecked.
LEGACY=[('NGC3521',166.45,-0.04,'flocculent Sbc',.4),('NGC3628',170.07,13.59,'edge-on Sb pec',.5),('NGC1055',40.44,0.44,'edge-on Sb',.4),
('NGC3190',154.52,21.83,'near edge-on Sa',.262),('NGC4565',189.09,25.99,'edge-on Sb',.6),('M87',187.71,12.39,'giant elliptical',.4),
('NGC1387',54.24,-35.51,'S0',.262)]
def sep(a,b):
    r1,d1,r2,d2=map(math.radians,(*a,*b))
    return math.degrees(2*math.asin(math.sqrt(math.sin((d2-d1)/2)**2+math.cos(d1)*math.cos(d2)*math.sin((r2-r1)/2)**2)))
def check(name,ra,dec):
    s,b=min((sep((ra,dec),p),k) for k,p in BANNED.items())
    return b,s,(s>1 and name.replace(' ','') not in BANNED)
def page(h,i): return {'esahubble':f'https://esahubble.org/images/{i}/','eso':f'https://www.eso.org/public/images/{i}/','noirlab':f'https://noirlab.edu/public/images/{i}/'}[h]
def img(h,i,size):   # URL pattern from memory, unverified
    return {'esahubble':f'https://cdn.esahubble.org/archives/images/{size}/{i}.jpg','eso':f'https://cdn.eso.org/images/{size}/{i}.jpg','noirlab':f'https://noirlab.edu/public/media/archives/images/{size}/{i}.jpg'}[h]
def legacy(ra,dec,scale,size=1600): return f'https://www.legacysurvey.org/viewer/jpeg-cutout?ra={ra}&dec={dec}&layer=ls-dr9&pixscale={scale}&size={size}'
