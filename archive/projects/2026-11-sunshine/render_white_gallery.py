"""Render Sunshine in the original Interwoven gallery. Never modify the approved artwork."""
from pathlib import Path
import hashlib, json, subprocess, sys
import cv2
import numpy as np
from scipy.interpolate import CubicHermiteSpline

P=Path(__file__).resolve().parent
ROOT=P.parents[2]
MEDIA=ROOT/'site/assets/gallery/sunshine'
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else P/'white_gallery_review'
OUT.mkdir(parents=True,exist_ok=True)
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
artpath=MEDIA/'artwork.png'
expected='0ea07fb524b57c2fbf32c5cb25cdda10b2e125988cd26ccab873edea99fdac75'
assert digest(artpath)==expected
art=cv2.imread(str(artpath));assert art.shape==(4000,7200,3)
back=P.parent/'2026-11-interwoven/gallery-backdrop-recovery.webp'
assert digest(back)=='39536b721e7e4843a3681f93933cf7f57c29ce9c0be7c15da284aa1090e4d690'
cv2.setNumThreads(2)
bg=cv2.imread(str(back));assert bg.shape[:2]==(360,640)
# Restore the white wall underneath the original panoramic mount.
# The original ceiling, tracks, lights, bench and timber floor are retained.
# Feather the replacement over the old mount and its shadow using the
# actual clean wall strips immediately above and below.
f=bg.astype(np.float32)
top=f[98:104].mean(axis=0);bottom=f[255:261].mean(axis=0)
top=cv2.GaussianBlur(top[None],(21,1),0)[0];bottom=cv2.GaussianBlur(bottom[None],(21,1),0)[0]
yy,xx=np.mgrid[:360,:640]
t=np.clip((yy-102)/155,0,1)[...,None]
wall=top[None]*(1-t)+bottom[None]*t
mx=np.minimum(np.clip((xx-66)/7,0,1),np.clip((574-xx)/7,0,1))
my=np.minimum(np.clip((yy-99)/7,0,1),np.clip((255-yy)/6,0,1))
alpha=(mx*my)[...,None]
bg=np.rint(f*(1-alpha)+wall*alpha).clip(0,255).astype(np.uint8)
# Exact 9:5 canvas, without stretching, tone changes or clipping.
# Its taller proportions require a narrower wall mount than Interwoven.
# One base-space pixel = 20 scene pixels; 360x200 mount = 7200x4000.
S=20;WALLW,WALLH=640*S,360*S;X,Y=140*S,70*S
scene=cv2.resize(bg,(WALLW,WALLH),interpolation=cv2.INTER_CUBIC)
# Local soft drop shadow and narrow black mount, behind the approved pixels.
pad=20*S
x0,x1=X-pad,X+7200+pad;y0,y1=Y-pad,Y+4000+pad
yy2,xx2=np.mgrid[y0:y1,x0:x1].astype(np.float32)/S
dx=np.maximum(np.maximum(140-xx2,xx2-500),0)
dy=np.maximum(np.maximum(71-yy2,yy2-271),0)
a=.29*np.exp(-.5*((dx/2.1)**2+(dy/2.3)**2))
region=scene[y0:y1,x0:x1]
region[:]=np.rint(region*(1-a[...,None])).astype(np.uint8)
cv2.rectangle(scene,(X-25,Y-25),(X+7224,Y+4024),(26,26,26),-1)
scene[Y:Y+4000,X:X+7200]=art
assert np.array_equal(scene[Y:Y+4000,X:X+7200],art)
# Gallery camera: approach the key, travel across the decades,
# then pull back to the original view; periodic position and velocity.
T=20;times=[0,3,6,9.5,13,16,20]
poses=[[320,180,640,0],[235,157,390,.024],[188,162,150,.012],[278,166,151,.005],[369,167,153,-.01],[460,163,155,-.014],[320,180,640,0]]
vel=[[-10,-2,-3,.002],[-12,-3,-87,0],[19,1,0,-.002],[26,1,0,-.003],[27,-1,0,-.003],[10,-1,12,0],[-10,-2,-3,.002]]
spline=CubicHermiteSpline(times,poses,vel,axis=0)
assert np.allclose(spline(0),spline(T)) and np.allclose(spline(0,1),spline(T,1))
assert np.min(np.linalg.norm(spline(np.linspace(0,T,2001),1)[:,:3],axis=1))>.1
W,H=1600,900;corners=np.float32([[0,0],[W-1,0],[W-1,H-1],[0,H-1]])
def frame(t):
    cx,cy,fw,sk=spline(t%T);fh=fw*H/W;hl=fh*(1-sk);hr=fh*(1+sk)
    q=np.float32([[cx-fw/2,cy-hl/2],[cx+fw/2,cy-hr/2],[cx+fw/2,cy+hr/2],[cx-fw/2,cy+hl/2]])
    return cv2.warpPerspective(scene,cv2.getPerspectiveTransform(q*S,corners),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
assert np.array_equal(frame(0),frame(T))
assert cv2.imwrite(str(OUT/'gallery.jpg'),frame(0),[cv2.IMWRITE_JPEG_QUALITY,94])
thumbs=[cv2.resize(frame(t),(480,270),interpolation=cv2.INTER_AREA) for t in (0,3,6,9,12,15,18,19.5)]
assert cv2.imwrite(str(OUT/'walkthrough_contact.jpg'),np.vstack([np.hstack(thumbs[:4]),np.hstack(thumbs[4:])]))
path=OUT/'walkthrough.mp4'
proc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1600x900','-r','30','-i','-','-an','-c:v','libx264','-threads','4','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)
last=None;duplicates=0
for i in range(600):
    fr=frame(i/30)
    if last is not None:duplicates+=int(np.array_equal(last,fr))
    last=fr;proc.stdin.write(fr.tobytes())
proc.stdin.close();assert proc.wait()==0 and duplicates==0
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_name,width,height,r_frame_rate,nb_read_frames:format=duration','-of','json',str(path)]))
assert len(probe['streams'])==1
v=probe['streams'][0];assert (v['codec_name'],v['width'],v['height'],v['r_frame_rate'],v['nb_read_frames'])==('h264',1600,900,'30/1','600') and float(probe['format']['duration'])==20
assert digest(artpath)==expected
report={'artwork_sha256':expected,'backdrop_sha256':digest(back),'video_sha256':digest(path),'gallery_sha256':digest(OUT/'gallery.jpg'),'probe':probe,'identical_adjacent_source_frames':duplicates,'periodic_position_and_velocity':True,'exact_artwork_pixels':True,'gallery':'Original Interwoven gallery backdrop; mount adapted to Sunshine aspect ratio. White walls, timber floor, bench and track lights retained.'}
(OUT/'walkthrough_qa.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
