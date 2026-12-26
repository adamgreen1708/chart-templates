"""Simulated gallery camera for the approved Bond Underground artwork.

Reuses the original Interwoven gallery backdrop; the underlying data image is
pasted at native resolution, unmodified. Run with repo paths or --art/--backdrop.
Requires Pillow, numpy, scipy, ffmpeg and ffprobe.
"""
from pathlib import Path
import argparse, hashlib, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.interpolate import CubicHermiteSpline

p=argparse.ArgumentParser()
p.add_argument('--art',type=Path,required=True)
p.add_argument('--backdrop',type=Path,required=True)
p.add_argument('--out',type=Path,required=True)
p.add_argument('--preview-only',action='store_true')
args=p.parse_args()
args.out.mkdir(parents=True,exist_ok=True)
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
expected='75782a265f59cf10310d265a31810cb0b4e27f1014aa690f457f8c7a27e7c1c1'
back_sha='39536b721e7e4843a3681f93933cf7f57c29ce9c0be7c15da284aa1090e4d690'
assert digest(args.art)==expected and digest(args.backdrop)==back_sha
art=Image.open(args.art).convert('RGB')
assert art.size==(5808,4102)
bg=Image.open(args.backdrop).convert('RGB')
assert bg.size==(640,360)
# Same clean-wall restoration as the Sunshine exhibit, keeping the original
# ceiling, spotlights, bench, warm wood and surrounding gallery architecture.
f=np.array(bg,dtype=np.float32)
top=f[98:104].mean(axis=0); bottom=f[255:261].mean(axis=0)
def blur_strip(x):
    return np.asarray(Image.fromarray(np.rint(x).clip(0,255).astype('uint8')[None]).filter(ImageFilter.GaussianBlur(4))).astype(np.float32)[0]
top=blur_strip(top); bottom=blur_strip(bottom)
yy,xx=np.mgrid[:360,:640]
t=np.clip((yy-102)/155,0,1)[...,None]
wall=top[None]*(1-t)+bottom[None]*t
mx=np.minimum(np.clip((xx-66)/7,0,1),np.clip((574-xx)/7,0,1))
my=np.minimum(np.clip((yy-99)/7,0,1),np.clip((255-yy)/6,0,1))
alpha=(mx*my)[...,None]
clean=Image.fromarray(np.rint(f*(1-alpha)+wall*alpha).clip(0,255).astype('uint8'))
# Narrow black frame around the exact image, adapted to A-series landscape.
S=20; W,H=640*S,360*S; X=(W-art.width)//2; Y=66*S
scene=clean.resize((W,H),Image.Resampling.BICUBIC)
pad=18*S; x0=X-pad; x1=X+art.width+pad; y0=Y-pad; y1=Y+art.height+pad
shadow=Image.new('L',(x1-x0,y1-y0),0)
sd=ImageDraw.Draw(shadow)
sd.rectangle((pad-26,pad-14,pad+art.width+25,pad+art.height+40),fill=93)
shadow=shadow.filter(ImageFilter.GaussianBlur(35))
region=scene.crop((x0,y0,x1,y1))
region=Image.composite(Image.new('RGB',region.size,(5,5,5)),region,shadow)
scene.paste(region,(x0,y0))
draw=ImageDraw.Draw(scene)
draw.rectangle((X-24,Y-24,X+art.width+23,Y+art.height+23),fill=(29,29,30))
draw.rectangle((X-13,Y-13,X+art.width+12,Y+art.height+12),fill=(52,50,49))
scene.paste(art,(X,Y))
assert scene.crop((X,Y,X+art.width,Y+art.height)).tobytes()==art.tobytes()
# A 24-second continuous loop. Approach the left-hand title / classic era,
# trace along top band and right bend, sweep middle band back left, then
# follow the lower band to the later films and key; pull out to the gallery.
T=24; times=[0,3,6,9,12,15,18,21,24]
poses=np.array([[320,180,628,0],[253,136,340,.020],[232,116,132,.012],
                [355,118,132,-.004],[420,157,136,-.014],[302,175,137,.004],
                [229,216,136,.012],[374,235,152,-.012],[320,180,628,0]],float)
vel=np.array([[-5,-1,-4,.001],[-18,-10,-77,0],[24,1,0,-.005],
              [29,4,0,-.004],[-9,11,0,0],[-30,9,0,.003],
              [22,10,0,-.002],[24,-2,12,0],[-5,-1,-4,.001]],float)
curve=CubicHermiteSpline(times,poses,vel,axis=0)
assert np.allclose(curve(0),curve(T)) and np.allclose(curve(0,1),curve(T,1))
OW,OH=1600,900
dst=np.array([[0,0],[OW-1,0],[OW-1,OH-1],[0,OH-1]],float)
def camera(t):
    cx,cy,fw,sk=curve(t%T); fh=fw*OH/OW;hl=fh*(1-sk);hr=fh*(1+sk)
    q=np.array([[cx-fw/2,cy-hl/2],[cx+fw/2,cy-hr/2],[cx+fw/2,cy+hr/2],[cx-fw/2,cy+hl/2]])*S
    # Pillow wants output -> input homography.
    A=[];b=[]
    for (x,y),(u,v) in zip(dst,q):
        A.append([x,y,1,0,0,0,-u*x,-u*y]);b.append(u)
        A.append([0,0,0,x,y,1,-v*x,-v*y]);b.append(v)
    return q,np.linalg.solve(np.asarray(A),np.asarray(b))
# A Lanczos scene pyramid avoids aliasing thin labels in the wide gallery
# shot. Blend neighbouring sampling levels continuously during the zoom.
pyramid=[scene]+[scene.resize((W//2**i,H//2**i),Image.Resampling.LANCZOS) for i in (1,2,3)]
def frame(t):
    q,a=camera(t)
    footprint=curve(t%T)[2]*S/OW
    lod=float(np.clip(np.log2(footprint),0,3))
    i=int(lod); j=min(3,i+1)
    def sample(level):
        b=a.copy(); b[:6]/=2**level
        return pyramid[level].transform((OW,OH),Image.Transform.PERSPECTIVE,b,Image.Resampling.BICUBIC,fillcolor=(210,200,192))
    lo=sample(i)
    return lo if i==j else Image.blend(lo,sample(j),lod-i)
# A slightly smaller wide shot prevents artificial edges in the gallery.
for t in np.linspace(0,T,1001):
    q,_=camera(t)
    assert q[:,0].min()>=0 and q[:,0].max()<W and q[:,1].min()>=0 and q[:,1].max()<H,(t,q)
assert frame(0).tobytes()==frame(T).tobytes()
frame(0).save(args.out/'gallery.jpg',quality=94,subsampling=0)
thumb=Image.new('RGB',(480*4,270*2))
for i,t in enumerate([0,3,6,9,12,15,18,21]):
    thumb.paste(frame(t).resize((480,270),Image.Resampling.LANCZOS),((i%4)*480,(i//4)*270))
thumb.save(args.out/'walkthrough_contact.jpg',quality=93)
if args.preview_only: raise SystemExit(0)
path=args.out/'walkthrough.mp4'
proc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1600x900','-r','30','-i','-','-an','-c:v','libx264','-threads','4','-preset','fast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)
last=None;dupes=0
for i in range(T*30):
    raw=frame(i/30).tobytes()
    if last==raw:dupes+=1
    last=raw;proc.stdin.write(raw)
proc.stdin.close()
assert proc.wait()==0 and dupes==0
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_name,width,height,r_frame_rate,nb_read_frames:format=duration','-of','json',str(path)]))
assert len(probe['streams'])==1
v=probe['streams'][0]
assert (v['codec_name'],v['width'],v['height'],v['r_frame_rate'],v['nb_read_frames'])==('h264',1600,900,'30/1',str(T*30))
assert float(probe['format']['duration'])==T and digest(args.art)==expected
report={'artwork_sha256':expected,'backdrop_sha256':back_sha,'video_sha256':digest(path),'gallery_sha256':digest(args.out/'gallery.jpg'),'probe':probe,'identical_adjacent_source_frames':dupes,'periodic_position_and_velocity':True,'exact_artwork_pixels_before_camera_sampling':True,'gallery':'Original Interwoven white-wall/oak-floor gallery with mount adapted to the exact Bond print aspect ratio; simulated camera; no audio.'}
(args.out/'walkthrough_qa.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
