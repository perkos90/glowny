src=open(__file__.replace('tynk_sciany_netto.py','tynk_sciany.py')).read().split("rowsG,grossG,dedG")[0]
exec(src)
def hit(g,pts): return any(g.contains(Point(p)) for p in pts)
def net(foot,closed,hfn,opens,labels):
  ps=[g for g in pieces(foot,closed) if any(g.contains(Point(x,y)) for t,x,y in labels)]
  OL=LineString(foot.exterior.coords); out=[]
  for g in ps:
    A=0
    for a,b in edges(g):
      m=((a[0]+b[0])/2,(a[1]+b[1])/2)
      if Point(m).distance(OL)<3: continue
      A+=((a[0]-b[0])**2+(a[1]-b[1])**2)**.5*hfn(m)
    D=0
    for o,h in opens:
      x0,y0,x1,y1=o.bounds; al=(x1-x0)>=(y1-y0); w=(x1-x0) if al else (y1-y0); cx,cy=(x0+x1)/2,(y0+y1)/2
      ds=range(4,60,4)
      for side in ([[(cx,y0-d) for d in ds],[(cx,y1+d) for d in ds]] if al else [[(x0-d,cy) for d in ds],[(x1+d,cy) for d in ds]]):
        if hit(g,side): D+=w*h
    out.append((', '.join(t for t,x,y in labels if g.contains(Point(x,y))),round(A/1e4,1),round(D/1e4,1),round((A-D)/1e4,1)))
  return out
U=z['UP'];HC=265
closedU=unary_union([P(w) for w in U['walls']]+[P(w) for w in U['ins']]+[box(d['x0'],d['y0'],d['x1'],d['y1']).buffer(.5) for d in U['doors']]+[wrect(w).buffer(.5) for w in U['wins']]+[box(a,c,b,d) for a,b,c,d in z['OU']])
openU=[(box(d['x0'],d['y0'],d['x1'],d['y1']),202) for d in U['doors']]+[(wrect(w),240-w.get('sill',0)) for w in U['wins']]
hU=lambda m: 0 if (m[0]>95 and m[1]<406) else HC
for t,rows in [('PARTER',net(footG,closedG,hG,openG,lab0)),('PIETRO',net(P(U['footS']),closedU,hU,openU,U['labels']))]:
  print(t); [print('  ',r) for r in rows]; print('  suma brutto',round(sum(r[1] for r in rows),1),'otwory',round(sum(r[2] for r in rows),1),'netto',round(sum(r[3] for r in rows),1))
