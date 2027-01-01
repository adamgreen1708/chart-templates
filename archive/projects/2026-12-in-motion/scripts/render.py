"""Project-specific deterministic SVG renderer. No generative image editing."""
import calendar, json, math, collections, datetime as dt
from pathlib import Path
import xml.etree.ElementTree as ET
import cairosvg
from PIL import Image, ImageFont

ROOT=Path(__file__).resolve().parents[1]
D=json.loads((ROOT/'data'/'chart_data.json').read_text())
YEAR=D['year']
days=[dt.date(YEAR,1,1)+dt.timedelta(days=i) for i in range(365)]
sports=[D['activity_by_day'].get(str(i+1),'') for i in range(365)]
counts=collections.Counter(''.join(sports))
active=sum(bool(s) for s in sports)
weekend=lambda day: day.weekday()>=5
assert len(set(days))==365 and days[-1]==dt.date(YEAR,12,31)
assert counts=={'R':79,'C':43} and active==109
assert sum(map(weekend,days))==104
assert sum(len(s) for d,s in zip(days,sports) if weekend(d))==61
assert abs(sum(D['monthly_miles'])-sum(D['sport_miles'].values()))<.00001
assert all(set(s)<={'R','C'} for s in sports)
for sport in ('R','C'):
    assert len(D['monthly_sport_miles'][sport])==12
    assert abs(sum(D['monthly_sport_miles'][sport])-D['sport_miles'][sport])<.00001
for m in range(12):
    assert abs(sum(D['monthly_sport_miles'][sport][m] for sport in ('R','C'))-D['monthly_miles'][m])<.00001
BG='#F1F1EF'; INK='#172B35'; MUTED='#53656C'; LINE='#C9D1D0'
COL={'R':'#B74250','C':'#167E8B','':'#DCE3E3'}
WEEKEND_COL={'R':'#91343F','C':'#11636D','':'#B7C5C7'}
W,H=1600,1100
root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(W),height=str(H),viewBox=f'0 0 {W} {H}')
def el(tag,parent=root,**kw):
    return ET.SubElement(parent,tag,{k.replace('_','-'):str(v) for k,v in kw.items()})
def txt(x,y,s,size=17,bold=False,color=MUTED,anchor='start',serif=False):
    el('text',x=x,y=y,font_family='DejaVu Serif, serif' if serif else 'DejaVu Sans, sans-serif',font_size=size,font_weight=700 if bold else 400,fill=color,text_anchor=anchor).text=str(s)
def rect(x,y,w,h,color,parent=root,rx=0):
    return el('rect',parent,x=x,y=y,width=w,height=h,rx=rx,fill=color,stroke=BG,stroke_width=.85)
def circle(x,y,r,color,parent=root,**kw):
    return el('circle',parent,cx=x,cy=y,r=r,fill=color,**kw)
def line(x1,y1,x2,y2,color=LINE,width=1):
    return el('line',x1=x1,y1=y1,x2=x2,y2=y2,stroke=color,stroke_width=width)
def icon(parent,s,x,y,angle,scale,mirror):
    # Mirror on return rows instead of rotating people upside down.
    g=el('g',parent,transform=f'translate({x:.4f},{y:.4f}) rotate({angle:.4f}) scale({-scale if mirror else scale:.4f},{scale:.4f}) translate(-12,-12)',fill='none',stroke='white',stroke_width=1.85,stroke_linecap='round',stroke_linejoin='round',data_sport=s,data_direction='left' if mirror else 'right')
    if s=='R':
        circle(15.5,4.3,2,'white',g,stroke='none')
        el('path',g,d='M13.8 8 L10 12 L15 15 L18 21 M10 12 L6 18 L1.5 18 M12 9 L17 12 L21 10 M12 9 L8 7 L4 11')
    else:
        circle(5.5,16.5,4.1,'none',g);circle(18.5,16.5,4.1,'none',g)
        el('path',g,d='M5.5 16.5 L10 9 L14 16.5 L5.5 16.5 M14 16.5 L18.5 16.5 L15.5 7 L19 7 M8.5 9 L12 9')
def p(cx,cy,r,a):
    return f'{cx+r*math.cos(a):.5f},{cy+r*math.sin(a):.5f}'
def sector(parent,cx,cy,r0,r1,a,b,color):
    sweep=int(b>a)
    el('path',parent,d=f'M{p(cx,cy,r1,a)} A{r1},{r1} 0 0 {sweep} {p(cx,cy,r1,b)} L{p(cx,cy,r0,b)} A{r0},{r0} 0 0 {1-sweep} {p(cx,cy,r0,a)} Z',fill=color,stroke=BG,stroke_width=.85)
rect(0,0,W,H,BG)
txt(64,48,'Coffeetableviz   |   2026  /  PERSONAL ACTIVITY REVIEW',16,True)
txt(64,103,'My 2026 in motion',52,True,INK,serif=True)
txt(65,139,f'{sum(counts.values())} runs and rides across {active} days. That’s {active/365:.0%} of the year.',23,color=INK)
for y,s in [(48,'1 block = 1 day'),(74,'Split blocks = multiple activities'),(100,'Dotted lines = first day of each month'),(126,'Circled numbers = monthly activity totals')]:txt(1536,y,s,17,anchor='end')
for x,s,label in [(65,'R','Running'),(292,'C','Cycling')]:
    rect(x,162,43,43,COL[s],rx=4);icon(root,s,x+21.5,183.5,0,1.28,False)
    txt(x+54,181,counts[s],23,True,INK)
    txt(x+54,201,f'{label} · {D["sport_miles"][s]:.0f} mi',15)
rect(519,162,43,43,COL[''],rx=4);circle(540.5,183.5,3,'#A0B0B3')
txt(573,181,365-active,23,True,INK);txt(573,200,'No run or ride recorded',15)
rect(1003,174,23,23,COL[''],rx=2);rect(1026,174,23,23,WEEKEND_COL[''],rx=2)
circle(1014.5,185.5,2,'#A7B6B8');circle(1037.5,185.5,2,'#A7B6B8')
txt(1060,181,'Weekends',16,True,INK);txt(1060,200,'Sat & Sun · darker shade',15)
line(64,224,1536,224)
# Six rows, five eight-day turns, final row has 55 days; 325 + 40 = 365.
positions=[]
for row in range(6):
    n=55 if row==5 else 54
    y=268+131*row; w=1290/n
    for j in range(n):
        x=155+w*(j+.5 if row%2==0 else n-j-.5)
        positions.append(('straight',row,x,y,w))
    if row<5:
        cx=1445 if row%2==0 else 155; cy=y+65.5
        sign=1 if row%2==0 else -1
        for j in range(8):
            a=-math.pi/2+sign*j*math.pi/8
            b=a+sign*math.pi/8
            positions.append(('curve',row,cx,cy,a,b,sign))
assert len(positions)==365
manifest=[]
for d,s,pos in zip(days,sports,positions):
    is_weekend=weekend(d); h=38
    palette=WEEKEND_COL if is_weekend else COL
    g=el('g',data_date=d.isoformat(),data_weekend=str(is_weekend).lower(),data_height=h,data_activities=s)
    el('title',g).text=f'{d:%A %d %B}: '+(', '.join({'R':'Run','C':'Ride'}[v] for v in s) if s else 'No run or ride recorded')
    marks=s or ' '
    n=len(marks)
    kind,row,*geom=pos
    if kind=='straight':
        x,y,w=geom
        for j,v in enumerate(marks):
            yc=y-h/2+h*(j+.5)/n
            rect(x-w/2,y-h/2+h*j/n,w,h/n,palette[v.strip()],g)
            if v==' ':circle(x,yc,2.3,'#A7B6B8',g)
            else:icon(g,v,x,yc,0,min(.79,(h/n-2)/24),bool(row%2))
        if d.day==1:
            xx=x-w/2 if row%2==0 else x+w/2
            el('line',g,x1=xx,y1=y-h/2,x2=xx,y2=y+h/2,stroke=INK,stroke_width=2.5,stroke_dasharray='3 3',data_month_start=d.isoformat())
        direction='left' if row%2 else 'right'
    else:
        cx,cy,a,b,sign=geom; r=65.5; mid=(a+b)/2
        tangent=math.degrees(mid+sign*math.pi/2)%360
        mirror=math.cos(math.radians(tangent))<0
        rotation=(tangent-180 if mirror else tangent)
        if rotation>180:rotation-=360
        for j,v in enumerate(marks):
            r0=r-h/2+h*j/n;r1=r0+h/n;rc=(r0+r1)/2
            sector(g,cx,cy,r0,r1,a,b,palette[v.strip()])
            x=cx+rc*math.cos(mid);y=cy+rc*math.sin(mid)
            if v==' ':circle(x,y,2.3,'#A7B6B8',g)
            else:icon(g,v,x,y,rotation,min(.79,(h/n-2)/24),mirror)
        if d.day==1:
            el('path',g,d=f'M{p(cx,cy,r-h/2,a)} L{p(cx,cy,r+h/2,a)}',stroke=INK,stroke_width=2.5,stroke_dasharray='3 3',data_month_start=d.isoformat(),fill='none')
        direction='left' if mirror else 'right'
    manifest.append({'date':d.isoformat(),'weekend':is_weekend,'height':h,'row':row+1,'kind':kind,'direction':direction,'activities':s})
# Align annotations to the two editor-approved columns within their month segments.
# Measure the complete annotation (circle, title and coloured mileage spans).
regular=ImageFont.truetype('DejaVuSans.ttf',15)
bold=ImageFont.truetype('DejaVuSans-Bold.ttf',15)
heading=ImageFont.truetype('DejaVuSans-Bold.ttf',19)
month_layout=[]
LEFT_MONTHS={1,4,5,8,9,12}
MONTH_TEXT_X={m:(360.0 if m in LEFT_MONTHS else 1000.0) for m in range(1,13)}
for month in range(1,13):
    sel=[s for d,s in zip(days,sports) if d.month==month]
    n=sum(map(len,sel)); a=sum(bool(s) for s in sel)
    straight=[pos for d,pos in zip(days,positions) if d.month==month and pos[0]=='straight']
    assert straight
    row=collections.Counter(pos[1] for pos in straight).most_common(1)[0][0]
    segment=[pos for pos in straight if pos[1]==row]
    left=min(pos[2]-pos[4]/2 for pos in segment)
    right=max(pos[2]+pos[4]/2 for pos in segment)
    y=317+row*131
    active_text=f'{a} active {"day" if a==1 else "days"}'
    parts=[f'{D["monthly_sport_miles"][sport][month-1]:.0f} mi {word}' for sport,word in [('R','run'),('C','ride')]]
    text_width=max(heading.getlength(calendar.month_name[month]),regular.getlength(active_text)+sum(regular.getlength(' · ')+bold.getlength(part) for part in parts))
    # Fixed text anchors reproduce the editor-approved alignment exactly.
    x=MONTH_TEXT_X[month]-29.0
    assert x-18>=left+8 and x+29+text_width<=right-8
    month_layout.append({'month':month,'row':row+1,'segment_left':left,'segment_right':right,'label_left':x-18,'label_right':x+29+text_width,'label_center':(x-18+x+29+text_width)/2,'text_x':x+29})
    circle(x,y-5,18,'none',stroke=INK,stroke_width=1.5)
    txt(x,y,n,18,True,INK,'middle')
    txt(x+29,y-7,calendar.month_name[month],19,True,INK)
    label=el('text',x=x+29,y=y+13,font_family='DejaVu Sans, sans-serif',font_size=15,fill=MUTED,data_month=month)
    label.text=active_text
    for sport,word in [('R','run'),('C','ride')]:
        amount=D['monthly_sport_miles'][sport][month-1]
        sep=el('tspan',label,fill=MUTED);sep.text=' · '
        part=el('tspan',label,fill=WEEKEND_COL[sport],font_weight=700,data_sport=sport)
        part.text=f'{amount:.0f} mi {word}'
line(64,1002,1536,1002)
streak=best=0
for s in sports:
    streak=streak+1 if s else 0;best=max(best,streak)
mins=round(sum(D['sport_seconds'].values())/60)
for x,value,label in [(64,f'{sum(D["sport_miles"].values()):.0f} mi','Total distance'),(365,f'{mins//60}h {mins%60:02d}m','Recorded active time'),(710,f'{best} days','Longest active streak'),(1040,f'{sum(counts.values())/(365/7):.1f} / week','Average activities')]:
    txt(x,1030,value,26,True,INK);txt(x,1053,label,16)
txt(64,1084,'Source: supplied 2026 activity export (Garmin via Tredict). Runs and rides only; walks and kayaking excluded.',13)
txt(1536,1084,'coffeetableviz.com  |  ADAM GREEN  /  2026',13,True,anchor='end')
# Validate actual rendered SVG group geometry and directional metadata, not merely the input.
groups=[e for e in root if e.tag=='g' and 'data-date' in e.attrib]
assert len(groups)==365
assert [e.get('data-date') for e in groups]==[d.isoformat() for d in days]
assert all(float(e.get('data-height'))==38 for e in groups)
assert sum(e.get('data-weekend')=='true' for e in groups)==104
for g,m,d in zip(groups,manifest,days):
    h=float(g.get('data-height'))
    assert math.isclose(h,38)
    assert g.get('data-weekend')==str(d.weekday()>=5).lower()
    glyphs=[e for e in g if e.tag=='g']
    assert ''.join(e.get('data-sport') for e in glyphs)==m['activities']
    if m['kind']=='straight':
        expect='right' if m['row']%2 else 'left'
        assert all(e.get('data-direction')==expect for e in glyphs)
        boxes=[e for e in g if e.tag=='rect']
        assert math.isclose(sum(float(e.get('height')) for e in boxes),h)
    else:
        assert len([e for e in g if e.tag=='path' and e.get('fill') in set(COL.values())|set(WEEKEND_COL.values())])==max(1,len(m['activities']))
    palette=WEEKEND_COL if d.weekday()>=5 else COL
    tiles=[e for e in g if e.tag in ('rect','path') and e.get('fill') in set(COL.values())|set(WEEKEND_COL.values())]
    assert [e.get('fill') for e in tiles]==[palette[v.strip()] for v in (m['activities'] or ' ')]
# Check month dividers against dated groups and actual tile geometry.
for d,g,pos in zip(days,groups,positions):
    markers=[e for e in g if e.get('data-month-start')]
    assert len(markers)==int(d.day==1)
    if markers:
        marker=markers[0]
        assert marker.get('data-month-start')==d.isoformat()
        if pos[0]=='straight':
            _,row,cx,cy,w=pos
            boundary=cx-w/2 if row%2==0 else cx+w/2
            assert math.isclose(float(marker.get('x1')),boundary)
            assert math.isclose(float(marker.get('x2')),boundary)
        else:
            _,row,cx,cy,a,b,sign=pos
            assert marker.get('d')==f'M{p(cx,cy,65.5-19,a)} L{p(cx,cy,65.5+19,a)}'
assert len(month_layout)==12
ordered=sorted(month_layout,key=lambda m:(m['row'],m['label_left']))
for left,right in zip(ordered,ordered[1:]):
    if left['row']==right['row']:
        assert left['label_right']+16<=right['label_left']
labels=[e for e in root if e.tag=='text' and 'data-month' in e.attrib]
assert len(labels)==12
for month,label in enumerate(labels):
    assert float(label.get('x'))==MONTH_TEXT_X[month+1]
    spans=[e for e in label if e.get('data-sport')]
    assert [(e.get('data-sport'),e.get('fill'),e.text) for e in spans]==[(sport,WEEKEND_COL[sport],f'{D["monthly_sport_miles"][sport][month]:.0f} mi {word}') for sport,word in [('R','run'),('C','ride')]]
assert best==5
out=ROOT/'output';out.mkdir(exist_ok=True)
svg=out/'my_2026_in_motion.svg'
ET.ElementTree(root).write(svg,encoding='utf-8',xml_declaration=True)
cairosvg.svg2png(url=str(svg),write_to=str(out/'my_2026_in_motion.png'),output_width=3200,output_height=2200)
with Image.open(out/'my_2026_in_motion.png') as img:
    for width in (390,320):
        img.resize((width,round(width*H/W)),Image.Resampling.LANCZOS).save(out/f'qa_{width}.png')
(out/'qa.json').write_text(json.dumps({'days':len(groups),'weekends':104,'weekdays':261,'weekend_height':38,'weekday_height':38,'runs':counts['R'],'rides':counts['C'],'active_days':active,'weekend_activities':61,'weekday_palette':COL,'weekend_palette':WEEKEND_COL,'monthly_sport_miles':D['monthly_sport_miles'],'month_label_layout':month_layout,'daily_geometry':manifest},indent=2))
print('PASS: 365 unique dates, 104 weekend-only darker blocks, all 365 day blocks equal height, 261 unchanged weekday colours, 122 activity icons, directional rule, totals, streak and 12 colour-coded monthly mileage splits, 12 exact month-start dividers and 12 labels contained within their month segments and aligned to two fixed columns.')
