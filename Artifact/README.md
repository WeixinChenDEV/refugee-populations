# A3 interactive visualization

Open `index.html` in a modern web browser. It contains its data and works offline; no installation, server or code changes are needed.

- Choose a country in the left navigation to open its detail. On narrow screens, use the Host menu above the charts. The selected year is preserved. Chart 1 shows that host’s refugee population per 1,000 residents, with the same fixed scale for every host.
- Country detail Chart 2 ranks the six largest named origins for the selected host and year. Bars show shares of the entire reported population, so the displayed bars need not sum to 100%. Unknown and stateless counts appear separately. Open **Origin details** for every reported source and exact values.
- Country detail Chart 3 is a line chart of Ukraine-origin shares of the host’s total in 2018–2025, with a common 0–100% scale and a marker for the 2022 full-scale invasion. Hover or click one of the eight year-end points to inspect actual counts and shares. Selecting an earlier year does not change this focus period.
- **Compare countries** opens a checkbox selector for any two or more of the 16 hosts. Apply the selection to open a linked cross-country overview; **Edit comparison** changes the selection and **Reset view** exits comparison and restores the initial Ireland, 2025 country detail and default comparison selection. Its composition panel uses five fixed named sources selected by the combined 2025 stocks across all 16 available hosts; its Ukraine panel shows absolute counts for the same 2018–2025 period. The reset button is available both above the charts and inside the comparison selector. Choosing another host always opens that host’s detail.
- Hover or focus a mark for details; click or press Enter to pin them. A new country, year or view selection clears the pin.
- **Sources & reporting notes** explains the measures and includes the saved host-specific UNHCR REF footnotes.

Refugees are UNHCR reported year-end stocks including people in refugee-like situations. Population denominators are World Bank midyear estimates for the same calendar year. All reported origins remain in total stocks and rate numerators. The visualization does not show annual arrivals, routes or causal policy effects. Missing records are not converted to zero; a missing Ukraine-origin record makes its share unavailable. The default detail readout shows the arithmetic change in reported stocks from the previous year, not net arrivals.

## Rebuild after an authorized data update

Run `python3 build.py` from this directory. It uses Python's standard library to read the saved files under `../Data/UNHCR` and `../Data/WorldBank`, and writes the self-contained `index.html` from `template.html` and `styles.css`. The generated HTML embeds both styles and data, so it still works offline as one file.

Data downloads and source URLs are recorded in the two source directories. UNHCR and original six-host population snapshot: 16 November 2026. Population data and high-income classification for Sweden, Netherlands, Austria, Switzerland, Belgium and Norway were downloaded on 27 November 2026. Both World Bank population downloads report the same source update date, 11 November 2026. Large comparisons expand vertically to keep country rows and labels legible.

Czechia, Finland, Denmark and Italy were added with 2010–2025 population data downloaded on 27 November 2026 (World Bank source update: 11 November 2026). Desktop navigation distributes the 16 host rows across the available height and scrolls when the viewport is shorter.
