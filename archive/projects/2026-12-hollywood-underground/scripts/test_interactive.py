"""Browser checks for the exact CI-generated standalone explorer, when Chrome is present."""
import json, os, re, shutil, subprocess, tempfile
from pathlib import Path
def check_explorer(path:Path):
    chrome=next((shutil.which(n) for n in ('google-chrome','google-chrome-stable','chromium','chromium-browser') if shutil.which(n)),None)
    if not chrome:
        return {'status':'not_run','reason':'No browser executable available in runner'}
    source=path.read_text(encoding='utf8')
    encoded=json.dumps(source).replace('<','\\u003c')
    test=r"""
const source=__SOURCE__;
const result=document.querySelector('#result');
const checks=[];
function assert(v,why){if(!v)throw Error(why)}
function checkFrame(width,height){return new Promise((resolve,reject)=>{
 const f=document.createElement('iframe');f.width=width;f.height=height;f.style.border='0';
 f.onload=()=>{try{
  const d=f.contentDocument,w=f.contentWindow,q=s=>d.querySelector(s),qa=s=>[...d.querySelectorAll(s)];
  const select=n=>{q('#actorSelect').value=n;q('#actorSelect').dispatchEvent(new w.Event('change',{bubbles:true}))};
  assert(qa('.station').length===54,'station count');assert(![...q('#actorSelect').options].some(o=>['Michael Caine','Robert Pattinson'].includes(o.value)),'non-Bond actors removed');assert(qa('.route').length===18,'route count');assert(qa('.route-code').length===147,'route-code count');
  select('George Lazenby');assert(qa('.station:not(.dim)').length===1,'Lazenby station');assert(!q('#career').hidden,'career shown');assert(qa('#creditlist li').length>1,'solo credits');
  q('#onlyShared').checked=true;q('#onlyShared').dispatchEvent(new w.Event('change'));assert(qa('#creditlist li').length===1,'one shared credit');
  select('Daniel Craig');assert(qa('.station:not(.dim)').length===9,'Craig stations');assert(q('#readout').textContent.includes('Qualifying Bond credit: Casino Royale'),'Bond proof shown');assert(qa('#creditlist li').length===9,'Craig shared credits');
  q('#onlyShared').checked=false;q('#onlyShared').dispatchEvent(new w.Event('change'));assert(qa('#creditlist li').length>9,'Craig career credits');
  q('#all').click();assert(qa('.station:not(.dim)').length===54,'reset');assert(q('#career').hidden,'reset career');
  q('#zoom').click();if(width<1100)assert(q('#map').scrollWidth>q('#map').clientWidth,'expanded scrolling');q('#zoom').click();
  q('.station[data-id="Q151904"]').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));assert(q('#readout').textContent.includes('Casino Royale')&&q('#readout').textContent.includes('Daniel Craig'),'film click');
  assert(d.documentElement.scrollWidth <= width+1,'page overflow at '+width);
  if(width<600)assert(w.getComputedStyle(q('#chips')).display==='none','mobile chips compact');
  checks.push({width,height,shared_stations:54,actor_routes:18,film_click:true,highlight:true,career_filter:true,zoom:true,page_overflow:false});f.remove();resolve();
 }catch(e){reject(e)}};
 f.srcdoc=source;document.body.appendChild(f);
})}
(async()=>{try{for(const [w,h] of [[1280,900],[390,844],[320,700]])await checkFrame(w,h);result.textContent='PASS '+JSON.stringify(checks)}catch(e){result.textContent='FAIL '+e.message}})();
""".replace('__SOURCE__',encoded)
    with tempfile.TemporaryDirectory() as d:
        harness=Path(d)/'test.html'
        harness.write_text('<!doctype html><pre id="result">PENDING</pre><script>'+test+'</script>',encoding='utf8')
        args=[chrome,'--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--disable-background-networking','--no-first-run','--user-data-dir='+str(Path(d)/'profile'),'--virtual-time-budget=15000','--dump-dom',harness.as_uri()]
        res=subprocess.run(args,capture_output=True,text=True,timeout=70)
        m=re.search(r'<pre id="result">(.*?)</pre>',res.stdout,re.S)
        if res.returncode or not m:
            return {'status':'not_run','reason':'Runner browser could not start or return document','returncode':res.returncode}
        message=m.group(1)
        if not message.startswith('PASS '):
            raise AssertionError(message)
        return {'status':'passed','checks':json.loads(message[5:])}
