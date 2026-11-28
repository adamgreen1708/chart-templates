"""Apply the approved label-only revision without any font or renderer dependency."""
from pathlib import Path
import base64, hashlib, json, struct, sys, zlib
from PIL import Image
import numpy as np

P=Path(__file__).resolve().parent
src,dst=map(Path,sys.argv[1:3])
assert src.resolve()!=dst.resolve()
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
original='5e6f88823fa0a6b1b7334c3aab5a858e22df33030d59d19099cd54957677d971'
assert digest(src)==original, 'Original approved V20 file changed'
im=Image.open(src).convert('RGB')
assert im.size==(7200,4000)
before=np.asarray(im).copy()
after=before.copy()
records=list(struct.iter_unpack('<HHBBB',zlib.decompress(base64.b64decode((P/'numbering_patch.b64').read_text().strip()))))
assert len(records)==632
assert len({(x,y) for x,y,*_ in records})==632
for x,y,r,g,b in records:
    assert (6400<=x<7060 and 70<=y<140) or (140<=x<800 and 3880<=y<3940)
    after[y,x]=[r,g,b]
diff=np.any(before!=after,axis=2)
assert diff.sum()==632
rgb=hashlib.sha256(after.tobytes()).hexdigest()
assert rgb=='8dbafb41cc8903c612f301de8b660ea50d40f619e80a428fa4e9f31dedfced6c'
Image.fromarray(after).save(dst)
assert np.array_equal(np.asarray(Image.open(dst)),after)
report={'original_sha256':original,'release_sha256':digest(dst),'release_rgb_sha256':rgb,'changed_pixels':632,'outside_label_pixels_changed':0,'label_changes':['EXHIBIT 002 → EXHIBIT 004','GALLERY 002 → GALLERY 004'],'dimensions':[7200,4000]}
(P/'renumber_qa.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
