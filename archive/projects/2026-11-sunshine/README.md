# Sunshine — V20 gallery production (REVIEW ONLY)

The approved V20 artwork is 7200 × 4000, with 1,402 months from January 1910 through October 2026. Twelve decade columns, 116 complete annual signatures and one open partial-year signature. Reference: 1991–2020 monthly climate normals. Source reconciliation remains outstanding; Aug–Oct 2026 provisional. See sunshine_v20_validation.json. Do not publish or merge until source reconciliation, catalogue numbering and visual/browser QA are complete. The artwork says Exhibit 002, which clashes with the existing gallery index (002 and 003 already in use). Do not renumber the approved artwork silently.

## Exact media handoff
The locally approved artwork is split into twelve ordered raw binary parts solely to avoid connector payload failures. Assemble and verify APPROVED_INPUTS.sha256 before using it. Do not substitute an AI reconstruction or change approved pixels. Expected original PNG Git blob: 7e223eec3d76994115cbf0f7b273bf00b5ff7b88. RGB SHA-256: 791518115ae0cc90be575a8d43f975c4a221912f818f9c40d46d570d6534fc94.

The archived V18 renderer, original working CSV and lossless XOR patch provide an independent recovery route for V20. The patch was derived from the exact V18 and approved V20 pixels, not new data. V18 PNG SHA-256: 65f62e511278b4882c727a7c35d6609c7710b6ad189e6cdde0efefa3ac3a7b26. Use original PNG bytes from the assembled parts as the release artwork. Never replace it with a recovery render unless exact identity has been verified.

## Film
render_walkthrough.py uses the exact approved PNG and a procedural charcoal gallery inspired by Interwoven. It checks the source artwork SHA, pastes exact pixels before camera transformation, uses a continuous periodic Hermite camera path, and exports 600 frames at 30 fps, 1600×900, silent H.264 MP4. No duplicated adjacent source frames. Local reference film checksum 716df258880275757b1b35e4b4c1692bcde1b63bf3e495470bf7f00ca13d2006; a GitHub re-encode may differ in bytes due to encoder version. Keep both local and CI manifests separate. Approve the GitHub film visually before release.

One-time branch-specific workflow verifies input checksums, assembles PNG, renders and probes video, uploads all QA assets as an Actions artifact and commits only verified media to this review branch. No main changes or Pages deployment. The workflow must be removed before merge. Interactive edition, gallery page and Behind the Build remain separate review deliverables.
