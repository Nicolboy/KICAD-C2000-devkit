"""place_devkit.py entree sortie : devkit C, tous les CMS sur le dessus, decouplages contre les broches de U1."""
import sys,pcbnew
b=pcbnew.LoadBoard(sys.argv[1]); m=1000000; V=lambda x,y:pcbnew.VECTOR2I(round(x*m),round(y*m)); F=lambda r:b.FindFootprintByReference(r)
P={'C1':(138.12,52.07),'C2':(138.17,59.6),'C3':(131.3,48.3),'C4':(131.33,54.66),'U2':(138.17,55.82),'U3':(131.33,51.34),'R2':(141.9,54.4),'C14':(135.9,47.6),
 'R1':(137.5,71.79),'R3':(139.2,77.0),'R4':(140.9,73.4),'C6':(134.9,79.6),'C12':(137.1,79.6),'C10':(129.9,86.25),'C11':(145.5,85.0),'C5':(145.5,88.6),'C8':(136.2,96.45),'C13':(131.7,97.6),'R5':(137.6,100.9)}
# pastille 1 : direction voulue, choisie pour etre du cote de la broche a decoupler
D={'C10':(0,-1),'C11':(0,1),'C5':(0,-1),'C8':(1,0),'C6':(0,1),'C12':(0,1),'C13':(0,-1),'R5':(1,0),'C14':(0,1)}
for r,(x,y) in P.items():
    f=F(r); a0=f.GetOrientationDegrees(); old={p.GetNumber():(p.GetPosition().x-f.GetPosition().x,p.GetPosition().y-f.GetPosition().y) for p in f.Pads()}
    if f.IsFlipped(): f.Flip(f.GetPosition(),pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    best=None
    for a in(0,90,180,270):
        f.SetOrientationDegrees(a); q=f.GetPosition(); s=0
        for p in f.Pads():
            u=(p.GetPosition().x-q.x,p.GetPosition().y-q.y)
            if r in D: s+= -(u[0]*D[r][0]+u[1]*D[r][1]) if p.GetNumber()=='1' else 0
            else: s+=((u[0]-old[p.GetNumber()][0])**2+(u[1]-old[p.GetNumber()][1])**2)**.5
        if best is None or s<best[0]-1: best=(s,a)
    f.SetOrientationDegrees(best[1]); f.SetPosition(V(x,y))
for f in b.GetFootprints():
    if f.GetReference()=='G***' and not f.IsFlipped(): f.Flip(f.GetPosition(),pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
for t in list(b.GetTracks()): b.Delete(t)
L=[]
for f in b.GetFootprints():
    c=f.GetCourtyard(f.GetLayer())
    if c.OutlineCount(): L.append((f,c))
for i,(f,c) in enumerate(L):
    for h,d in L[:i]:
        if f.GetLayer()==h.GetLayer():
            q=pcbnew.SHAPE_POLY_SET(c); q.BooleanIntersection(d)
            if q.Area()/1e12>.001: print('CHEVAUCHE',f.GetReference(),h.GetReference())
for r in P: print(r,F(r).GetOrientationDegrees(),{p.GetNumber():p.GetNetname().split('/')[-1] for p in F(r).Pads()},end=' ; ')
T={'I2C_D':'SDA','SPI_C':'SCK','I2C_C':'SCL','MOSI':'MOSI','Is2_C':'Is2C','Is2_M':'Is2M'}
for d in b.GetDrawings():
    if d.GetClass()=='PCB_TEXT' and d.GetText() in T:
        q=d.GetPosition(); q.y+=250000*(d.GetText()=='MOSI'); g=d.GetText()[:2]=='Is'; d.SetText(T[d.GetText()]); d.SetTextSize(V(.8,.8)); d.SetTextThickness(120000); d.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT if g else pcbnew.GR_TEXT_H_ALIGN_RIGHT); d.SetPosition(pcbnew.VECTOR2I(round((126.2 if g else 148.6)*m),q.y))
for d in b.GetDrawings():
    if d.GetClass()=='PCB_TEXT' and d.GetText()=='RESET': d.SetPosition(V(133.6,44.95))
pcbnew.SaveBoard(sys.argv[2],b,True)
