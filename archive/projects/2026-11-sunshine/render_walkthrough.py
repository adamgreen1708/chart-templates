from pathlib import Path
import sys,hashlib,subprocess,json
import numpy as np,cv2
from scipy.interpolate import CubicHermiteSpline
P=Path(__file__).resolve().parent
artpath=Path(sys.argv[1]) if len(sys.argv)>1 else P/'artwork.png'
revision=json.loads((P/'renumber_qa.json').read_text())
expected=revision['release_sha256']
assert hashlib.sha256(artpath.read_bytes()).hexdigest()==expected,'Approved artwork differs'
art=cv2.imread(str(artpath));assert art.shape==(4000,7200,3)
assert hashlib.sha256(cv2.cvtColor(art,cv2.COLOR_BGR2RGB).tobytes()).hexdigest()=='8dbafb41cc8903c612f301de8b660ea50d40f619e80a428fa4e9f31dedfced6c'
cv2.setNumThreads(2)
WW,HH=10240,6400; X,Y=1520,650
# Charcoal gallery with soft warm light pools and polished concrete floor.
y,x=np.mgrid[:HH//4,:WW//4].astype(np.float32)*4
v=24+12*np.exp(-((y-2500)/2800)**2)
for cx in [2200,5120,8040]:v+=23*np.exp(-((x-cx)/1100)**2-((y-650)/1450)**2)
floor=25+9*(y-5000)/1400
for cx in [2200,5120,8040]:floor+=10*np.exp(-((x-cx)/1300)**2-((y-5100)/950)**2)
v=np.where(y>=5000,floor,v)
bg=np.stack([v*.96,v,v*1.06],axis=2).clip(0,255).astype('uint8')
scene=cv2.resize(bg,(WW,HH),interpolation=cv2.INTER_LINEAR)
cv2.rectangle(scene,(0,0),(WW,230),(14,15,18),-1)
for cx in [2200,5120,8040]:
 cv2.rectangle(scene,(cx-90,60),(cx+90,152),(10,11,13),-1);cv2.ellipse(scene,(cx,152),(55,10),0,0,360,(130,190,225),-1)
cv2.line(scene,(0,5000),(WW,5000),(61,59,55),7)
for px in range(-9000,20000,2000):cv2.line(scene,(5120+int((px-5120)*.17),5001),(px,HH),(28,28,28),3)
for py in (5340,5750,6250):cv2.line(scene,(0,py),(WW,py),(28,28,28),3)
cv2.rectangle(scene,(X-65,Y-32),(X+7265,Y+4100),(15,16,18),-1)
cv2.rectangle(scene,(X-35,Y-35),(X+7235,Y+4035),(52,47,40),-1)
cv2.rectangle(scene,(X-18,Y-18),(X+7218,Y+4018),(10,11,13),-1)
scene[Y:Y+4000,X:X+7200]=art
assert np.array_equal(scene[Y:Y+4000,X:X+7200],art)
cv2.rectangle(scene,(8950,2200),(9650,2540),(51,50,47),-1)
for i,s in enumerate(['SUNSHINE','EXHIBIT 004','EAST ANGLIA / 1910-2026']):cv2.putText(scene,s,(9000,2280+i*80),cv2.FONT_HERSHEY_SIMPLEX,1.2 if i==0 else .8,(180,185,190),2,cv2.LINE_AA)
cv2.ellipse(scene,(5120,6050),(1450,120),0,0,360,(19,19,20),-1)
for px in (3970,6170):cv2.rectangle(scene,(px,5660),(px+105,6150),(13,13,14),-1)
cv2.fillConvexPoly(scene,np.array([[3800,5630],[6440,5630],[6650,5830],[3590,5830]],np.int32),(48,43,40));cv2.rectangle(scene,(3590,5830),(6650,5920),(18,18,19),-1)
T=20; times=[0,3,6,9.5,13,16,20]
poses=[[5120,3200,10100,0],[2800,2540,5200,.035],[2830,2400,3000,.015],[4550,2600,3150,.005],[6350,2800,3100,-.01],[7970,2600,3050,-.02],[5120,3200,10100,0]]
vel=[[-250,-50,-50,.005],[-360,-70,-1200,0],[440,35,0,-.006],[520,50,0,-.003],[540,-15,0,-.004],[240,-20,250,0],[-250,-50,-50,.005]]
spline=CubicHermiteSpline(times,poses,vel,axis=0)
assert np.allclose(spline(0),spline(T)) and np.allclose(spline(0,1),spline(T,1))
assert np.min(np.linalg.norm(spline(np.linspace(0,T,2001),1)[:,:3],axis=1))>1
W,H=1600,900; corners=np.float32([[0,0],[W-1,0],[W-1,H-1],[0,H-1]])
def frame(t):
 cx,cy,fw,sk=spline(t%T);fh=fw*H/W;hl=fh*(1-sk);hr=fh*(1+sk)
 q=np.float32([[cx-fw/2,cy-hl/2],[cx+fw/2,cy-hr/2],[cx+fw/2,cy+hr/2],[cx-fw/2,cy+hl/2]])
 return cv2.warpPerspective(scene,cv2.getPerspectiveTransform(q,corners),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
assert np.array_equal(frame(0),frame(T))
cv2.imwrite(str(P/'gallery.jpg'),frame(0),[cv2.IMWRITE_JPEG_QUALITY,94])
thumbs=[cv2.resize(frame(t),(480,270),interpolation=cv2.INTER_AREA) for t in (0,3,6,9,12,15,18,19.5)]
cv2.imwrite(str(P/'walkthrough_contact.jpg'),np.vstack([np.hstack(thumbs[:4]),np.hstack(thumbs[4:])]))
path=P/'walkthrough.mp4';proc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1600x900','-r','30','-i','-','-an','-c:v','libx264','-threads','4','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)
last=None;duplicates=0
for i in range(600):
 fr=frame(i/30)
 if last is not None:duplicates+=int(np.array_equal(last,fr))
 last=fr;proc.stdin.write(fr.tobytes())
proc.stdin.close();assert proc.wait()==0 and duplicates==0
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_name,width,height,r_frame_rate,nb_read_frames:format=duration','-of','json',str(path)]))
assert len(probe['streams'])==1
v=probe['streams'][0];assert (v['codec_name'],v['width'],v['height'],v['r_frame_rate'],v['nb_read_frames'])==('h264',1600,900,'30/1','600') and float(probe['format']['duration'])==20
report={'artwork_sha256':expected,'video_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'probe':probe,'identical_adjacent_source_frames':duplicates,'periodic_position_and_velocity':True,'exact_artwork_pixels':True,'gallery':'Procedural charcoal gallery inspired by Interwoven; not its exact backdrop.'}
(P/'walkthrough_qa.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
