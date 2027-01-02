import json, numpy as np
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS=None
BASE='/workspace/work/aden-idle-rpg/bake_20270102_new_island_v2/'
W=np.array(Image.open(BASE+'walkable_mask.png').convert('L'))>127
H,Wd=W.shape
asp=Wd/H  # 1.7777

coastal=json.load(open('/workspace/work/aden-idle-rpg/design_20270102_coastal_3_monsters/coastal_3_defs.json'))
cz={z['id']:z for z in coastal['islandV2']['proposedZones']}

ZONES=[
 dict(id='isl_plaza', code='TP', name='① 태초 마을 원형 광장', short='태초 마을', lvMin=1, lvMax=3, terrain='plaza',
      anchors=[[0.173,0.4914],[0.25,0.43],[0.24,0.56],[0.20,0.70],[0.16,0.30]],
      spawn=[0.173,0.4914], pool={'slime':480,'goblin':330,'kobalt':186,'gold_slime':4},
      camps=[{'u':0.25,'v':0.43,'size':3},{'u':0.24,'v':0.56,'size':2},{'u':0.20,'v':0.70,'size':2},{'u':0.16,'v':0.30,'size':2}]),
 dict(id='isl_meadow_w', code='MW', name='서부 초원', short='서부 초원', lvMin=2, lvMax=4, terrain='grass',
      anchors=[[0.33,0.33],[0.33,0.66],[0.07,0.20],[0.05,0.78],[0.27,0.16],[0.40,0.22]],
      spawn=[0.33,0.33], pool={'slime':380,'goblin':360,'kobalt':240,'gold_slime':4},
      camps=[{'u':0.33,'v':0.33,'size':3},{'u':0.33,'v':0.66,'size':2},{'u':0.07,'v':0.20,'size':2},{'u':0.05,'v':0.78,'size':2},{'u':0.27,'v':0.16,'size':1}]),
 dict(id='isl_meadow_n', code='MN', name='북쪽 초원 · 옥빛 샘', short='북쪽 초원', lvMin=4, lvMax=6, terrain='grass',
      anchors=[[0.395,0.186],[0.50,0.29],[0.50,0.08],[0.40,0.38],[0.33,0.18]],
      spawn=[0.395,0.186], pool={'goblin':380,'kobalt':360,'slime':200,'orc':56,'gold_slime':4},
      camps=[{'u':0.395,'v':0.186,'size':3},{'u':0.50,'v':0.29,'size':2},{'u':0.50,'v':0.08,'size':2},{'u':0.40,'v':0.38,'size':2},{'u':0.33,'v':0.18,'size':1}]),
 dict(id='isl_avenue_w', code='AW', name='중앙 대로 서부', short='대로 서부', lvMin=4, lvMax=6, terrain='road',
      anchors=[[0.34,0.4992],[0.42,0.4992],[0.48,0.4992],[0.30,0.50]],
      spawn=[0.42,0.4992], pool={'goblin':360,'kobalt':360,'slime':220,'orc':56,'gold_slime':4},
      camps=[{'u':0.34,'v':0.4992,'size':3},{'u':0.42,'v':0.4992,'size':2},{'u':0.48,'v':0.4992,'size':2},{'u':0.30,'v':0.50,'size':1}]),
 dict(id='isl_avenue_e', code='AE', name='중앙 대로 동부', short='대로 동부', lvMin=6, lvMax=8, terrain='road',
      anchors=[[0.56,0.4992],[0.63,0.4992],[0.70,0.4992],[0.78,0.4993]],
      spawn=[0.63,0.4992], pool={'kobalt':320,'orc':300,'poison_goblin':220,'hard_slime':156,'gold_slime':4},
      camps=[{'u':0.56,'v':0.4992,'size':3},{'u':0.63,'v':0.4992,'size':2},{'u':0.70,'v':0.4992,'size':2},{'u':0.78,'v':0.4993,'size':1}]),
 dict(id='isl_causeway', code='CW', name='동단 고딕 석교', short='고딕 석교', lvMin=8, lvMax=10, terrain='causeway',
      anchors=[[0.86,0.4993],[0.91,0.4993],[0.96,0.4993],[0.83,0.4993]],
      spawn=[0.90,0.4993], pool={'orc':300,'poison_goblin':300,'hard_slime':220,'mine_kobalt':140,'goblin_chief':36,'gold_slime':4},
      camps=[{'u':0.86,'v':0.4993,'size':2},{'u':0.91,'v':0.4993,'size':2},{'u':0.96,'v':0.4993,'size':1}]),
 dict(id='isl_meadow_s', code='MS', name='남서 초원 · 백사장 길목', short='남서 초원', lvMin=10, lvMax=13, terrain='grass',
      anchors=[[0.44,0.72],[0.48,0.62],[0.40,0.60],[0.34,0.75],[0.50,0.78]],
      spawn=[0.44,0.72], pool={'mine_kobalt':260,'poison_goblin':260,'hobgoblin':200,'orc':180,'hard_slime':96,'gold_slime':4},
      camps=[{'u':0.44,'v':0.72,'size':3},{'u':0.48,'v':0.62,'size':2},{'u':0.40,'v':0.60,'size':2},{'u':0.34,'v':0.75,'size':1}]),
]
for zid in ['south_beach','shallow_lagoon','dark_pond','se_ruins','ne_ruins']:
    z=cz[zid]
    ZONES.append(dict(id=z['id'],code=z['code'],name=z['name'],short=z['short'],lvMin=z['lvMin'],lvMax=z['lvMax'],terrain=z.get('terrain'),
        anchors=z['anchors'],spawn=z['spawn'],pool=z['pool'],camps=z['camps']))

def zone_at(u,v):
    best=None; bd=1e18
    for z in ZONES:
        for a in z['anchors']:
            du=(u-a[0])*asp; dv=(v-a[1]); d=du*du+dv*dv
            if d<bd: bd=d; best=z
    return best

# anchors walk check
for z in ZONES:
    for a in z['anchors']:
        cx=min(Wd-1,int(a[0]*Wd)); cy=min(H-1,int(a[1]*H))
        if not W[cy,cx]: print('ANCHOR NOT WALK', z['id'], a)
    for c in z['camps']:
        cx=min(Wd-1,int(c['u']*Wd)); cy=min(H-1,int(c['v']*H))
        if not W[cy,cx]: print('CAMP NOT WALK', z['id'], c)

# render zone map over preview
pv=Image.open(BASE+'tiers/preview_2k5.jpg').convert('RGB').resize((1344,756))
arr=np.array(pv).astype(np.float32)
cols={}
rng=np.random.RandomState(7)
for i,z in enumerate(ZONES):
    cols[z['id']]=np.array([[rng.randint(40,255),rng.randint(40,255),rng.randint(40,255)]],dtype=np.float32)
out=arr.copy()
for y in range(756):
    v=(y+0.5)/756
    for x in range(1344):
        u=(x+0.5)/1344
        z=zone_at(u,v)
        out[y,x]=arr[y,x]*0.55+cols[z['id']][0]*0.45
img=Image.fromarray(out.astype(np.uint8))
d=ImageDraw.Draw(img)
for z in ZONES:
    for a in z['anchors']:
        x=int(a[0]*1344); y=int(a[1]*756)
        d.ellipse([x-5,y-5,x+5,y+5],fill=(255,255,255),outline=(0,0,0))
    a=z['anchors'][0]
    d.text((int(a[0]*1344)+6,int(a[1]*756)-14), z['id'], fill=(255,255,255))
img.save('zones_design_v1.png')
print('zones',len(ZONES))
for z in ZONES:
    tot=sum(c['size'] for c in z['camps'])
    print(z['id'], z['lvMin'], z['lvMax'], 'camps',len(z['camps']),'slots',tot, 'pool',sum(z['pool'].values()))
