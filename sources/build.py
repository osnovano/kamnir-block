"""Build the 10 Osnovano Kamnir development fonts, TTF + WOFF2.
Use system Python 3 (fontTools, brotli, GDAL/OGR/GEOS). No external outline source."""
from pathlib import Path
import json,unicodedata as ud,os,re
from ufoLib2 import Font as UFO
from fontTools.misc.timeTools import timestampSinceEpoch
from datetime import datetime,timezone
from fontTools.otlLib.builder import buildStatTable
from math import hypot
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont
from design import *
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'fonts'; (OUT/'ttf').mkdir(parents=True,exist_ok=True);(OUT/'webfonts').mkdir(exist_ok=True)
FAMILY='Block'
OWNER=os.environ.get('GITHUB_OWNER','osnovano')
if not re.fullmatch(r'[A-Za-z0-9-]+',OWNER):raise ValueError('Invalid GitHub owner')
URL=f'https://github.com/{OWNER}/kamnir-{FAMILY.lower()}'
COPYRIGHT=f'Copyright 2026 The Kamnir {FAMILY} Project Authors ({URL})'
LICENSE='This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org'
OFL_TEMPLATE=(ROOT/'sources'/'ofl-body.txt').read_text()
(ROOT/'OFL.txt').write_text(COPYRIGHT+'\n\n'+OFL_TEMPLATE)
WEIGHTS={300:'Light',400:'Regular',500:'Medium',700:'Bold',900:'Black'}
def name(ch):return 'space' if ch==' ' else f'uni{ord(ch):04X}'
def emit_ring(pen,rr,hole=False,radius=0):
    pts=[(round(x),round(y)) for x,y,*_ in rr.GetPoints()]
    if pts and pts[0]==pts[-1]:pts.pop()
    clean=[]
    for p in pts:
        if not clean or p!=clean[-1]:clean.append(p)
    if len(clean)>2 and clean[-1]==clean[0]:clean.pop()
    # Remove mathematically collinear points (including closing join).
    changed=True
    while changed and len(clean)>3:
        changed=False
        for i,b in enumerate(clean):
            a,c=clean[i-1],clean[(i+1)%len(clean)]
            if (b[0]-a[0])*(c[1]-b[1])==(b[1]-a[1])*(c[0]-b[0]):
                del clean[i];changed=True;break
    area=sum(x1*y2-x2*y1 for (x1,y1),(x2,y2) in zip(clean,clean[1:]+clean[:1]))
    if len(clean)<3 or abs(area)<32:return False
    if (area>0)!=hole:clean.reverse()
    if radius:
        # Rounded tangent transitions are real quadratic Bézier segments, not
        # merely chamfered polygons or a raster effect. Limit each transition
        # so adjacent segments cannot cross or consume short counters.
        def step(p,q,d):
            dx=q[0]-p[0];dy=q[1]-p[1];L=hypot(dx,dy)
            v=min(d/L,.34) if L else 0
            return round(p[0]+dx*v),round(p[1]+dy*v)
        pre=[];post=[]
        for i,p in enumerate(clean):
            a=clean[i-1];b=clean[(i+1)%len(clean)]
            d=min(radius,.34*hypot(p[0]-a[0],p[1]-a[1]),.34*hypot(p[0]-b[0],p[1]-b[1]))
            pre.append(step(p,a,d) if d>=3 else p);post.append(step(p,b,d) if d>=3 else p)
        pen.moveTo(post[0])
        last=post[0]
        for i in list(range(1,len(clean)))+[0]:
            if pre[i]!=last:pen.lineTo(pre[i])
            if pre[i]!=clean[i] and clean[i]!=post[i] and pre[i]!=post[i]:
                pen.qCurveTo(clean[i],post[i])
            else:
                if pre[i]!=clean[i]:pen.lineTo(clean[i])
                if clean[i]!=post[i]:pen.lineTo(post[i])
            last=post[i]
    else:
        pen.moveTo(clean[0])
        for p in clean[1:]:pen.lineTo(p)
    pen.closePath();return True

def convert(g,nominal,scale_x,sb,radius=0):
    pen=TTGlyphPen(None)
    if g is None or g.IsEmpty():return pen.glyph(),round(nominal*scale_x+2*sb),0,None
    xlo,xhi,ylo,yhi=bounds(g)
    # Anchor within the nominal advance, then enlarge only where a genuine overhang demands it.
    left=min(0,xlo);right=max(nominal,xhi)
    offset=sb-left*scale_x
    f=transform(g,lambda x,y:(x*scale_x+offset,H-y)).SetPrecision(1)
    if not f.IsValid():f=f.MakeValid()
    for poly in polygons(f):
        for i,rr in enumerate(poly):emit_ring(pen,rr,i>0,radius)
    glyph=pen.glyph();glyph.recalcBounds({})
    if glyph.numberOfContours<=0:raise ValueError('Non-space outline became empty')
    return glyph,round((right-left)*scale_x+2*sb),glyph.xMin,f

def kern_pairs(G,weight,style):
    # Initial spacing pass plus pair adjustments for principal diagonal/overhang combinations.
    groups=[('AАÀÁÂÃÄÅĀĂĄ','VУYÝŸWТT',-58),('VУW','AАÀÁÂÃÄÅĀĂĄaаoоеe',-60),('YУÝŸ','AАaаoоеe',-68),('TТŤ','AАaаoоеeсcуy',-68),('LЛ','TТVYУW',-55),('FГ','AАaаoоеe',-47),('PР','AАaа',-42),('ГТVYW','.,',-65),('АA','ЧУ',-35),('rг','.,',-34),('vwyу','.,',-28),('ТT','rг',-33),('Г','оаэ',-55),('ЛL','ОO',-24),('АA','ОO',-18)]
    pairs={}
    for left,right,val in groups:
        for a in left:
            for b in right:
                if a in G and b in G:
                    adj=round(val*(.95 if style=='Arc' else 1.0)*(.84 if weight==900 else 1))
                    pairs[(name(a),name(b))]=adj
    return pairs

def build(family,weight):
    G,sx,t=make_design(family,weight)
    # Explicit recommended character standard: full ASCII, Latin-1 letters/symbols, Latin Ext-A, Cyrillic 0400–045F.
    required=set(range(32,127))|set(range(0x00A0,0x0100))|set(range(0x0100,0x0180))|set(range(0x0400,0x0460))
    missing=required-{ord(c) for c in G}
    # Some spacing symbols are declared in the design source; report any remaining without pretending coverage.
    wname=WEIGHTS[weight];base=f'Kamnir {family}'
    # Enable legacy RIBBI style linking without causing Light/Medium/Black to disappear.
    legacy=base if weight in (400,700) else base+' '+wname
    legstyle='Bold' if weight==700 else 'Regular'
    ps=f'Kamnir{family}-{wname}'
    sb=round((48 if family=='Arc' else 46)-(weight-300)/600*12)
    radius=78 if family=='Arc' else 0
    cmap={};glyphs={};metrics={};geometry={};p=TTGlyphPen(None)
    nd=ring(0,0,500,H,70,30)
    glyphs['.notdef'],adv,lsb,_=convert(nd,500,1,55,radius);metrics['.notdef']=(adv,lsb)
    for ch,(nom,g) in sorted(G.items(),key=lambda itm:ord(itm[0])):
        gn=name(ch);cmap[ord(ch)]=gn
        if ud.category(ch)=='Mn':
            pen=TTGlyphPen(None)
            geo=transform(g,lambda x,y:(x*sx,H-y)).SetPrecision(1)
            for po in polygons(geo):
                for i,rr in enumerate(po):emit_ring(pen,rr,i>0,radius)
            glyph=pen.glyph();glyph.recalcBounds({});adv=0;lsb=glyph.xMin
        else: glyph,adv,lsb,geo=convert(g,nom,sx,sb,radius)
        if ch in (' ',' ',' ',' ',' '):
            adv=round(nom*sx);lsb=0
        glyphs[gn]=glyph;metrics[gn]=(adv,lsb);geometry[gn]=geo
    # Required unencoded helpers: Turkic dotted-i, lateral caron, and
    # Catalan punt volat at upper- and lowercase heights.
    import copy
    glyphs['idotaccent']=copy.deepcopy(glyphs[name('i')]);metrics['idotaccent']=metrics[name('i')]
    altmark=stroke([(0,0),(-70,118)],max(38,t*.42))
    l,r,yt,yb=bounds(altmark)
    altmark=move(altmark,-(l+r)/2,H-yb)
    pen=TTGlyphPen(None); ag=transform(altmark,lambda x,y:(x*sx,H-y)).SetPrecision(1)
    for po in polygons(ag):
        for i,rr in enumerate(po):emit_ring(pen,rr,i>0,radius)
    gg=pen.glyph();gg.recalcBounds({});glyphs['caroncomb.alt']=gg;metrics['caroncomb.alt']=(0,gg.xMin)
    for gn,dy in [('periodcentered.loclCAT',TOP*.50),('periodcentered.loclCAT.case',0)]:
        nom,geo=G['·']
        glyph,adv,lsb,_=convert(move(geo,0,dy),nom,sx,max(20,sb-12),radius)
        glyphs[gn]=glyph;metrics[gn]=(adv,lsb)
    # Stable glyph IDs and consistent font metrics across the family.
    fb=FontBuilder(1000,isTTF=True);order=list(glyphs)
    fb.setupGlyphOrder(order);fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs);fb.setupHorizontalMetrics(metrics)
    maxY=max(getattr(g,'yMax',0) for g in glyphs.values());minY=min(getattr(g,'yMin',0) for g in glyphs.values())
    top=1040;bottom=-500
    if maxY>top or minY<bottom:raise ValueError(f'Clip risk {ps}: {maxY} {minY}')
    fb.setupHorizontalHeader(ascent=top,descent=bottom,lineGap=0)
    named=dict(familyName=legacy,styleName=legstyle,fullName=base+' '+wname,uniqueFontIdentifier=f'0.921;OSNO;{ps}',psName=ps,version='Version 0.921',manufacturer='OSNOVANO Type',vendorURL='https://osnovano.com',copyright=COPYRIGHT,licenseDescription=LICENSE,licenseInfoURL='https://openfontlicense.org',description='Geometric display typeface with Latin and Cyrillic character support.')
    if weight not in (400,700):named.update(typographicFamily=base,typographicSubfamily=wname)
    fb.setupNameTable(named)
    fs=(1<<7)|(1<<8)|((1<<5) if weight==700 else (1<<6))
    fb.setupOS2(sTypoAscender=top,sTypoDescender=bottom,sTypoLineGap=0,usWinAscent=top,usWinDescent=-bottom,usWeightClass=weight,usWidthClass=5,fsSelection=fs,achVendID='OSNO',sxHeight=530,sCapHeight=720,fsType=0,version=4)
    fb.setupPost(keepGlyphNames=True);fb.font['head'].macStyle=1 if weight==700 else 0
    fb.font['head'].fontRevision=.921
    fb.font['head'].created=fb.font['head'].modified=timestampSinceEpoch(datetime(2026,12,31,tzinfo=timezone.utc).timestamp())
    fb.font.recalcTimestamp=False
    pairs=kern_pairs(G,weight,family)
    fea='languagesystem DFLT dflt; languagesystem latn dflt; languagesystem latn CAT; languagesystem latn TRK; languagesystem latn AZE; languagesystem cyrl dflt; feature kern {\n'+'\n'.join(f'pos {a} {b} {v};' for (a,b),v in sorted(pairs.items()))+'\n} kern;'
    # Canonical composition and basic single-mark attachment.
    # Diacritic marks have zero advance; the ccmp rules preserve the precomposed form.
    ccmp=[]
    for ch in G:
        ds=ud.normalize('NFD',ch)
        if len(ds)==2 and ds[0] in G and ds[1] in G and ud.category(ds[1])=='Mn':
            ccmp.append(f'sub {name(ds[0])} {name(ds[1])} by {name(ch)};')
    fea += ' feature ccmp {\n'+'\n'.join(ccmp)+'\n} ccmp;'
    # Dotless j before an acute mark; Catalan middle dot substitutions.
    fea += ' feature ccmp { sub uni006A\' uni0301 by uni0237; } ccmp;'
    fea += ' feature locl { script latn; language CAT; sub uni006C uni00B7\' uni006C by periodcentered.loclCAT; sub uni004C uni00B7\' uni004C by periodcentered.loclCAT.case; language TRK; sub uni0069 by idotaccent; language AZE; sub uni0069 by idotaccent; } locl;'
    marks=[]
    for ch in G:
        if ud.category(ch)=='Mn':
            mc='@BOTTOM' if ord(ch) in (0x326,0x327,0x328,0x323) else '@TOP'
            marks.append(f'markClass {name(ch)} <anchor 0 0> {mc};')
    marks.append('markClass caroncomb.alt <anchor 0 0> @TOP;')
    bases=[]
    for ch in G:
        if ud.category(ch).startswith('L'):
            g=glyphs[name(ch)]
            if g.numberOfContours>0:
                x=round((g.xMin+g.xMax)/2)
                bases.append(f'pos base {name(ch)} <anchor {x} {g.yMax+48}> mark @TOP <anchor {x} {g.yMin-30}> mark @BOTTOM;')
    gg=glyphs['idotaccent'];bases.append(f'pos base idotaccent <anchor {(gg.xMin+gg.xMax)//2} {gg.yMax+48}> mark @TOP <anchor {(gg.xMin+gg.xMax)//2} {gg.yMin-30}> mark @BOTTOM;')
    fea += '\n'+'\n'.join(marks)+'\nfeature mark {\n'+'\n'.join(bases)+'\n} mark;'
    addOpenTypeFeaturesFromString(fb.font,fea)
    fb.font['OS/2'].recalcUnicodeRanges(fb.font)
    fb.font['OS/2'].recalcCodePageRanges(fb.font)
    # Editable UFO generated directly from procedural outlines and feature source.
    ufo=UFO();info=ufo.info
    info.familyName=base;info.styleName=wname;info.unitsPerEm=1000
    info.ascender=top;info.descender=bottom;info.xHeight=530;info.capHeight=720
    info.versionMajor=0;info.versionMinor=921
    info.copyright=COPYRIGHT;info.openTypeNameLicense=LICENSE;info.openTypeNameLicenseURL='https://openfontlicense.org'
    info.openTypeNameManufacturer='OSNOVANO Type';info.openTypeNameManufacturerURL='https://osnovano.com';info.openTypeOS2VendorID='OSNO'
    info.openTypeOS2WeightClass=weight;info.openTypeOS2WidthClass=5;info.openTypeOS2Type=[0]
    info.openTypeOS2TypoAscender=top;info.openTypeOS2TypoDescender=bottom;info.openTypeOS2TypoLineGap=0
    info.openTypeOS2WinAscent=top;info.openTypeOS2WinDescent=-bottom
    info.openTypeHheaAscender=top;info.openTypeHheaDescender=bottom;info.openTypeHheaLineGap=0
    info.styleMapFamilyName=legacy;info.styleMapStyleName=legstyle.lower()
    ufo.glyphOrder=order
    inverse={}
    for cp,gn in cmap.items():inverse.setdefault(gn,[]).append(cp)
    glyphset=fb.font.getGlyphSet()
    for gn in order:
        ug=ufo.newGlyph(gn);ug.width=metrics[gn][0];ug.unicodes=inverse.get(gn,[])
        glyphset[gn].draw(ug.getPen())
    ufo.features.text=fea
    ufo.save(ROOT/'sources'/(ps+'.ufo'),overwrite=True)
    # Add static weight metadata.
    buildStatTable(fb.font,[dict(tag='wght',name='Weight',ordering=0,values=[dict(value=weight,name=wname,flags=2 if weight==400 else 0)])])
    ttf=OUT/'ttf'/(ps+'.ttf');fb.save(ttf)
    font=TTFont(ttf,recalcTimestamp=False);font.flavor='woff2';font.save(OUT/'webfonts'/(ps+'.woff2'))
    print(ps,len(cmap),'chars',len(pairs),'pairs', 'bounds',minY,maxY,'unmapped Latin-1 etc',','.join(f'U+{v:04X}' for v in sorted(missing)),flush=True)
    return dict(name=ps,family=base,style=wname,weight=weight,characters=len(cmap),pairs=len(pairs),bounds=[minY,maxY],missing=[f'U+{v:04X}' for v in sorted(missing)])

if __name__=='__main__':
    report=[build(f,w) for f in (FAMILY,) for w in WEIGHTS]
    (ROOT/'build_report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
