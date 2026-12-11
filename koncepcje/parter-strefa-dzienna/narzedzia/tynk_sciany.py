import json
from shapely.geometry import Polygon, box, Point, LineString
from shapely.ops import unary_union
z=json.load(open('/home/user/glowny/koncepcje/parter-strefa-dzienna/zone.json'))
P=lambda r: Polygon(r['o'],[h for h in r.get('h',[])]).buffer(0)
def wrect(w):
  return box(min(w['x0'],w['x1']),min(w['y0'],w['y1']),max(w['x0'],w['x1']),max(w['y0'],w['y1']))
def pieces(foot,closed,minA=1e4):
  fr=foot.difference(closed)
  gs=[fr] if fr.geom_type=='Polygon' else list(fr.geoms)
  ext=foot.exterior
  for g in gs:
    if g.area>minA: print('   kawałek',round(g.area/1e4,1),'m2 dotyka obrysu' if g.exterior.distance(LineString(ext.coords))<=3 else '', [round(v) for v in g.bounds])
  return [g for g in gs if g.area>minA]
def edges(g):
  for ring in [g.exterior]+list(g.interiors):
    c=list(ring.coords)
    for a,b in zip(c,c[1:]): yield a,b
def run(name,foot,closed,height_fn,openings,labels):
  ps=pieces(foot,closed); OL=LineString(foot.exterior.coords)
  tot=0;rows=[]
  for g in ps:
    A=0
    for a,b in edges(g):
      L=((a[0]-b[0])**2+(a[1]-b[1])**2)**.5
      m=((a[0]+b[0])/2,(a[1]+b[1])/2)
      if Point(m).distance(OL)<3: continue
      A+=L*height_fn(m)
    # nazwa
    nm=[t for t,x,y in labels if g.contains(Point(x,y))]
    if nm: rows.append([', '.join(nm),g.area/1e4,A/1e4,g])
  # otwory
  ded=0
  for o,h in openings:
    x0,y0,x1,y1=o.bounds; along=(x1-x0)>=(y1-y0); w=(x1-x0) if along else (y1-y0)
    cx,cy=(x0+x1)/2,(y0+y1)/2
    probes=[(cx,y0-4),(cx,y1+4)] if along else [(x0-4,cy),(x1+4,cy)]
    room=[g for g in ps if any(g.contains(Point(x,y)) for t,x,y in labels)]
    n=sum(1 for p in probes if any(g.contains(Point(p)) for g in room))
    ded+=n*w*h
  gross=sum(r[2] for r in rows)
  return rows,gross,ded/1e4
# ---------- PARTER ----------
HN,HR=290,595
lab0=[['Salon',300,200],['Jadalnia / kuchnia',300,800],['Hol',-300,530],['Gabinet',-450,150],['WC',-135,335],['Garderoba',-500,900],['Schody',-80,790],['Spiżarnia',-190,1000],['Siłownia',-40,1500],['Garaż',-1080,1180],['Techniczne',-490,1378],['Kotłownia',-490,1560],['Korytarz',-500,1190]]
wins=z['wins']
closedG=unary_union([P(w) for w in z['walls']]+[P(w) for w in z['ins']]+[P(w) for w in z['heads']]+[wrect(w).buffer(.5) for w in wins]+[box(a,c,b,d) for a,b,c,d in z['OG']+z['OW']]+[box(531,394,600,1303)])
footG=P(z['foot'])
def hG(m):
  x,y=m
  if x<-664 and y>1043: return 256          # garaż
  if y>1290 and x>-345: return 256          # siłownia
  if -664<x<-339 and y>1290: return 256     # techniczne, kotłownia
  if x>95 and y<396: return HR              # salon – pustka 2 kondygnacje
  return HN
openG=[(P(w),205) for w in z['heads']]+[(wrect(w),(w['top']-w['sill'])) for w in wins if not w['name'].startswith('D1')]+[(box(-577,438,-529,625),240),(box(531,480,556,750),240),(box(531,850,556,1090),240),(box(556,0,600,394),555)]
rowsG,grossG,dedG=run('parter',footG,closedG,hG,openG,lab0)
extraG=394*(HR-HN)/1e4  # ściana nad wnęką TV od strony salonu (x=102)
# ---------- PIĘTRO ----------
U=z['UP'];HC=265
closedU=unary_union([P(w) for w in U['walls']]+[P(w) for w in U['ins']]+[box(d['x0'],d['y0'],d['x1'],d['y1']).buffer(.5) for d in U['doors']]+[wrect(w).buffer(.5) for w in U['wins']]+[box(a,c,b,d) for a,b,c,d in z['OU']])
footU=P(U['footS'])
def hU(m):
  x,y=m
  if x>95 and y<406: return 0   # ściany pustki salonu – policzone w salonie
  return HC
openU=[(box(d['x0'],d['y0'],d['x1'],d['y1']),202) for d in U['doors']]+[(wrect(w),240-w.get('sill',0)) for w in U['wins']]
import sys
rowsU,grossU,dedU=run('pietro',footU,closedU,hU,openU,U['labels'])
for nm,rows,gross,ded in [('PARTER',rowsG,grossG,dedG),('PIĘTRO',rowsU,grossU,dedU)]:
  print('==',nm)
  for r in sorted(rows,key=lambda r:-r[2]): print(f'  {r[0]:40s} podłoga {r[1]:6.1f} m2  ściany brutto {r[2]:7.1f} m2')
  print(f'  brutto {gross:.1f}  otwory {ded:.1f}  netto {gross-ded:.1f}')

#print(,[(w['name'],round(abs(w['x1']-w['x0']) if w['ax']=='x' else abs(w['y1']-w['y0'])),w['sill'],w['top']) for w in wins])
