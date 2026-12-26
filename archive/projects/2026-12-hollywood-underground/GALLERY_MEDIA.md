# Exhibit 005 gallery walkthrough

The same virtual Interwoven/Sunshine white-wall gallery backdrop is used, with camera motion and a narrow black frame adapted to the Bond artwork. The existing approved 5,808 × 4,102 PNG is placed at native resolution and verified pixel-for-pixel before camera sampling. No data, chart geometry, palette, labels or print downloads are changed. No audio.

Reproduce the 24-second, 1600 × 900 30 fps master with `render_bond_gallery.py --art site/assets/gallery/bond-underground/artwork.png --backdrop archive/projects/2026-11-interwoven/gallery-backdrop-recovery.webp --out <review-directory>`. Use the gallery.jpg as the card and video poster. For the mobile-friendly release, two-pass encode the master at 1500 kbps:

```sh
ffmpeg -y -i walkthrough.mp4 -an -c:v libx264 -preset fast -b:v 1500k -pass 1 -passlogfile bond_walk_pass -pix_fmt yuv420p -threads 4 -f mp4 /dev/null
ffmpeg -y -i walkthrough.mp4 -an -c:v libx264 -preset fast -b:v 1500k -pass 2 -passlogfile bond_walk_pass -pix_fmt yuv420p -threads 4 -movflags +faststart bond_underground_gallery_walkthrough.mp4
```

The approved PNG/PDF and release still/video are pinned in ASSETS.sha256. The gallery video is a simulated walkthrough, not a filmed physical installation.
