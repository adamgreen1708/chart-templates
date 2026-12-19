# Scream at 30: domestic box office

Exploratory draft. Not published. No site files or asset mapping.

## Sources and scope

Snapshot cross-checked 19 December 2026.

- [Box Office Mojo franchise table](https://www.boxofficemojo.com/franchise/fr2789707525/?sort=releaseDate&sortDir=asc): US release dates, domestic opening and total grosses, opening and maximum theatre counts.
- [The Numbers franchise table](https://www.the-numbers.com/movies/franchise/Scream): independent cross-check of the two gross fields. All 14 figures match; do not treat its different release dates as US openings or use worldwide totals.
- [Wes Craven official site](https://www.wescraven.com/film/scream/) and [original release ledger](https://www.boxofficemojo.com/release/rl3580855809/weekend/): 20 December 1996 original US release.

One row for each of the seven main original theatrical releases, 1996–2026. The two films named Scream are keyed separately by instalment and US date. Excludes TV, reissues, international grosses, budgets and admissions. Currency is nominal US dollars. “Domestic” is US and Canada in the source conventions; reported grosses are historical snapshots. Opening weekend is the reported weekend amount, not an assumed first 72 hours for every film. Remaining gross is total minus opening weekend, not a count of weeks in cinemas or a direct measure of word of mouth. The money comparison is not inflation-adjusted and does not establish relative tickets or profit.

## What each candidate tests

1. **Opening concentration (select):** Was more of each film's total taken on opening weekend? Whole original domestic release is denominator; use seven dots in release order, no connecting trend. Highlight observed minimum and maximum: original 6.2%, Scream 7 52.2%. Scream 4 to Scream (2022) fell from 49.0% to 36.8%, so no claim of steady growth. A first-versus-last graphic would hide this.
2. **After opening (select):** Did the lowest opening imply the smallest later takings? Rank remaining nominal domestic gross on a zero-based dot scale; highlight the overall leader, the original. Its $96.7m compares with runner-up Scream 2 at $68.4m and Scream 7 at $58.3m. A second chart of shares would merely invert Chart 1.
3. **Distribution footprint (retain as qualification, no chart):** The original opened in 1,413 cinemas versus 3,540 for Scream 7. Opening gross per theatre was about $4,497 versus $17,970 (nominal). Width is relevant but no causal inference is defensible across three decades of prices, release calendars and unknown screen counts. No third chart unless better evidence adds something distinct.
4. **Lifetime-gross ranking (reject):** Familiar ranking, with nominal-price bias and little insight about how the opening differed from the rest of the run.

## Files and reproducibility

- `data/scream_domestic_releases.csv`: traceable, manually reconciled source snapshot.
- `scripts/build_chart_views.py`: validates chronology, titles and ranges and recomputes the ratios, cash residuals and display labels.
- `data/scream_chart_view.csv`: exact derived data for both charts.
- `config/`: two CHART_CONFIG files based on the current square house template.
- `content/exploratory_post.md`: unpublished review draft.
- `qa_mobile.enabled`: requests 1600px outputs and 390/320px previews via the existing archived-project Action.

Data and config checks are local and do not draw any images. After approval, push to a draft branch only, verify that the archive render Action runs for this directory (dispatch on that branch if the initial branch event does not render), then open its two original 1600px PNGs and both widths. Check film labels, subtitle fit, dollar values, axis ranges and footer, especially on mobile. No publication until approved separately.
