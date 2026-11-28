from pathlib import Path
import csv, math, calendar
import numpy as np
from PIL import Image, ImageDraw, ImageFont
P=Path(__file__).parent
rows=list(csv.DictReader((P/'daylight_monthly.csv').open()))
by={y:sorted([r for r in rows if int(r['year'])==y],key=lambda r:int(r['month'])) for y in range(1910,2027)}
assert len(rows)==1402 and all(len(by[y])==12 for y in range(1910,2026)) and len(by[2026])==10
normal=sum(float(r['normal_1991_2020_hours']) for r in by[1910]); hi_hours=max(float(r['sunshine_hours']) for r in rows)
R=44.; K=.33
S=2; W,H=3600,2000
BG=(10,15,23); INK=(233,237,239); MUTED=(151,163,175)
NORMAL=(112,127,143); ANNUAL=(216,210,174); LIMIT=(103,119,138); CURVE=(231,220,171)
fontpath='/usr/share/fonts/truetype/dejavu/'
def f(n,mono=False):return ImageFont.truetype(fontpath+('DejaVuSansMono.ttf' if mono else 'DejaVuSans.ttf'),round(n*S))
def xy(p):return tuple(round(x*S) for x in p)
def text(d,x,y,t,n=18,c=MUTED,a='la',mono=False):d.text(xy((x,y)),t,font=f(n,mono),fill=c,anchor=a)
def line(d,ps,c,w=1):d.line([xy(p) for p in ps],fill=c,width=max(1,round(w*S)))
def mix(a,b,t):return tuple(round(i+(j-i)*t) for i,j in zip(a,b))
def ring(d,x,y,r,c,w=1,style='solid'):
 box=[xy((x-r,y-r)),xy((x+r,y+r))]
 if style=='solid':d.ellipse(box,outline=c,width=max(1,round(w*S)));return
 # Constant apparent dash lengths, regardless of radius.
 step=360*(8 if style=='dot' else 20)/(2*math.pi*r)
 count=max(6,round(360/step));step=360/count
 for i in range(count):d.arc(box,i*step,i*step+step*(.18 if style=='dot' else .52),fill=c,width=max(1,round(w*S)))
def pt(x,y,r,j,s):
 a=-math.pi/2+j*math.tau/12; return x+r*s*math.cos(a),y+r*s*math.sin(a)
def dotradius(h):return 5.3*math.sqrt(h/hi_hours)
def glass(im,x,y,r,p, key_sample=False):
 # monotonic signed deviation controls brilliance, reflectivity and halo;
 # the spherical silhouette retains its exact proportional data radius.
 t=np.clip((p-45)/135,0,1); gloss=t**1.65
 cx,cy=x*S,y*S; rr=r*S; pad=math.ceil(rr*3.2+3)
 x0=max(0,math.floor(cx-pad));y0=max(0,math.floor(cy-pad));x1=min(im.width,math.ceil(cx+pad));y1=min(im.height,math.ceil(cy+pad))
 yy,xx=np.mgrid[y0:y1,x0:x1].astype(float); X=(xx+.5-cx)/rr; Y=(yy+.5-cy)/rr; D=np.sqrt(X*X+Y*Y)
 a=np.asarray(im.crop((x0,y0,x1,y1))).astype(float)
 # Soft pale-yellow bloom, virtually absent for below-normal months.
 excess=np.maximum(D-1,0)
 halo=(.012+.31*gloss)*np.exp(-(excess/(.31+.31*gloss))**2)+(.004+.065*gloss)*np.exp(-(excess/1.25)**2)
 halo*=D>.96
 if key_sample: halo*=.20
 a+=(np.array([255,235,143])-a)*halo[...,None]
 z=np.sqrt(np.clip(1-D*D,0,1)); light=np.clip(-.48*X-.55*Y+.73*z,0,1)
 dark=np.array([41,47,56])+gloss*np.array([40,38,13]); bright=np.array([119,128,137])+gloss*np.array([122,110,31])
 body=dark+light[...,None]*(bright-dark)+z[...,None]*np.array([8,10,12])
 # Refractive rim and a soft reflected lower crescent.
 rim=np.exp(-((D-.91)/.075)**2)*(.12+.46*gloss)*(.4+.6*np.clip(-X-Y+.25,0,1))
 body+=(np.array([255,242,161])-body)*rim[...,None]
 spec=np.exp(-(((X+.31)/.26)**2+((Y+.38)/.18)**2)*1.7)*(.04+.94*gloss)
 sharp=np.exp(-(((X+.39)/.10)**2+((Y+.43)/.075)**2)*1.5)*(.01+.55*gloss)
 bounce=np.exp(-(((X-.30)/.39)**2+((Y-.56)/.11)**2)*1.4)*(.035+.25*gloss)
 body+=(np.array([255,253,207])-body)*np.clip(spec+sharp+bounce,0,1)[...,None]
 if key_sample: body=np.array(BG)+(body-np.array(BG))*.78
 alpha=np.clip((1-D)*rr+.5,0,1); a=a*(1-alpha[...,None])+body*alpha[...,None]
 im.paste(Image.fromarray(np.uint8(np.clip(a,0,255))),(x0,y0))


def annual_total(year): return sum(float(r['sunshine_hours']) for r in by[year])
def geometry(year):
 rs=by[year]; A=R*math.sqrt(annual_total(year)/normal) if len(rs)==12 else R
 vals=[(int(r['month'])-1,float(r['percent_of_normal']),float(r['sunshine_hours'])) for r in rs]
 radii=[A+K*(p-100) for j,p,h in vals]
 assert min(radii)>0
 return A,vals,radii

def draw_rings(d,x,y,s,A,radii,complete=True):
 ring(d,x,y,min(radii)*s,LIMIT,.68*s,'dot');ring(d,x,y,max(radii)*s,LIMIT,.68*s,'dash')
 ring(d,x,y,R*s,NORMAL,.72*s)
 if complete:ring(d,x,y,A*s,ANNUAL,.90*s)

def draw_year(im,d,x,y,year,s,labels=False):
 A,vals,radii=geometry(year)
 draw_rings(d,x,y,s,A,radii,len(vals)==12)
 for (j,p,h),r in zip(vals,radii):line(d,[pt(x,y,A,j,s),pt(x,y,r,j,s)],mix(BG,CURVE,.25),.42*s)
 pairs=list(zip(range(len(vals)-1),range(1,len(vals))))
 if len(vals)==12:pairs.append((11,0))
 curve=[]
 for j,k in pairs:
  a,b=radii[j],radii[k]
  curve.extend(pt(x,y,a+(b-a)*t/32,j+t/32,s) for t in range(32))
 curve.append(pt(x,y,radii[pairs[-1][1]],pairs[-1][1],s))
 line(d,curve,mix(BG,CURVE,.12),2.0*s);line(d,curve,mix(BG,CURVE,.77),.64*s)
 # Quarter markers preserve the clock orientation without text clutter.
 for j in [0,3,6,9]:
  line(d,[pt(x,y,R+3,j,s),pt(x,y,R+(7 if j==0 else 5),j,s)],mix(BG,MUTED,.65),.5*s)
 for (j,p,h),r in zip(vals,radii):
  px,py=pt(x,y,r,j,s);glass(im,px,py,dotradius(h)*s,p)
 if labels:
  for j in range(12):
   px,py=pt(x,y,max(radii)+12,j,s);text(d,px,py,calendar.month_abbr[j+1].upper(),14,MUTED,'mm',True)
 return len(vals)

def extent(year):
 A,vals,radii=geometry(year)
 # conservative envelope includes visible halo, not merely the data radius.
 return max(R+8,max(radii),max(r+2.5*dotradius(h) for r,(_,_,h) in zip(radii,vals)))

im=Image.new('RGB',(W*S,H*S),BG);d=ImageDraw.Draw(im)
text(d,80,34,'S U N S H I N E',53,INK)
text(d,83,103,'117 YEARS OF SUNSHINE IN EAST ANGLIA  /  1910–2026',20,MUTED,mono=True)
text(d,3520,46,'EXHIBIT 002   /   V18',19,MUTED,'ra',True)
text(d,3520,98,'1,402 MONTHS OF BRIGHT SUNSHINE',21,INK,'ra')
line(d,[(80,137),(3520,137)],(39,50,63),.8)
# 12 decade columns; same radius scale for all years. Maximise space subject to safe envelopes.
rowmax=[max(extent(y) for y in by if y%10==j) for j in range(10)]
ystart=198; gap=5; scale=min(1.18,(1900-ystart-10*gap)/(2*sum(rowmax)))
yc=[]
for rad in rowmax:
 yc.append(ystart+rad*scale);ystart+=2*rad*scale+gap
assert ystart<=1900.001
count=0
for k,dec in enumerate(range(1910,2030,10)):
 x=147+k*237
 text(d,x,158,f'{dec}s',19,INK,'ma',True)
 for j in range(10):
  yr=dec+j
  if yr not in by:continue
  y=yc[j];count+=draw_year(im,d,x,y,yr,scale)
  labelx=x+96
  assert labelx-x>extent(yr)*scale-1,(yr,extent(yr)*scale)
  text(d,labelx,y,str(yr)+('*' if yr==2026 else ''),13,MUTED,'lm',True)
assert count==1402
# Integrated editorial key: inset in the composition at right, not a footer ribbon.
line(d,[(2950,158),(2950,1900)],(39,50,63),.8)
x0=2990
text(d,x0,172,'THE FOUR CIRCLES',24,INK,mono=True)
text(d,x0,211,'A guide to the 2025 signature',16,MUTED)
A,vals,radii=geometry(2025);lo,hi=min(radii),max(radii)
lo_i=radii.index(lo);hi_i=radii.index(hi)
kx,ky,ks=3130,448,1.75
draw_rings(d,kx,ky,ks,A,radii)
labels=[(hi,-43,310,'Maximum',f'{calendar.month_abbr[hi_i+1]} · {vals[hi_i][1]:.1f}% of normal',LIMIT),(A,-12,400,'Actual annual sunshine',f'{annual_total(2025):,.1f} hours',ANNUAL),(R,26,490,'Annual normal',f'{normal:,.1f} hours',NORMAL),(lo,63,580,'Minimum',f'{calendar.month_abbr[lo_i+1]} · {vals[lo_i][1]:.1f}% of normal',LIMIT)]
for rad,deg,ty,title,sub,c in labels:
 a=math.radians(deg); ax=kx+rad*ks*math.cos(a);ay=ky+rad*ks*math.sin(a)
 line(d,[(ax,ay),(3290,ty),(3300,ty)],c,.9)
 text(d,3310,ty-13,title,16,INK);text(d,3310,ty+10,sub,13,MUTED)
text(d,x0,655,'Minimum and maximum are relative monthly',16,MUTED)
text(d,x0,680,'extremes within each individual year.',16,MUTED)
line(d,[(x0,730),(3520,730)],(39,50,63),.8)
text(d,x0,761,'READING THE LIGHT',23,INK,mono=True)
# Real annual exemplar, with month labels and the same four-ring geometry.
ex,ey,es=3255,1015,2.65
draw_year(im,d,ex,ey,2025,es,True)
text(d,ex,ey-9,'2025',25,INK,'mm',True);text(d,ex,ey+19,f'{annual_total(2025):,.1f}h',14,MUTED,'mm',True)
text(d,x0,1265,'January at the top; months follow clockwise.',16,MUTED)
text(d,x0,1290,'Curve offset = departure from monthly normal,',16,MUTED)
text(d,x0,1315,'measured from the actual annual circle.',16,MUTED)
text(d,x0,1340,'Annual circle area = total sunshine hours.',16,MUTED)
line(d,[(x0,1383),(3520,1383)],(39,50,63),.8)
text(d,x0,1410,'THE MATERIAL OF LIGHT',22,INK,mono=True)
text(d,x0,1445,'Dot area = actual monthly sunshine hours.',16,MUTED)
text(d,x0,1470,'Brilliance = relative sunshine (1991–2020).',16,MUTED)
# Same relative dot size scale for real examples; enlargement is common.
for j,px,desc in [(9,3077,'Smoky'),(6,3255,'Ivory'),(2,3433,'Lemon')]:
 py=1580;_,pct,h=vals[j];glass(im,px,py,dotradius(h)*8,pct,key_sample=True)
 text(d,px,1640,calendar.month_abbr[j+1].upper()+f' · {pct:.0f}%',14,INK,'ma',True)
 text(d,px,1664,f'{h:.1f}h',14,MUTED,'ma',True);text(d,px,1688,desc,14,MUTED,'ma')
line(d,[(x0,1740),(3520,1740)],(39,50,63),.8)
text(d,x0,1770,'*2026: January–October only.',15,INK)
text(d,x0,1795,'Open curve; no actual annual circle.',15,MUTED)
text(d,x0,1820,'Monthly offsets measured from normal.',15,MUTED)
text(d,x0,1845,'August–October 2026 provisional.',15,MUTED)
line(d,[(80,1920),(3520,1920)],(39,50,63),.8)
text(d,80,1945,'COFFEETABLEVIZ  /  GALLERY 002',17,INK,mono=True)
text(d,3520,1945,'SOURCE: MET OFFICE HADUK-GRID / NCIC  ·  WORKING DATASET',15,MUTED,'ra',True)
text(d,3520,1970,'January 1910 – October 2026  /  116 complete years + one partial year',14,MUTED,'ra')
# Move the original key and grid without altering any year glyph pixels.
# The header/footer remain fixed. The key comes first, then the decade columns.
body=im.crop((0,145*S,W*S,1910*S))
im.paste(BG,(0,145*S,W*S,1910*S))
im.paste(body.crop((2970*S,0,3580*S,body.height)),(60*S,145*S))
im.paste(body.crop((0,0,2920*S,body.height)),(620*S,145*S))
d=ImageDraw.Draw(im)
line(d,[(650,158),(650,1900)],(39,50,63),.8)
# A broad background-only wash. Rank by complete-year sunshine totals.
# Keep every non-background pixel (including bead highlights, paths, rings and labels) unchanged.
ranked=sorted((y for y in by if len(by[y])==12),key=lambda y:(-annual_total(y),y))
hotspots=ranked[:6]
for rank,yr in enumerate(hotspots):
 x=147+((yr-1910)//10)*237+620; y=yc[yr%10]
 cx,cy=x*S,y*S; pad=94*S
 x0,y0=max(0,int(cx-pad)),max(0,int(cy-pad)); x1,y1=min(im.width,int(cx+pad)+1),min(im.height,int(cy+pad)+1)
 a=np.asarray(im.crop((x0,y0,x1,y1))).copy(); yy,xx=np.mgrid[y0:y1,x0:x1]
 dist=np.hypot(xx-cx,yy-cy)/S
 # Soft continuous field, feathered to zero at the boundary; never a luminous ring.
 strength=.23-.012*rank
 fade=np.clip((94-dist)/26,0,1); fade=fade*fade*(3-2*fade)
 alpha=strength*np.exp(-.5*(dist/47)**2)*fade
 mask=np.all(a==np.array(BG),axis=-1)
 warm=np.array([238,215,122]); new=np.rint(np.array(BG)+(warm-np.array(BG))*alpha[...,None]).astype(np.uint8)
 a[mask]=new[mask]; im.paste(Image.fromarray(a),(x0,y0))
# Label the selection rule in the key, below the existing partial-year note.
text(d,80,1874,'Background glow: six sunniest complete years.',15,INK)
text(d,80,1896,'Brighter wash = higher annual sunshine total.',13,MUTED)
im.save(P/'sunshine_v18.png')
im.resize((2400,1333),Image.Resampling.LANCZOS).save(P/'sunshine_v18_preview.png')
print('Hotspots:',[(y,round(annual_total(y),1)) for y in hotspots])
# Large three-year detail to assess material beyond preview resolution.
D=Image.new('RGB',(3300,1720),BG);dd=ImageDraw.Draw(D)
text(dd,50,28,'S U N S H I N E   /   M A T E R I A L   D E T A I L',24,INK)
text(dd,50,72,'Three annual signatures · identical geometry and V15 glass finish',15,MUTED)
for x,yr in [(275,1968),(800,1999),(1320,2025)]:
 cy=400;draw_year(D,dd,x,cy,yr,2.85,True)
 text(dd,x,675,f'{yr}  /  {annual_total(yr):,.1f}h',21,INK,'ma',True)
 _,v,rad=geometry(yr);ll=min(v,key=lambda a:a[1]);hh=max(v,key=lambda a:a[1])
 text(dd,x,710,f'{calendar.month_abbr[ll[0]+1]} {ll[1]:.0f}% – {calendar.month_abbr[hh[0]+1]} {hh[1]:.0f}%',15,MUTED,'ma',True)
line(dd,[(50,760),(1600,760)],(39,50,63),.8)
text(dd,50,790,'Dot area = monthly hours  /  Brilliance = relative monthly sunshine  /  Normal period: 1991–2020',15,MUTED)
D.save(P/'sunshine_v18_detail.png')
print('Rendered',count,'observations; scale',scale,'bottom',ystart, 'dimensions',im.size)
