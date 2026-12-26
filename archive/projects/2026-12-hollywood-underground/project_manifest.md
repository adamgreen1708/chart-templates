# The Bond Underground — career-wide exploratory map

**Review only, 24 December 2026.** No site asset mapping, public publication or main-branch change.

## Story and cohort
Every route must be a credited actor in at least one **already released Eon-produced James Bond film**. The 18-actor cohort is selected, not the entire Bond cast: six Bond actors plus familiar recurring cast and villains. Adam clarified the rule, so Michael Caine and Robert Pattinson are removed entirely from the data and route list; replaced with Sean Bean (GoldenEye) and Ben Whishaw (Spectre). Every actor row records one proven qualifying film and primary/catalogue cast source; build preflight requires that the qualifying shared station actually contains the actor. Future casting announcements do not qualify. All career feature-film credits may connect the routes, not just Bond films. The connections follow the source snapshot, not a hand-picked film subset. 

## Data
Wikidata P161 cast-membership query across fixed 18 person IDs, 24 December 2026 (CC0, https://www.wikidata.org/wiki/Wikidata:Licensing). The source contains 1,111 actor-film records, 971 dated, feature-type candidates after known exclusions; 54 corroborated shared feature-film stations with 147 actor-film credits. All 18 routes connected. Solo credits and source coverage remain provisional; not a definitive complete filmography. Original theatrical credited appearances where known; no archive-only/extended-edition-only or uncredited roles. Thus Sean Bean and Christopher Lee connect in Fellowship of the Ring, not The Two Towers or Return of the King under this rule. Archive/extended edition exclusions in review records. The free IMDb principal subset was only tested privately and omitted verified pilot credits; no IMDb dataset republished. TMDB fuller filmographies need access and further coverage review.
- data/actor_cohort.csv: fixed cohort and proof of Bond eligibility, unique route colours and codes.
- data/career_credit_candidates.csv: all source-listed records, including excluded or out-of-scope and solo candidate credits.
- data/interchange_review.csv: proof from source and pinned cast listings, extra primary/catalogue links as available.
- data/shared_film_stations.csv: all corroborated eligible shared stations in snapshot; not selected for visual prominence.
- data/wikidata_query.sparql and derived network_layout.json: reproducible query and geometry.
Shared stations count only the selected cohort, not full casts, and co-credit is not evidence of a shared scene.

## Design and QA
Chronological metro strip with 45-degree bends and grouped true participants in white station capsules. Unmarked crossings are not interchanges. Spacing schematic by year and title. 18 distinct colours selected for perceptual separation with at least 3.15:1 contrast against the background; unique two-letter actor codes at all interchanges, retained for continuing actors. One long map and interactive explorer share the deterministic layout. Actor selection exposes the qualifying Bond film, source link, and wider source-listed career. Render only in existing GitHub archived-project workflow; full-size and exact mobile width visual inspections, plus Chrome interactions at 1280, 390, 320 pixels. Private owner-only preview hosts exact GitHub-generated HTML, no public site changes.

## Gallery landscape edition
Review-only 1.76:1 gallery print. Rigid rotation of the same verified octilinear network, colour and route codes unchanged; every film title and year retained with alternating direct labels and thin neutral reference leaders. One high-resolution PNG plus a vector PDF, both generated through the existing archived-project CI renderer; original vertical image and private explorer remain intact. No publish asset mapping.

## Two-dimensional gallery schematic
With viewer feedback on angled labels, this separate print edition uses horizontal film names and a weighted network layout, not a time axis. Every actor route follows its successive shared-film credits (129 actor edges, 82 bundled film pairs). Octilinear connections route around all film titles; non-station crossings carry no interchange meaning. Reference colour codes and 54 station names retained.

## Composed gallery print
The force-directed version was not an editorial success. Replaced the freeform grid with three intentionally positioned, continuous route bands, two nested turns and horizontal film labels close to their interchanges. First two breaks selected after Moonraker and Casino Royale; preserves all 54 real shared-film stations and 18 actor sequences. Geometry validates every segment as horizontal, vertical or 45 degrees. Previous exploratory outputs retained.

## Gallery print typography and interchange padding
All 25 official Eon titles from https://www.007.com/the-films/ match the existing 54 shared-film stations; data/official_bond_stations.csv records the source, film IDs and years. Official entries use bold, larger dark labels; other films remain regular, muted and readable. Enlarged white interchanges retain the same members, and actual rendered extents verify all 147 initials fit with clear padding. No station geometry, career credits or series membership changed.

## Actor key hierarchy
The six actors who played 007 appear first, ordered by first official Bond feature (https://www.007.com/007-first-and-last). The 12 selected supporting cast are ordered by first mapped official Bond film year, surname to break ties. Bold names and larger bold dark junction initials identify the six Bond leads, regular supporting initials remain readable. The station codes retain the actual line positions, unchanged route topology/colours. CI tests padding for all 147 codes and label overlap for the organised key.

## Gallery paper margins
Adam approved the visual direction and requested gallery-like white space around the edges. The refined design uses an enlarged uninterrupted light-grey paper canvas in landscape A-series aspect (841:594); 250 units extra at both sides and optically balanced top/bottom margins. Original artwork geometry, type sizes, colours, key and station layout remain unchanged. CI validates all four blank raster margin strips and retained label/padding checks.

## Gallery palette refinement
Adam proposed black for the six 007 leads, freeing up colour for a refined supporting palette. The composed poster config now uses near-black (#111111) for all six lead routes and twelve distinct restrained earth/heritage colours for supporting actors. Palette assignment prioritises perceptual separation among neighbouring/overlapping cast routes; each line exceeds 3.35:1 contrast against the paper background and the original two-letter station codes and bold Bond initials retain unique identities. Legend uses the exact route colours. No layout, data or base interactive palette changed.

## Cinema poster palette
Following a side-by-side thin-stroke swatch review, Adam selected C (Cinema poster). Exact 12 chosen supporting colours are assigned to minimise perceptual similarity across neighbouring lanes and nested folds, retaining the six near-black Bond leads and their bold initials. Every supporting route has at least 3.15:1 contrast against the paper; all original geometry, margins, labels, data and interactive colours remain unchanged. This improves standard-vision colour separation, not a universal colour-vision guarantee. The two-letter codes remain essential.

## Static release scope
The gallery launch includes the approved print, frozen data, static renderer and static exploratory outputs. The interactive prototype and browser test are preserved in the pre-launch draft commit 39e750fc6a2603ab17c9d06d798acd00cfac517d; this release tree does not ship or regenerate the runnable HTML or its template. The existing owner-only review site's access is unchanged. No new public interactive exhibit is launched.


Temporary draft-only transfer branch: assemble approved 60 fps media from two binary chunks and verify SHA256 through the existing archive workflow. Do not merge this branch; use the resulting exact blob in a focused review PR.
