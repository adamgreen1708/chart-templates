from pathlib import Path
import csv,json,math,hashlib
p=Path(__file__).parent
src=p/'daylight_monthly.csv'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='68bb00f8f7e37f0737d2d14884a9689b61292b3011809dfc9fde27171c99dc21'
rows=list(csv.DictReader(src.open())); years={y:[] for y in range(1910,2027)}
for r in rows: years[int(r['year'])].append([float(r['sunshine_hours']),float(r['normal_1991_2020_hours']),float(r['percent_of_normal']),r['source_status']=='provisional_monthly_release'])
assert len(rows)==1402 and all(len(v)==(10 if y==2026 else 12) for y,v in years.items())
normal=sum(r[1] for r in years[1910]); mx=max(r[0] for v in years.values() for r in v)
# Same bounds, centres and scale as archived V18 renderer; V20 only changes the key.
def extent(y):
 v=years[y]; A=44*math.sqrt(sum(r[0] for r in v)/normal) if len(v)==12 else 44
 rad=[A+.33*(r[2]-100) for r in v]
 return max(52,max(rad),max(a+2.5*5.3*math.sqrt(r[0]/mx) for a,r in zip(rad,v)))
rowmax=[max(extent(y) for y in years if y%10==j) for j in range(10)]; scale=min(1.18,(1900-198-50)/(2*sum(rowmax))); yc=[]; pos=198
for r in rowmax: yc.append(pos+r*scale);pos+=2*r*scale+5
payload={'years':years,'normal':normal,'maxHours':mx,'yCentres':yc,'scale':scale,'sourceSha256':hashlib.sha256(src.read_bytes()).hexdigest()}
(p.parents[2]/'site/gallery/sunshine/explore/data.json').write_text(json.dumps(payload,separators=(',',':'))+'\n')
