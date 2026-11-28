"""Read-only source reconciliation. Never overwrite the approved dataset or artwork."""
from pathlib import Path
import csv, hashlib, json, re, urllib.request
from decimal import Decimal
P=Path(__file__).resolve().parent
URL='https://www.metoffice.gov.uk/pub/data/weather/uk/climate/datasets/Sunshine/date/East_Anglia.txt'
expected={(int(r['year']),int(r['month'])):Decimal(r['sunshine_hours']) for r in csv.DictReader((P/'daylight_monthly.csv').open())}
report={'url':URL,'expected_months':len(expected),'mismatches':[],'missing_months':[],'status':'blocked'}
try:
 req=urllib.request.Request(URL,headers={'User-Agent':'Coffeetableviz source verification / sunshine exhibit'})
 with urllib.request.urlopen(req,timeout=35) as res: raw=res.read()
 txt=raw.decode('utf-8-sig'); assert 'East Anglia' in txt and 'bright sunshine' in txt and 'HadUK-Grid' in txt, 'Unexpected source content'
 (P/'official_snapshot.txt').write_bytes(raw)
 report['source_sha256']=hashlib.sha256(raw).hexdigest();report['source_updated']=next((l.strip() for l in txt.splitlines() if 'Last updated' in l),'not specified')
 # The fixed-width regional file uses seven-character month fields. Verify full rows against whitespace parsing before accepting them.
 official={}
 for l in txt.splitlines():
  if not re.match(r'^\d{4}\s',l):continue
  y=int(l[:4]); fields=[l[4+7*j:4+7*(j+1)].strip() for j in range(12)]
  if y<2026:
   assert fields==l.split()[1:13],f'Unexpected monthly column layout: {y}'
  for j,v in enumerate(fields,1):
   if re.fullmatch(r'\d+(?:\.\d+)?',v):official[y,j]=Decimal(v)
   elif v not in ('','---','-'):raise ValueError(f'Unexpected field {y}-{j}: {v!r}')
 overlap=sorted(expected.keys()&official.keys());report['compared_months']=len(overlap)
 report['mismatches']=[{'year':y,'month':m,'working':str(expected[y,m]),'official':str(official[y,m])} for y,m in overlap if expected[y,m]!=official[y,m]]
 report['missing_months']=[f'{y}-{m:02d}' for y,m in sorted(expected.keys()-official.keys())]
 report['additional_source_months']=[f'{y}-{m:02d}' for y,m in sorted(official.keys()-expected.keys())]
 report['complete_historical_match']=all(k in official and official[k]==v for k,v in expected.items() if k[0]<2026)
 report['status']='mismatch' if report['mismatches'] else ('match_on_overlap' if report['missing_months'] else 'full_match')
except Exception as e:report['error']=str(e)
(P/'official_reconciliation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
# Always preserve the report; fail the check when historical reconciliation cannot be established.
if not report.get('complete_historical_match') or report['mismatches']:raise SystemExit(1)
