"""Build the self-contained A3 visualization from the saved source data."""
from pathlib import Path
import csv
import json
from collections import Counter

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / 'Data'
hosts = [('IRL', 'Ireland'), ('DEU', 'Germany'), ('POL', 'Poland'),
         ('FRA', 'France'), ('ESP', 'Spain'), ('GBR', 'United Kingdom'),
         ('SWE', 'Sweden'), ('NLD', 'Netherlands'), ('AUT', 'Austria'),
         ('CHE', 'Switzerland'), ('BEL', 'Belgium'), ('NOR', 'Norway'),
         ('CZE', 'Czechia'), ('FIN', 'Finland'), ('DNK', 'Denmark'), ('ITA', 'Italy')]
groups = {c: {} for c, _ in hosts}
with (DATA / 'WorldBank/population_six_hosts_2010_2025.csv').open() as f:
    population = {(r['host_iso'], int(r['year'])): int(r['population']) for r in csv.DictReader(f)}
with (DATA / 'WorldBank/population_additional_hosts_2010_2025.csv').open() as f:
    population.update({(r['host_iso'], int(r['year'])): int(r['population']) for r in csv.DictReader(f)})
with (DATA / 'WorldBank/population_europe_extension_2010_2025.csv').open() as f:
    population.update({(r['host_iso'], int(r['year'])): int(r['population']) for r in csv.DictReader(f)})
with (DATA / 'UNHCR/refugees_all_countries_2010_2025.csv').open() as f:
    for r in csv.DictReader(f):
        c, y = r['host_iso'], int(r['year'])
        if c not in groups:
            continue
        g = groups[c].setdefault(y, {'total': 0, 'population': population[(c, y)], 'origins': {}})
        assert r['origin_iso'] not in g['origins']
        n = int(r['refugees'])
        g['origins'][r['origin_iso']] = [r['origin_country'].strip(), n]
        g['total'] += n
assert all(set(g) == set(range(2010, 2026)) for g in groups.values())
assert all(g['total'] > 0 and g['population'] > 0 for gs in groups.values() for g in gs.values())
rank = Counter()
for gs in groups.values():
    rank.update({c: v[1] for c, v in gs[2025]['origins'].items() if c not in ('UNK', 'XXA')})
major = [c for c, _ in rank.most_common(5)]
notes = []
with (DATA / 'UNHCR/footnotes.csv').open() as f:
    for r in csv.DictReader(f):
        if r['Country of asylum (ISO)'] in groups and r['Population type'] == 'REF':
            notes.append({'host': r['Country of asylum (ISO)'], 'years': r['Year'], 'text': r['Footnote']})
payload = {'hosts': hosts, 'years': list(range(2010, 2026)), 'groups': groups, 'major': major, 'notes': notes}
template = (ROOT / 'template.html').read_text()
assert template.count('__DATA__') == 1
assert template.count('__STYLE__') == 1
template = template.replace('__STYLE__', (ROOT / 'styles.css').read_text())
result = template.replace('__DATA__', json.dumps(payload, ensure_ascii=False).replace('</', '<\\/'))
(ROOT / 'index.html').write_text(result)
print(f'Built index.html ({len(result.encode()):,} bytes), {sum(map(len, groups.values()))} host-year groups; no network dependency.')

