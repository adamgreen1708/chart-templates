# British Rock Underground — exploratory map

Review-only preview, 23 December 2026; not a site package.

## Story discovery
- **Selected**: nine musicians’ careers meet at bands. John Mayall's Bluesbreakers is the central interchange within this *curated* set, with six named musician routes; three carry on to Fleetwood Mac. This exposes actual membership relationships, not counts of albums or influence.
- Reject: ranking greatest bands by degree, as this curated network can't support a population ranking.
- Reject: plotting years as equal-distance stops or asserting collaboration, as the pilot does not encode tenure overlap or complete careers.
- Single schematic earns its space; no decorative second/third charts. Keep it small so Adam can judge artist familiarity and transfer the design to film or football.

## Data
`data/memberships.csv`: one row per selected musician/band, sequence is chosen career order, verified from publicly available artist biographies and Rock Hall participants/archives. 21 memberships; 9 musicians; 9 bands. Sources per row plus https://www.johnmayall.com/single-post/third-volume-of-the-live-in-1967-series-coming-from-john-mayall and https://rockhall.com/inductees/traffic/ and https://rockhall.com/inductees/eric-clapton/ . Dates/tenure not encoded: membership in the same band is not evidence of playing together or overlap. Only first selected membership of each artist/band is displayed; not full discographies. No ranking claim beyond selected routes.

## Design and QA
Specialist `relationship_tube` registered in shared CHART_CONFIG pipeline. Colour = musician, station = band, ring denotes a shared band, smaller ring a one-route band. Shared edges parallel and octilinear. No metric distance or actual London transport branding. Registry addition is isolated and backward-compatible. Verify structural geometry and sources, then GitHub Actions only renders 1600×1600, 390px and 320px exact resizes. Check text collisions, contrast, station readability and clear shared segments before inviting review. No site asset mapping and no publish.
