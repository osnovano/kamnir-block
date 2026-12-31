"""OSNOVANO original geometry. Python 3 + osgeo.ogr / GEOS. y-down design space."""
from osgeo import ogr
from math import hypot, sin, cos, pi
import unicodedata as ud
from prototype_geometry import make_shapes
ogr.UseExceptions()
H=720; X=530; TOP=H-X; DESC=205
P=ogr.wkbPolygon
def polygon(points):
    points=list(dict.fromkeys(points))
    if len(points)<3 or abs(sum(x1*y2-x2*y1 for (x1,y1),(x2,y2) in zip(points,points[1:]+points[:1])))<.00001:return None
    ring=ogr.Geometry(ogr.wkbLinearRing)
    for x,y in points:ring.AddPoint_2D(float(x),float(y))
    ring.CloseRings()
    p=ogr.Geometry(P);p.AddGeometry(ring)
    return p if p.IsValid() else p.MakeValid()
def rect(x,y,w,h):
    if w<=0 or h<=0:return None
    return polygon([(x,y),(x+w,y),(x+w,y+h),(x,y+h)])
def shape(x,y,w,h,c=0):
    if w<=0 or h<=0:return None
    c=min(w/2,h/2,max(c,0))
    if c<1:return rect(x,y,w,h)
    return polygon([(x+c,y),(x+w-c,y),(x+w,y+c),(x+w,y+h-c),(x+w-c,y+h),(x+c,y+h),(x,y+h-c),(x,y+c)])
def polygons(g):
    if g is None or g.IsEmpty():return []
    if g.GetGeometryName()=='POLYGON':return [g]
    if g.GetGeometryName() in ('MULTIPOLYGON','GEOMETRYCOLLECTION'):
        return [s for child in g for s in polygons(child)]
    return []
def U(*gg):
    coll=ogr.Geometry(ogr.wkbGeometryCollection)
    for g in gg:
        if g is not None and not g.IsEmpty():coll.AddGeometry(g)
    if coll.GetGeometryCount()==0:return None
    res=coll.UnaryUnion()
    return res if res.IsValid() else res.MakeValid()
def D(a,*bb):
    b=U(*bb)
    if b is None:return a
    out=a.Difference(b)
    return out if out.IsValid() else out.MakeValid()
def transform(g,fn):
    if g is None:return None
    def apply(poly):
        r=ogr.Geometry(P)
        for ring in poly:
            rr=ogr.Geometry(ogr.wkbLinearRing)
            for x,y,*_ in ring.GetPoints():rr.AddPoint_2D(*fn(x,y))
            rr.CloseRings();r.AddGeometry(rr)
        return r
    return U(*(apply(p) for p in polygons(g)))
def move(g,x,y):return transform(g,lambda a,b:(a+x,b+y))
def scale(g,x=1,y=1,dy=0):return transform(g,lambda a,b:(a*x,b*y+dy))
def mirror(g,w):return transform(g,lambda x,y:(w-x,y))
def bounds(g):return g.GetEnvelope() if g is not None and not g.IsEmpty() else (0,0,0,0)
def flat_band(x0,y0,x1,y1,thickness):
    """Diagonal with horizontal cuts at both ends, preserving normal stroke weight."""
    if abs(y1-y0)<1:return rect(min(x0,x1),y0-thickness/2,abs(x1-x0),thickness)
    half=thickness*hypot(x1-x0,y1-y0)/abs(y1-y0)/2
    return polygon([(x0-half,y0),(x0+half,y0),(x1+half,y1),(x1-half,y1)])

def line(a,b,t):
    x,y=a;xx,yy=b;length=hypot(xx-x,yy-y)
    if length==0:return None
    nx=-(yy-y)*t/(2*length);ny=(xx-x)*t/(2*length)
    return polygon([(x+nx,y+ny),(xx+nx,yy+ny),(xx-nx,yy-ny),(x-nx,y-ny)])
def stroke(points,t):
    seg=[line(p,q,t) for p,q in zip(points,points[1:])]
    for i in range(1,len(points)-1):
        a,b,c=points[i-1:i+2]
        def norm(p,q):
            dx=q[0]-p[0];dy=q[1]-p[1];l=hypot(dx,dy)
            return (-dy*t/(2*l),dx*t/(2*l)) if l else (0,0)
        n1=norm(a,b);n2=norm(b,c)
        seg += [polygon([b,(b[0]+k*n1[0],b[1]+k*n1[1]),(b[0]+k*n2[0],b[1]+k*n2[1])]) for k in (-1,1)]
    return U(*seg)
def ring(x,y,w,h,t,c):
    return D(shape(x,y,w,h,c),shape(x+t,y+t,w-2*t,h-2*t,max(0,c-t*.36)))
def dot(x,y,s,c=0):return shape(x,y,s,s,c)
def ellipse(x,y,w,h,steps=24):
    return polygon([(x+w/2+w/2*cos(i*2*pi/steps),y+h/2+h/2*sin(i*2*pi/steps)) for i in range(steps)])
def contour_shape(raw):
    outer=U(*(polygon(p) for p,h in raw if not h))
    if outer is None:return None
    return D(outer,*(polygon(p) for p,h in raw if h))

def make_design(family,weight):
    sc={'Arc':1.00,'Block':1.09}[family]
    weights={'Arc':{300:76,400:110,500:140,700:174,900:195},'Block':{300:82,400:118,500:150,700:186,900:205}}
    t=weights[family][weight]
    c=110 if family=='Arc' else 17
    lc=round(c*.75);q=round(t*.82);qh=max(49,round(q*.93))
    G={}
    def put(ch,w,g):G[ch]=(w,g)
    def cp(ch,other):G[ch]=G[other]
    raw=make_shapes(dict(t=t,c=c,width=sc,r=0,spacing=43))
    for ch,(w,contours) in raw.items():put(ch,w,contour_shape(contours))
    def trim(g,w,h=H,top=0):return g.Intersection(rect(0,top,w,h-top))
    def A(w=620):
        s=180; left=polygon([(0,H),(s,0),(s+t,0),(t,H)])
        return U(left,mirror(left,w),rect(s,0,w-2*s,t*.74),rect(s*.44,H*.58,w-2*s*.44,t*.77))
    put('A',620,A())
    def dg(ch,w,segs,bar=None):
        g=U(*(stroke(seg,t) for seg in segs),*(bar or []));put(ch,w,trim(g,w))
    # All display diagonals share a horizontal cap/baseline terminal system.
    # The outgoing stroke thickness is optical, not a cropped perpendicular cap.
    def vform(w,h,y,s):
        half=s*.60; top=s*1.05
        apex=h*(w/2-top)/(w/2-half)
        return polygon([(0,y),(top,y),(w/2,y+apex),(w-top,y),(w,y),
                        (w/2+half,y+h),(w/2-half,y+h)])
    def wform(w,h,y,s):
        a=s*.55; b=w*.265; m=w*.5; end=w-a; peak=y+h*.10
        g=U(flat_band(a,y,b,y+h,s),flat_band(b,y+h,m,peak,s),
            flat_band(m,peak,w-b,y+h,s),flat_band(w-b,y+h,end,y,s))
        return trim(g,w,y+h,y)
    def xform(w,h,y,s):
        a=s*.66
        return trim(U(flat_band(a,y,w-a,y+h,s),flat_band(w-a,y,a,y+h,s)),w,y+h,y)
    def yform(w,h,y,s,desc=0,asymm=False):
        a=s*.60; mid=w*.5
        if not asymm:
            join=y+h*.53
            return trim(U(flat_band(a,y,mid,join+s*.34,s),
                          flat_band(w-a,y,mid,join+s*.34,s),
                          rect(mid-s/2,join,s,y+h-join)),w,y+h,y)
        # Descending y / у and uppercase У have a sloping leg, no Y-shaped stem.
        end=y+h+desc; bx=w*.25 if not desc else w*.28
        join=y+h*.51 if not desc else y+h*.79
        jy=join+s*.20
        xr=w-a+(bx-(w-a))*(jy-y)/(end-y)
        # Taper the joining cap wholly into the descending diagonal so that
        # there is no small projecting corner on its right edge.
        lh=s*hypot(xr-a,jy-y)/(jy-y)/2
        rh=s*hypot(bx-(w-a),end-y)/(end-y)/2
        branch=polygon([(a-lh,y),(a+lh,y),(xr+rh*.80,jy),(xr-rh*.80,jy)])
        return trim(U(branch,flat_band(w-a,y,bx,end,s)),w,end,y)
    def kform(w,h,y,s,stemy):
        # two actual diagonals meet the vertical stem. Flat ends on top/baseline.
        cy=y+h*.51
        return trim(U(rect(0,stemy,s,y+h-stemy),
                      flat_band(w-s*.70,y,s*.79,cy+s*.23,s*.94),
                      flat_band(s*.80,cy-s*.23,w-s*.70,y+h,s*.94)),w,y+h,stemy)
    def zform(w,h,y,s):
        return U(rect(0,y,w,s*.93),rect(0,y+h-s*.93,w,s*.93),
                 trim(flat_band(w-s*.66,y+s*.42,s*.66,y+h-s*.42,s),w,y+h,y))
    put('V',620,vform(620,H,0,t))
    put('W',890,wform(890,H,0,t*.93))
    put('X',640,xform(640,H,0,t*.96))
    put('Y',620,yform(620,H,0,t))
    dg('N',650,[[(t/2,H),(t/2,0),(650-t/2,H),(650-t/2,0)]])
    dg('M',760,[[(t/2,H),(t/2,0),(380,430),(760-t/2,0),(760-t/2,H)]])
    put('K',625,kform(625,H,0,t,0))
    put('Z',600,zform(600,H,0,t))
    # S open terminals remain separated in Black at display sizes.
    def serpentine(w,h,y,v,horiz,cut):
        cut=min(cut,horiz*.78,v*.80)
        a=h/2-horiz/2;b=h/2+horiz/2
        ext=max(0,min(27,a-horiz-55))
        return polygon([(cut,y),(w-cut,y),(w,y+cut),(w,y+horiz+ext),(w-v,y+horiz+ext),(w-v,y+horiz),(v,y+horiz),(v,y+a),(w-cut,y+a),(w,y+a+cut),(w,y+h-cut),(w-cut,y+h),(cut,y+h),(0,y+h-cut),(0,y+h-horiz-ext),(v,y+h-horiz-ext),(v,y+h-horiz),(w-v,y+h-horiz),(w-v,y+b),(cut,y+b),(0,y+b-cut),(0,y+cut)])
    put('S',600,serpentine(600,H,0,t,t*.90,c))
    put('7',600,trim(U(rect(0,0,600,t*.93),flat_band(600-t*.62,t*.45,210,H,t)),600))
    z=550;put('0',z,U(ring(0,0,z,H,t,c),stroke([(t-10,H-t-25),(z-t+10,t+25)],max(36,t*.43))))
    put('1',485,U(rect(190,0,t,H),stroke([(32,165),(190+t/2,t/2)],t*.83),rect(35,H-t,425,t)))
    for a,b in [('А','A'),('В','B'),('Е','E'),('К','K'),('М','M'),('Н','H'),('О','O'),('Р','P'),('С','C'),('Т','T'),('Х','X')]:cp(a,b)
    # Cyrillic U is not Latin Y: asymmetric joined diagonals, flat terminals.
    put('У',620,yform(620,H,0,t,asymm=True))
    put('И',650,mirror(G['N'][1],650))
    G.pop('Й',None); G.pop('Ё',None)
    def lr(w=490,x=0,y=TOP,h=X):return ring(x,y,w,h,q,lc)
    def openring(w=490,cutstart=.28,cutend=.72):
        return D(lr(w),rect(w-q-4,TOP+X*cutstart,q+20,X*(cutend-cutstart)))
    def shoulder(w=500):
        outer=shape(0,TOP,w,X+lc,lc)
        inside=shape(q,TOP+q,w-2*q,X-q+lc+20,max(0,lc-q*.4))
        return trim(U(D(outer,inside),rect(0,TOP,q,X),rect(w-q,TOP+q,q,X-q)),w)
    # Two-storey a: unmistakably different from o even in square Black.
    aw=505; ay=TOP+X*.42; ath=q*.72
    aa=U(shape(0,ay,aw,H-ay,lc),rect(aw-q,TOP,q,X),shape(0,TOP,aw,ath,lc))
    put('a',aw,D(aa,shape(q,ay+ath,aw-2*q,H-ay-2*ath,lc*.28)))
    put('b',510,U(lr(510),rect(0,0,q,H)))
    put('c',480,openring(480,.30,.70))
    put('d',510,U(lr(510),rect(510-q,0,q,H)))
    e=U(lr(510),rect(q,TOP+X*.45,510-2*q,qh*.80))
    e=D(e,rect(510-q-3,TOP+X*.45+qh*.80,q+15,max(58,X*.55-qh*.80-q)))
    put('e',510,e)
    # f: clean cap-height hook and a full horizontal crossbar; no thin trapped notch.
    fw=445; fx=round(fw*.30); hookheight=max(qh,95)
    hook=U(rect(fx,0,q,H),rect(fx,0,fw-fx,hookheight),
           rect(0,TOP+35,fw-q*.15,qh))
    put('f',fw,hook)
    put('g',510,U(lr(510),rect(510-q,TOP,q,X+DESC),rect(0,H+DESC-q,510,q),rect(0,H+DESC-q-45,q,q+45)))
    put('h',500,U(shoulder(500),rect(0,0,q,H)))
    ds=max(82,q*.86)
    put('ı',q,rect(0,TOP,q,X))
    put('i',q,U(rect(0,TOP,q,X),dot((q-ds)/2,TOP-ds-50,ds,lc*.2)))
    put('j',280,U(rect(280-q,TOP,q,X+DESC),rect(0,H+DESC-q,280,q),dot(280-q+(q-ds)/2,TOP-ds-50,ds,lc*.2)))
    put('k',505,kform(505,X,TOP,q,0))
    put('l',230,U(rect(0,0,q,H),rect(0,H-q,230,q)))
    put('m',750,U(shoulder(400),move(shoulder(400),350,0)))
    put('n',500,shoulder(500))
    put('o',510,lr(510))
    put('p',510,U(lr(510),rect(0,TOP,q,X+DESC)))
    put('q',510,U(lr(510),rect(510-q,TOP,q,X+DESC)))
    put('r',395,U(rect(0,TOP,q,X),rect(0,TOP,395,qh),rect(395-q*.72,TOP+qh*.72,q*.72,max(36,qh*.39))))
    sy=TOP+X*.5;w=480
    sw=480; ss=q*.92; sh=q*.80; cc=min(lc*.55,sh*.22); aa=TOP+X*.5-sh/2; bb=aa+sh
    put('s',sw,polygon([(cc,TOP),(sw,TOP),(sw,TOP+sh),(ss,TOP+sh),(ss,aa),
                         (sw-cc,aa),(sw,aa+cc),(sw,H-cc),(sw-cc,H),
                         (0,H),(0,H-sh),(sw-ss,H-sh),(sw-ss,bb),
                         (cc,bb),(0,bb-cc),(0,TOP+cc)]))
    # Previous s contour retired.
    put('t',400,U(rect(115,78,q,H-78),rect(0,TOP+42,400,qh),rect(115,H-qh,285,qh)))
    put('u',500,transform(shoulder(500),lambda x,y:(x,H+TOP-y)))
    put('v',505,vform(505,X,TOP,q))
    put('w',750,wform(750,X,TOP,q*.93))
    put('x',505,xform(505,X,TOP,q*.96))
    put('y',505,yform(505,X,TOP,q,desc=DESC,asymm=True))
    put('z',490,zform(490,X,TOP,q))
    for a,b in [('а','a'),('е','e'),('о','o'),('р','p'),('с','c'),('у','y'),('х','x')]:cp(a,b)
    put('б',515,U(lr(515),rect(0,95,q,H-95),stroke([(q/2,130),(515-q/2,25)],qh)))
    bshape=U(rect(0,TOP,q,X),shape(0,TOP,505,X*.51,lc),shape(0,TOP+X*.46,505,X*.54,lc))
    put('в',505,D(bshape,shape(q,TOP+q*.72,505-2*q,X*.5-q*.72-qh*.4,max(0,lc/3)),shape(q,TOP+X*.5+qh*.4,505-2*q,X*.5-q*.72-qh*.4,max(0,lc/3))))
    put('г',430,U(rect(0,TOP,q,X),rect(0,TOP,430,qh)))
    put('д',570,U(lr(500,35),rect(35,TOP,q,X),rect(535-q,TOP,q,X),rect(0,H-q,570,q),rect(0,H,q,118),rect(570-q,H,q,118)))
    vscale=X/H; simulated=min(205,round(q/vscale))
    ls=make_shapes(dict(t=simulated,c=lc,width=sc,r=0,spacing=43))
    for lower,upper in [('ж','Ж'),('з','З'),('и','И'),('л','Л'),('м','М'),('н','Н'),('п','П'),('т','Т'),('ц','Ц'),('ч','Ч'),('ш','Ш'),('щ','Щ'),('ъ','Ъ'),('ы','Ы'),('ь','Ь'),('э','Э'),('ю','Ю'),('я','Я')]:
        if upper=='И': w=510;g=mirror(stroke([(q/2,H),(q/2,TOP),(510-q/2,H),(510-q/2,TOP)],q),510);g=trim(g,w,H,TOP)
        elif upper=='М':w=665;g=trim(stroke([(q/2,H),(q/2,TOP),(332,TOP+330),(665-q/2,TOP),(665-q/2,H)],q),w,H,TOP)
        elif upper=='Т':w=510;g=U(rect(0,TOP,w,qh),rect((w-q)/2,TOP,q,X))
        elif upper=='Н':w=510;g=U(rect(0,TOP,q,X),rect(w-q,TOP,q,X),rect(0,TOP+X*.45,w,qh))
        else:
            wo,r=ls[upper];w=round(wo*.84);g=scale(contour_shape(r),.84,vscale,TOP)
        put(lower,w,g)
    put('к',510,kform(510,X,TOP,q,TOP))
    put('ф',675,U(lr(675),rect((675-q)/2,0,q,H+DESC)))
    # Regional Cyrillic
    for a,b in [('І','I'),('і','i'),('Ј','J'),('ј','j'),('Ѕ','S'),('ѕ','s')]:cp(a,b)
    put('Є',600,U(G['C'][1],rect(t,H*.45,365,t*.88)))
    put('є',480,U(G['c'][1],rect(q,TOP+X*.44,300,qh)))
    put('Ґ',535,U(G['Г'][1],rect(535-t,-105,t,105)))
    put('ґ',430,U(G['г'][1],rect(430-q,TOP-95,q,95)))
    # Serbian / Macedonian and modern Central Asian Cyrillic.
    def lig(ch,left,right,overlap):
        wl,gl=G[left];wr,gr=G[right];put(ch,wl+wr-overlap,U(gl,move(gr,wl-overlap,0)))
    lig('Љ','Л','Ь',t);lig('љ','л','ь',q);lig('Њ','Н','Ь',t);lig('њ','н','ь',q)
    put('Џ',600,U(G['U'][1],rect((600-t)/2,H-t,t,220)))
    put('џ',500,U(G['u'][1],rect((500-q)/2,H-q,q,175)))
    # T-like crossbar with h-shaped right shoulder.
    topbar=rect(0,0,620,t)
    right=move(scale(shoulder(500),.83,1),205,0)
    put('Ћ',620,U(topbar,rect(205,0,t,H),right))
    put('Ђ',620,U(G['Ћ'][1],rect(620-t,H-t,t,205)))
    put('ћ',500,U(G['h'][1],rect(-55,110,320,qh)))
    put('ђ',500,U(G['ћ'][1],rect(500-q,H-q,q,190)))
    put('Ә',600,transform(G['Э'][1],lambda x,y:(600-x,H-y)))
    put('ә',510,transform(G['e'][1],lambda x,y:(510-x,H+TOP-y)))
    put('Ғ',535,U(G['Г'][1],rect(-50,310,340,t*.70)))
    put('ғ',430,U(G['г'][1],rect(-45,TOP+X*.43,280,qh*.70)))
    put('Қ',625,U(G['K'][1],rect(625-t,H-t,t,230)))
    put('қ',510,U(G['к'][1],rect(510-q,H-q,q,178)))
    put('Ң',600,U(G['H'][1],rect(600-t,H-t,t,230)))
    put('ң',510,U(G['н'][1],rect(510-q,H-q,q,178)))
    put('Ө',600,U(G['O'][1],rect(t,H*.45,600-2*t,t*.85)))
    put('ө',510,U(G['o'][1],rect(q,TOP+X*.43,510-2*q,qh)))
    cp('Ү','Y');cp('ү','y')
    put('Ұ',620,U(G['Y'][1],rect(120,500,380,t*.72)))
    put('ұ',505,U(G['y'][1],rect(95,TOP+X*.67,315,qh*.75)))
    cp('Һ','H');cp('һ','h')
    put('Җ',870,U(G['Ж'][1],rect(870-t,H-t,t,230)))
    put('җ',G['ж'][0],U(G['ж'][1],rect(G['ж'][0]-q,H-q,q,180)))
    put('Ҷ',600,U(G['Ч'][1],rect(600-t,H-t,t,230)))
    put('ҷ',G['ч'][0],U(G['ч'][1],rect(G['ч'][0]-q,H-q,q,180)))
        # Non-decomposable Latin letters.
    put('Æ',590-t+565,U(A(590),move(G['E'][1],590-t,0)))
    put('æ',505-q+510,U(G['a'][1],move(G['e'][1],505-q,0)))
    put('Œ',600-t+565,U(G['O'][1],move(G['E'][1],600-t,0)))
    put('œ',510-q+510,U(G['o'][1],move(G['e'][1],510-q,0)))
    put('Ø',600,U(G['O'][1],stroke([(t/2,H-50),(600-t/2,50)],max(38,t*.48))))
    put('ø',510,U(G['o'][1],stroke([(q/2,H-45),(510-q/2,TOP+45)],max(34,q*.50))))
    put('Ð',630,U(G['D'][1],rect(-44,H*.42,290,t*.72)))
    put('ð',510,U(G['d'][1],stroke([(220,95),(510,-30)],max(35,q*.58))))
    put('Þ',590,U(move(G['P'][1].Intersection(rect(0,0,590,H*.55)),0,145),rect(0,0,t,H)))
    put('þ',510,U(G['p'][1],rect(0,0,q,H+DESC)))
    put('Ł',535,U(G['L'][1],stroke([(-30,H*.60),(t+100,H*.37)],max(38,t*.55))))
    put('ł',230,U(G['l'][1],stroke([(-60,H*.60),(q+55,H*.34)],max(34,q*.52))))
    put('Đ',630,U(G['D'][1],rect(-44,H*.42,285,t*.72)))
    put('đ',510,U(G['d'][1],rect(245,80,330,qh*.72)))
    put('Ħ',600,U(G['H'][1],rect(0,150,600,t*.56)))
    put('ħ',500,U(G['h'][1],rect(-35,120,330,qh*.70)))
    put('Ŋ',650,U(G['N'][1],rect(650-t,H-t,t,200)))
    put('ŋ',500,U(G['n'][1],rect(500-q,H-q,q,190),rect(300,H+190-q,200,q)))
    put('Ŧ',600,U(G['T'][1],rect(105,300,390,t*.60)))
    put('ŧ',400,U(G['t'][1],rect(0,TOP+235,350,qh*.68)))
    sz=U(rect(0,0,q,H),shape(0,0,510,330,lc),shape(0,TOP+50,565,H-TOP-50,lc))
    put('ß',565,D(sz,shape(q,q,510-2*q,330-2*q,max(0,lc/3)),shape(q,TOP+50+qh,565-2*q,H-TOP-50-q-qh,max(0,lc/3))))
    put('ẞ',600,scale(G['ß'][1],600/565,1));cp('ĸ','k');cp('ſ','f')
    lig('Ĳ','I','J',0);lig('ĳ','i','j',0)
    put('Ŀ',535,U(G['L'][1],dot(300,300,max(70,t*.60),lc*.2)))
    put('ŀ',350,U(G['l'][1],dot(265,TOP+120,max(70,q*.70),lc*.2)))
    put('ŉ',500,U(G['n'][1],rect(-100,0,65,125)))
    # Signs and accents implemented in separate source module.
    from signs import add_signs, add_diacritics
    add_signs(G,t,c,q,lc,qh)
    add_diacritics(G,t,c,q,lc,qh)
    return G,sc,t
