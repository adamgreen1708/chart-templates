# Exhibit 005 gallery walkthrough

The same virtual Interwoven/Sunshine white-wall gallery backdrop is used, with camera motion and a narrow black frame adapted to the Bond artwork. The existing approved 5,808 × 4,102 PNG is placed at native resolution and verified pixel-for-pixel before camera sampling. No data, chart geometry, palette, labels or print downloads are changed. No audio.

Reproduce the 24-second, 1600 × 900 30 fps master with `render_bond_gallery.py --art site/assets/gallery/bond-underground/artwork.png --backdrop archive/projects/2026-11-interwoven/gallery-backdrop-recovery.webp --out <review-directory>`. Use the gallery.jpg as the card and video poster. For the mobile-friendly release, two-pass encode the master at 1500 kbps:

```sh
ffmpeg -y -i walkthrough.mp4 -an -c:v libx264 -preset fast -b:v 1500k -pass 1 -passlogfile bond_walk_pass -pix_fmt yuv420p -threads 4 -f mp4 /dev/null
ffmpeg -y -i walkthrough.mp4 -an -c:v libx264 -preset fast -b:v 1500k -pass 2 -passlogfile bond_walk_pass -pix_fmt yuv420p -threads 4 -movflags +faststart bond_underground_gallery_walkthrough.mp4
```

The approved PNG/PDF and release still/video are pinned in ASSETS.sha256. The gallery video is a simulated walkthrough, not a filmed physical installation.

## Smoother walkthrough revision (review)

The first mobile encode was 30 fps at about 1.51 Mbps. Adam reported judder and soft lettering during camera movement. The new master uses native 60 fps (1,560 independently rendered frames, not interpolated duplicates), a 26-second C2-periodic camera path with logarithmic field of view, and a wider close-up. Estimated centre screen pan falls from 95th percentile 20.99 px/frame to 10.33 px/frame. Constant frame timestamps, full decode and zero adjacent identical decoded frames are verified; device playback may vary. The higher-quality H.264 stream is about 5.24 Mbps, 1600×900, yuv420p, level 4.2, faststart, silent. The exact source print and gallery still are unchanged.

Reproduce with `render_bond_gallery_60fps.py --art site/assets/gallery/bond-underground/artwork.png --backdrop archive/projects/2026-11-interwoven/gallery-backdrop-recovery.webp --out <review-directory>` (Pillow, NumPy, SciPy, opencv-python-headless, FFmpeg/FFprobe). This script produces the 60 fps release directly; do not apply the old 1500 kbps compression. The new versioned media filename avoids stale cached first-cut playback; old direct video links remain valid.
