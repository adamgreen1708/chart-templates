from pathlib import Path
import hashlib, subprocess, sys, zlib
import numpy as np
from PIL import Image
p=Path(__file__).resolve().parent
subprocess.run([sys.executable,str(p/'render_sunshine_v18.py')],check=True)
a=p/'sunshine_v18.png'
assert hashlib.sha256(a.read_bytes()).hexdigest()=='65f62e511278b4882c727a7c35d6609c7710b6ad189e6cdde0efefa3ac3a7b26'
v=np.asarray(Image.open(a).convert('RGB'))
delta=np.frombuffer(zlib.decompress((p/'v20_xor.zlib').read_bytes()),dtype=np.uint8).reshape(v.shape)
rgb=np.bitwise_xor(v,delta)
assert hashlib.sha256(rgb.tobytes()).hexdigest()=='791518115ae0cc90be575a8d43f975c4a221912f818f9c40d46d570d6534fc94'
out=p/'sunshine_v20_reconstructed.png'
Image.fromarray(rgb).save(out)
print('Exact approved RGB verified. PNG byte identity:',hashlib.sha256(out.read_bytes()).hexdigest()=='5e6f88823fa0a6b1b7334c3aab5a858e22df33030d59d19099cd54957677d971')
