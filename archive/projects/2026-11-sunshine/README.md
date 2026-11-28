# Sunshine — Exhibit 004 (publication review)

## Data and design
The approved visual design V20 uses 1,402 months from January 1910 through October 2026. Twelve decade columns; 116 complete annual signatures and one open partial-year signature. Reference: fixed 1991–2020 monthly normals. All 1,402 observations independently matched the official Met Office regional series updated 1 November 2026 (see official_reconciliation_verified.json and source reconciliation run 46190868286). Recent observations remain subject to revision. Annual totals sum published monthly hours.

User approved the visual design, 20-second camera brief, interactive V3 including mobile controls, and both articles (with the title-change paragraph removed). No publication before final approval.

## Approved media and exact label-only revision
The original V20 artwork is preserved as artwork_v20_approved.png (SHA-256 5e6f88823fa0a6b1b7334c3aab5a858e22df33030d59d19099cd54957677d971; original Git blob 7e223eec3d76994115cbf0f7b273bf00b5ff7b88). This is the exact approved original, transferred in verified binary parts and assembled in GitHub Actions run 46188895073. The V18 renderer and lossless XOR patch remain an independent recovery route for its pixels.

The final catalogue number is 004. renumber_artwork.py applies the archived sparse patch to change exactly 632 pixels across the two numbering labels. Zero pixels outside these label regions changed. It checks the original file hash and the approved revised RGB hash. The release PNG and gallery film were generated in GitHub Actions run 46193872415. The latter also corrects the simulated gallery wall plaque. The actual camera path, data marks and composition are unchanged.

Release files: site/assets/gallery/sunshine/{artwork.png,gallery.jpg,walkthrough.mp4}. ASSETS.sha256 is the release manifest checked by the existing site build; CI_ASSETS.sha256 records the same verified media. V20_ASSETS.sha256 is a historical manifest for the original 002 media, not the release paths' current checksums. APPROVED_INPUTS.sha256, local_walkthrough_qa.json and sunshine_v20_validation.json preserve earlier provenance. See renumber_qa.json and walkthrough_qa.json for final render evidence.

## Reproduce the media
From repository root:
```sh
P=archive/projects/2026-11-sunshine
python "$P/renumber_artwork.py" "$P/artwork_v20_approved.png" "$P/artwork.png"
python "$P/render_walkthrough.py" "$P/artwork.png"
```
Requires Pillow, NumPy, SciPy, OpenCV and FFmpeg/ffprobe. The original render CI used Python 3.12, NumPy 2.3.5, SciPy 1.17.0 and opencv-python-headless 4.13.0.92. Encoder versions can produce different MP4 bytes. Re-encoding is not a reason to overwrite an approved release without visual and technical QA.

The film is 600 frames, 30fps, 1600×900, silent H.264, continuous periodic Hermite camera motion. No identical consecutive source frames; loop position and velocity match. The initial release used a procedural charcoal gallery. The white-gallery revision uses the original Interwoven backdrop (white walls, timber floor, bench and track lights), adapting the mounting area to Sunshine's taller canvas without modifying its artwork pixels. The continuous 20-second camera path is adapted to the new mount.

## Explorer and site
The approved V3 explorer uses the exact artwork as navigation, reconstructing detailed geometry with browser glass effects. See mobile_v3_qa.json and explorer_qa.json for local desktop and simulated mobile tests. Native iPhone review by the user approved the revised controls. The gallery and both editorial articles are in the PR; final hosted-site verification follows publication. Temporary branch-only render and source workflows have been removed to avoid interfering with the normal publishing workflow.

## Shared gallery environment revision

`render_white_gallery.py` reads the approved release artwork and the checksum-verified Interwoven backdrop, and generates the replacement cover and 20-second film. Run `python archive/projects/2026-11-sunshine/render_white_gallery.py` from the repository root. The artwork is not overwritten. The revision was verified in Actions run 46195160657; the current ASSETS.sha256 and walkthrough_qa.json identify the revised media. The earlier dark-gallery renderer is retained for provenance. No data, explorer or editorial narrative changes were made; image alternative text was updated to match the new setting. Temporary branch-only workflow removed before publication.
