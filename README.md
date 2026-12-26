# Comparing Refugee Populations Across Europe

[Open the interactive dashboard](https://refugee-populations.vercel.app/)

Explore 16 European host countries from 2010 to 2025. Compare year-end refugee counts, rates per 1,000 residents and countries of origin. The Ukraine panel covers 2018–2025.

## Run offline

Download and extract the repository ZIP, then open **Artifact/index.html** in a browser. All chart data and styles are embedded. No server, package installation or internet connection is required.

Select a host and year, or use **Compare countries** to choose two or more hosts. **Reset view** returns to Ireland in 2025. See the [interaction guide](Artifact/README.md) for definitions and controls.

## Rebuild the dashboard

Run the following command from the repository root with Python 3.9 or later. The build uses only the standard library.

```sh
python3 Artifact/build.py
```

The build combines the saved CSV files with the JavaScript and HTML in `Artifact/template.html` and the stylesheet in `Artifact/styles.css`. It checks all 256 host-year groups before writing `Artifact/index.html`.

## Data and interpretation

- [UNHCR](Data/UNHCR/) includes the original 1951–2025 archive, extracted data, reporting notes, country codes and the 2010–2025 refugee subset. The dashboard uses year-end stocks including people in refugee-like situations. A missing record is not treated as a reported zero.
- [World Bank](Data/WorldBank/) contains population series (SP.POP.TOTL), classification metadata and source records. The rate divides the refugee count by the host's midyear population and multiplies by 1,000.

Source URLs and retrieval details accompany the datasets. The figures describe populations at a point in time, not annual arrivals. Consult the dashboard's reporting notes before interpreting changes in coverage.

## Optional graphics scripts

- `Design/draw_design.py` produces early six-country design studies using Pillow and macOS Arial fonts.
- `Report/prepare_figures.py` uses Pillow and ReportLab to prepare figures from the dashboard and the included screenshot.

Neither script is needed to view or rebuild the interactive dashboard.
