# The Bond Underground — exploratory relationship map

Review-only pilot, 23 December 2026. No site asset mapping or publication.

## Story discovery
- Selected: depart GoldenEye, travel via Robbie Coltrane to Harry Potter and the Goblet of Fire, change to Ralph Fiennes for the route to Spectre. Interchanges beyond 007 reveal unexpected credits; Christopher Lee connects his 1974 Bond villain to Daniel Craig through The Golden Compass, and Mads Mikkelsen and Christoph Waltz meet in The Three Musketeers.
- Rejected: a Bond filmography-only timeline, which mainly repeats the same recurring cast and lacks surprising connections.
- Rejected: a definitive Hollywood actor ranking, because a curated sample cannot support that inference. Use one schematic for review.

## Data
Grain: one selected credited actor/film appearance, sequence = ascending original release year, 26 rows, nine actor routes, ten films (1974–2015), 13 distinct undirected station edges, four independent graph cycles (E - V + 1 for this connected sample). Individual station counts refer to displayed routes only; not all actors, films or co-credits are shown. No implication of shared scenes, frequency, tenure, influence, or elapsed time. Credits verified from sources per row. Additional verification: AFI The World Is Not Enough lists Brosnan and Coltrane but does not list Dench in its partial catalogue; the film's MGM licensed Apple listing confirms all three (https://tv.apple.com/gm/movie/the-world-is-not-enough/umc.cmc.66v73njidpkojqnnt0obvfk20). The Swedish Film Institute confirms Lee in The Golden Compass (https://www.filminstitutet.se/contentassets/c870433ef2334b8e8aa0e0860e783fa7/guldkompassen.pdf).

## Design and QA
Reuse the rock draft schematic renderer with generic input-column and caption options, retaining previous defaults. Colour = actor, ring = film with multiple displayed actor routes, small ring = selected one-route terminus; parallel colour lines = separate actor careers. 0/45/90 degree station segments, no unrelated path crossings. Run pure structural and chronology preflight. Render only via the existing GitHub archived project workflow, verify 1600px and exact 390/320px review exports. Preserve original PNG bytes and keep draft separate from site.
