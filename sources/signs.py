"""Spacing symbols, accents, extended Latin and Cyrillic design coverage."""
import unicodedata as ud
from design import *
def add_signs(G,t,c,q,lc,qh):
    z=max(48,round(t*.70));p=max(85,round(t*.69)); mid=H*.50
    def put(ch,w,g):G[ch]=(w,g)
    def dotg(x,y,size=p):return dot(x,y,size,c*.28)
    def s(ch,w,*parts):put(ch,w,U(*parts))
    s('.',p,dotg(0,H-p));s(',',p,dotg(0,H-p),polygon([(0,H),(p,H),(p*.45,H+90),(0,H+90)]))
    colon=U(dotg(0,235),dotg(0,H-p));put(':',p,colon)
    s(';',p,colon,polygon([(0,H),(p,H),(p*.45,H+90),(0,H+90)]))
    s('!',p,rect(0,0,p,H-205),dotg(0,H-p))
    for ch,w in [('-',320),('–',520),('—',760),('−',500)]: s(ch,w,rect(0,mid-z/2,w,z))
    s('_',520,rect(0,H+50,520,z))
    s('+',520,rect(0,mid-z/2,520,z),rect((520-z)/2,100,z,520))
    s('=',520,rect(0,mid-115-z/2,520,z),rect(0,mid+115-z/2,520,z))
    s('×',520,flat_band(90,160,430,560,z*.90),flat_band(430,160,90,560,z*.90))
    s('÷',520,rect(0,mid-z/2,520,z),dotg((520-p)/2,110),dotg((520-p)/2,520))
    s('±',520,rect(0,300-z/2,520,z),rect((520-z)/2,68,z,460),rect(0,625,520,z))
    s('≠',520,G['='][1],stroke([(110,630),(410,90)],z*.75))
    s('<',500,stroke([(470,115),(65,360),(470,605)],z));put('>',500,mirror(G['<'][1],500))
    s('≤',500,scale(G['<'][1],1,.80,0),rect(50,650,450,z));put('≥',500,mirror(G['≤'][1],500))
    wave=stroke([(0,385),(95,300),(200,300),(320,385),(430,385),(520,300)],z)
    put('~',520,wave);s('≈',520,move(wave,0,-115),move(wave,0,115))
    s('/',430,flat_band(z*.62,H,430-z*.62,0,z));put(chr(92),430,mirror(G['/'][1],430))
    s('|',z,rect(0,-75,z,H+150))
    s('[',290,rect(0,-35,z,H+70),rect(0,-35,290,z),rect(0,H+35-z,290,z));put(']',290,mirror(G['['][1],290))
    par=stroke([(235,-30),(z/2,110),(z/2,610),(235,H+30)],z);put('(',270,par);put(')',270,mirror(par,270))
    brace=stroke([(290,-35),(125,-35),(125,300),(50,360),(125,420),(125,H+35),(290,H+35)],z);put('{',310,brace);put('}',310,mirror(brace,310))
    s('"',2*p+70,rect(0,0,p,185),rect(p+70,0,p,185))
    s("'",p,rect(0,0,p,185))
    quote=U(rect(0,0,p,130),polygon([(0,125),(p,125),(p*.4,215),(0,215)]))
    put('’',p,quote);put('‘',p,transform(quote,lambda x,y:(p-x,215-y)))
    s('”',2*p+65,quote,move(quote,p+65,0));put('“',2*p+65,transform(G['”'][1],lambda x,y:(2*p+65-x,215-y)))
    put('„',2*p+65,move(G['”'][1],0,H-215));put('‚',p,move(quote,0,H-215))
    chevron=stroke([(250,205),(65,360),(250,515)],z)
    put('‹',285,chevron);put('›',285,mirror(chevron,285));s('«',550,chevron,move(chevron,240,0));put('»',550,mirror(G['«'][1],550))
    s(chr(96),220,stroke([(30,0),(185,145)],z*.63));s('´',220,stroke([(30,145),(185,0)],z*.63))
    s('^',420,stroke([(35,225),(210,40),(385,225)],z))
    s('*',420,stroke([(210,30),(210,400)],z*.72),stroke([(40,115),(380,315)],z*.72),stroke([(380,115),(40,315)],z*.72))
    # Custom typographic punctuation and currency system. Work from the
    # conventional symbol skeleton, not a mechanically recycled letter.
    sym=max(48,t*.76)
    cash=max(67,t*.86)
    thin=max(37,t*.49)
    def circle_ring(x,y,w,h,th):
        return D(ellipse(x,y,w,h,40),ellipse(x+th,y+th,w-2*th,h-2*th,40))
    def chamring(x,y,w,h,th,corner):
        return ring(x,y,w,h,th,corner)
    def hbar(x,y,w,th):return rect(x,y-th/2,w,th)
    def cashS(w=620,th=cash):
        # Open angular S with unobstructed bowls and true vertical-cut terminals.
        a=th/2
        return stroke([(w-25,a),(160,a),(a,160),(a,250),(160,360),
                       (w-160,360),(w-a,470),(w-a,H-160),
                       (w-160,H-a),(25,H-a)],th)
    # # is balanced and distinct from a grid/number sign. Slanted stems use
    # horizontal ends; horizontal bars use the same visual weight.
    hw=640
    s('#',hw,flat_band(250,35,135,H-35,sym),flat_band(490,35,375,H-35,sym),
      hbar(10,250,620,sym*.88),hbar(10,478,620,sym*.88))
    sw=max(52,t*.70)
    amp=U(stroke([(340,355),(185,220),(185,130),(255,55),(375,55),(445,130),
                  (445,210),(335,300),(170,408),(85,500),(85,587),
                  (163,665),(340,665),(476,547),(587,415)],sw),
           flat_band(215,232,622,H,sw))
    put('&',690,amp)
    # @: actual open round outer loop, distinguishable single-storey a, attached tail.
    arw=870; arh=760; at=max(42,t*.59)
    ar=D(circle_ring(0,-20,arw,arh,at),rect(arw*.63,465+at,arw*.50,300))
    inner=circle_ring(207,185,350,350,at)
    put('@',arw,U(ar,inner,rect(557-at,182,at,337),
                  shape(557-at,465,arw-557+at-15,at,max(10,c*.4))))
    # Dollar: independent geometric S, restrained central protrusions.
    ds=cashS(620)
    s('$',620,ds,rect((620-thin)/2,-90,thin,90+cash*.60),
      rect((620-thin)/2,H-cash*.60,thin,90+cash*.60))
    # Euro, two separate bars and a recognizable open C, not a block E.
    ew=670;ect=min(cash,t*.78);ec=chamring(65,0,605,H,ect,155)
    ec=D(ec,rect(65+605-ect-5,204,ect+35,312))
    s('€',ew,ec,hbar(0,280,490,thin),hbar(0,443,465,thin))
    # Sterling: upright stem with a hooked head, broad foot and middle bar.
    lw=620
    pound=stroke([(180,H-cash/2),(180,170),(260,cash/2),
                  (450,cash/2),(535,180)],cash)
    s('£',lw,pound,rect(25,H-cash*.91,570,cash*.91),hbar(40,365,415,sym*.86))
    # Ruble: exactly the P bowl and one lower crossbar; the P itself supplies
    # the upper bar. Ensure the two bars never merge in heavy grades.
    rw=640;rx=80;bh=416;rt=min(cash,144)
    rb=chamring(rx,0,rw-rx,bh,rt,85)
    s('₽',rw,rb,rect(rx,0,rt,H),hbar(0,535,550,sym*.82))
    # Yen/yuan: two equal, horizontal bars with open space at Black.
    yw=680;yt=max(63,t*.89)
    yy=U(flat_band(yt*.58,0,yw/2,327,yt),flat_band(yw-yt*.58,0,yw/2,327,yt),
         rect(yw/2-yt/2,290,yt,H-290))
    s('¥',yw,yy,hbar(108,410,yw-216,thin),hbar(108,570,yw-216,thin))
    # Hryvnia: open S skeleton with two crossbars, thinner than the body.
    hrv=cashS(660,cash*.83)
    s('₴',680,hrv,hbar(0,256,680,thin*.76),hbar(0,464,680,thin*.76))
    # Tenge: isolated top bar above the crossbar of a true T.
    tw=650;tt=max(53,t*.74)
    s('₸',tw,rect(0,0,tw,tt*.70),rect(0,tt*.70+max(58,t*.35),tw,tt),
      rect((tw-cash)/2,tt*.70+max(58,t*.35),cash,H-(tt*.70+max(58,t*.35))))
    # Lira: upright curved L with two ascending bars; matched slopes, no spur.
    lir=stroke([(185,0),(185,520),(285,650),(430,650),(555,525),(555,470)],cash*.92)
    def lirbar(y):return polygon([(0,y+130),(520,y-55),(520,y-55+thin),(0,y+130+thin)])
    s('₺',650,lir,lirbar(150),lirbar(310))
    # Bitcoin: B silhouette, two protruding stem ends, with clean counters.
    bw=660;bt=min(cash,140); bx=55; bb=540; bmid=H*.49; btop=bmid+bt*.37
    # Two distinct open counters retained at every weight.
    upper=chamring(bx,0,bb,btop,bt,60)
    lower=chamring(bx,bmid-bt*.30,bb+25,H-bmid+bt*.30,bt,63)
    s('₿',bw,upper,lower,rect(bx,0,bt,H),
      rect(203,-88,thin*.65,150),rect(385,-88,thin*.65,150),
      rect(203,H-62,thin*.65,150),rect(385,H-62,thin*.65,150))
    # Cent: small open rounded C crossed by a stem with visible ends.
    cent=D(circle_ring(45,TOP,490,X,max(43,q*.73)),rect(355,TOP+X*.31,200,X*.38))
    s('¢',565,cent,rect(268,TOP-65,thin*.78,X+130))
    # Real circular percent counters at equal size; preserve the diagonal caps.
    pw=740;ps=246;pt=max(35,t*.44)
    s('%',pw,circle_ring(0,0,ps,ps,pt),circle_ring(pw-ps,H-ps,ps,ps,pt),
      flat_band(pw-160,0,160,H,sym*.80))
    s('‰',1040,G['%'][1],circle_ring(790,H-ps,ps,ps,pt))
    put('°',275,circle_ring(0,0,275,275,pt))
    s('•',230,ellipse(0,mid-115,230,230,16));s('·',p,dotg(0,mid-p/2))
    s('…',p*3+100,dotg(0,H-p),dotg(p+50,H-p),dotg(p*2+100,H-p))
    # Section sign: hooked ends and an actual oblique central counter.
    # A geometric closed loop rather than two stacked copies of S.
    secw=570; st=max(44,t*.64)
    loop=stroke([(135,242),(260,204),(465,326),(495,424),(410,482),
                 (175,382),(95,320),(135,242)],st)
    upper=stroke([(465,90),(390,st/2),(170,st/2),(85,112),(85,190),(165,245)],st)
    lower=stroke([(405,480),(485,535),(485,605),(400,H-st/2),
                  (180,H-st/2),(90,H-90)],st)
    s('§',secw,loop,upper,lower)
    # Pilcrow: filled left bowl joined to the first of two separated stems.
    pilw=555;pt=max(49,t*.65)
    bowl=shape(0,0,340,380,min(138,100+c*.40))
    s('¶',pilw,bowl,rect(315-pt/2,0,pt,H),rect(490-pt/2,0,pt,H),
      rect(290,0,225,pt))
    # Copyright and registered marks are rings, not boxes.
    # Size and enclosed letter stroke are independently balanced.
    def enclosed(ch,out):
        cw=680; cy=35; ot=max(39,t*.43)
        outer=circle_ring(0,cy,cw,cw,ot)
        small=max(35,min(65,t*.41)); gx=205; gy=209; gw=270; gh=335
        if ch=='C':
            inner=D(circle_ring(gx,gy,gw,gh,small),rect(gx+gw-small-10,gy+gh*.30,small+30,gh*.4))
        else:
            topb=chamring(gx,gy,gw,gh*.54,small,32)
            inner=U(topb,rect(gx,gy,small,gh),
                    flat_band(gx+gw*.50,gy+gh*.48,gx+gw-small*.45,gy+gh,small))
        put(out,cw,U(outer,inner))
    enclosed('C','©');enclosed('R','®')
    s('™',695,scale(G['T'][1],.48,.48),move(scale(G['M'][1],.48,.48),330,0))
    nwidth=G['N'][0]; ox=nwidth+65; ow=280; mouth=max(40,t*.46)
    no=circle_ring(ox,30,ow,280,mouth)
    s('№',nwidth+65+ow,G['N'][1],no,rect(ox,365,ow,mouth))
    for ch,base in [('¹','1'),('²','2'),('³','3')]:put(ch,round(G[base][0]*.55),scale(G[base][1],.55,.55))
    for ch,a,b in [('¼','1','4'),('½','1','2'),('¾','3','4')]:
        s(ch,830,scale(G[a][1],.52,.52),move(scale(G[b][1],.52,.52,346),520,0),stroke([(190,H),(640,0)],z*.66))
    put('ª',300,scale(G['a'][1],.56,.56,-106));put('º',300,scale(G['o'][1],.56,.56,-106))
    s('∞',760,stroke([(380,360),(255,215),(155,215),(65,300),(65,420),
                         (155,505),(255,505),(380,360),(505,215),
                         (605,215),(695,300),(695,420),(605,505),(505,505),(380,360)],z*.84))
    s('¬',500,rect(0,mid-z/2,500,z),rect(500-z,mid,z,200))
    arrow=U(rect(0,mid-z/2,590,z),stroke([(385,150),(590,mid),(385,570)],z))
    put('→',625,arrow);put('←',625,mirror(arrow,625))
    put('↑',625,transform(arrow,lambda x,y:(y-50,625-x+45)));put('↓',625,transform(arrow,lambda x,y:(670-y,x+45)))
    s('↔',780,rect(65,mid-z/2,650,z),stroke([(225,150),(25,mid),(225,570)],z),stroke([(555,150),(755,mid),(555,570)],z))
    put('✓',600,stroke([(45,375),(240,575),(555,90)],z))
    s('†',500,rect((500-z)/2,0,z,H),rect(0,180,500,z));s('‡',500,G['†'][1],rect(0,425,500,z))
    put('′',p,stroke([(p*.72,0),(p*.35,215)],z*.7));s('″',p*2+50,G['′'][1],move(G['′'][1],p+50,0))
    put('¡',p,transform(G['!'][1],lambda x,y:(x,H-y)));put('¿',530,transform(G['?'][1],lambda x,y:(530-x,H-y)))
    # Latin-1 remaining standard glyphs.
    s('¤',520,circle_ring(100,190,320,320,z*.67),stroke([(40,130),(145,235)],z*.67),stroke([(480,130),(375,235)],z*.67),stroke([(40,570),(145,465)],z*.67),stroke([(480,570),(375,465)],z*.67))
    s('¦',z,rect(0,-75,z,355),rect(0,440,z,355))
    s('µ',500,G['u'][1],rect(0,TOP,q,X+DESC))
    for ch,w in [(' ',275),(' ',150),(' ',150),(' ',550)]:put(ch,w,None)
    for ch in ['‐','‑','­']:G[ch]=G['-']

def add_diacritics(G,t,c,q,lc,qh):
    z=max(44,round(t*.63));p=max(85,round(t*.69));am=max(42,z*.62);mk=max(86,p*.9)
    def mark(code):
        if code==0x300:g=stroke([(50,12),(222,120)],am)
        elif code==0x301:g=stroke([(58,120),(230,12)],am)
        elif code==0x302:g=stroke([(35,125),(140,25),(245,125)],am)
        elif code==0x303:g=stroke([(10,105),(85,45),(160,105),(255,45)],am*.88)
        elif code==0x304:g=rect(10,48,260,am)
        elif code==0x306:g=stroke([(25,20),(25,70),(90,125),(190,125),(255,70),(255,20)],am*.75)
        elif code==0x307:g=dot((280-mk)/2,25,mk,lc*.18)
        elif code==0x308:g=U(dot(23,25,mk,lc*.15),dot(257-mk,25,mk,lc*.15))
        elif code==0x30A:g=ring(65,0,150,150,am*.65,c*.35)
        elif code==0x30B:g=U(stroke([(20,120),(115,12)],am*.8),stroke([(157,120),(252,12)],am*.8))
        elif code==0x30C:g=stroke([(35,25),(140,125),(245,25)],am)
        elif code==0x326:g=U(dot(104,0,max(56,am),0),polygon([(104,am*.65),(104+max(56,am),am*.65),(90,am*1.65),(72,am*1.65)]))
        elif code==0x327:g=stroke([(148,0),(95,75),(175,115),(112,165)],am*.75)
        elif code==0x328:g=stroke([(160,0),(95,85),(160,145),(240,145)],am*.70)
        elif code==0x323:g=dot((280-mk)/2,0,mk,lc*.18)
        else:return None
        return g
    for ch,cd in [('¨',0x308),('¯',0x304),('¸',0x327),('˘',0x306),('˙',0x307),('˚',0x30A),('˛',0x328),('˝',0x30B),('ˇ',0x30C),('ˆ',0x302),('˜',0x303)]:G[ch]=(280,mark(cd))
    for cd in (0x300,0x301,0x302,0x303,0x304,0x306,0x307,0x308,0x30A,0x30B,0x30C,0x326,0x327,0x328,0x323):
        m=mark(cd);l,r,top,bot=bounds(m)
        below=cd in (0x326,0x327,0x328,0x323)
        G[chr(cd)]=(0,move(m,-(l+r)/2,H-(top if below else bot)))
    w,g=G['j'];G['ȷ']=(w,D(g,rect(-15,TOP-250,w+30,TOP+250)))
    def decomposed(ch):
        ds=ud.normalize('NFD',ch)
        if len(ds)<2 or ds[0] not in G:return False
        base=ds[0];w,g=G[base]
        if g is None:return False
        if base=='i' and any(ord(c) in (0x300,0x301,0x302,0x303,0x304,0x306,0x308,0x30A,0x30B,0x30C) for c in ds[1:]):w,g=G['ı']
        if base=='j':w,g=G['ȷ']
        # Limit the initial release to a single accent, keeping metrics predictable.
        if len(ds)!=2:return False
        for di in ds[1:]:
            m=mark(ord(di))
            if m is None:return False
            l,r,top,bot=bounds(g);ml,mr,mt,mb=bounds(m)
            dx=(l+r-ml-mr)/2
            dy=(bot+30-mt) if ud.combining(di)==202 or ord(di) in (0x323,0x326) else top-48-mb
            g=U(g,move(m,dx,dy))
        G[ch]=(w,g);return True
    targets=list(range(0x00C0,0x0180))+list(range(0x0218,0x021C))+list(range(0x0400,0x0460))+list(range(0x1E00,0x1F00))
    for code in targets:
        ch=chr(code)
        if ch not in G and ud.category(ch).startswith('L'):decomposed(ch)
