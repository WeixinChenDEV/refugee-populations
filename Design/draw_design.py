from pathlib import Path
from collections import defaultdict, Counter
import csv
import math
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / 'Data/UNHCR/refugees_all_countries_2010_2025.csv'
HOSTS = [('IRL', 'Ireland'), ('DEU', 'Germany'), ('POL', 'Poland'),
         ('FRA', 'France'), ('ESP', 'Spain'), ('GBR', 'United Kingdom')]
YEARS = list(range(2010, 2026))
values = defaultdict(dict)
names = {}
with DATA.open() as f:
    for row in csv.DictReader(f):
        if row['host_iso'] in dict(HOSTS):
            key = (row['host_iso'], int(row['year']))
            assert row['origin_iso'] not in values[key]
            values[key][row['origin_iso']] = int(row['refugees'])
            names[row['origin_iso']] = row['origin_country']
totals = {}
for key, vals in values.items():
    totals[key] = sum(vals.values())
assert len(totals) == 96
with (ROOT.parent / 'Data/WorldBank/population_six_hosts_2010_2025.csv').open() as f:
    population = {(r['host_iso'], int(r['year'])): int(r['population']) for r in csv.DictReader(f)}
assert set(totals) == set(population)
rates = {k: n/population[k]*1000 for k,n in totals.items()}
host_colors = dict(zip(dict(HOSTS), ['#147F77','#2E608D','#C47C2F','#9667A0','#B65260','#547E42']))

rank = Counter()
for code, _ in HOSTS:
    rank.update({c: n for c, n in values[(code, 2025)].items() if c not in ('UNK', 'XXA')})
major = [c for c, _ in rank.most_common(5)]
categories = major + ['OTHER', 'UNK', 'XXA']
labels = {**names, 'OTHER': 'Other named origins', 'UNK': 'Unknown', 'XXA': 'Stateless'}
labels.update({'SYR': 'Syria', 'VEN': 'Venezuela'})
colors = ['#2677AD', '#D38B38', '#5F9E86', '#9B75A7', '#B86467', '#CBD3D8', '#707981', '#E1D9C5']
palette = dict(zip(categories, colors))
W, H = 1920, 1360
im = Image.new('RGB', (W, H), '#FAFBFC')
d = ImageDraw.Draw(im)
ink, muted, grid, accent = '#192F40', '#526573', '#DDE4E9', '#147F77'
font_path = '/System/Library/Fonts/Supplemental/Arial.ttf'
bold_path = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
def text(x, y, s, size=22, fill=ink, bold=False, anchor=None):
    font = ImageFont.truetype(bold_path if bold else font_path, size)
    d.text((x, y), s, font=font, fill=fill, anchor=anchor)
def rule(y):
    d.line((45, y, W-45, y), fill=grid, width=2)
def short(n):
    return f'{n/1e6:.1f}m' if n >= 1e6 else f'{n/1000:.0f}k' if n >= 1000 else str(n)

text(45, 25, 'Refugee populations in six high-income host countries', 38, bold=True)
text(45, 76, '2010–2025  |  Population-adjusted comparison, origin composition and a Ukraine focus', 23, muted)
text(45, 116, 'DESIGN PREVIEW  •  Actual data  •  Static controls', 20, muted)
text(1260, 120, 'Selected year: 2025    Selected host: Ireland', 22, accent, True)
rule(158)
text(45, 180, '1  How many refugees per 1,000 residents?', 28, bold=True)
text(45, 220, 'All six hosts share one scale. Year-end refugee stock / same-year population estimate × 1,000.', 21, muted)

x0, y0, pw, ph = 125, 280, 1455, 345
ymax = math.ceil(max(rates.values()) / 10)*10
for tick in range(0,int(ymax)+1,10):
    yy=y0+ph*(1-tick/ymax)
    d.line((x0,yy,x0+pw,yy),fill=grid,width=1)
    text(x0-16,yy-10,str(tick),20,muted,anchor='ra')
text(x0,y0-29,'Refugees per 1,000 residents',19,muted)
ends=[]
for code,label in HOSTS:
    pts=[(x0+i*pw/15,y0+ph*(1-rates[(code,y)]/ymax)) for i,y in enumerate(YEARS)]
    d.line(pts,fill=host_colors[code],width=4)
    px,py=pts[-1];d.ellipse((px-5,py-5,px+5,py+5),fill=host_colors[code])
    ends.append((py,code,label))
last=-1e9
for actual,code,label in sorted(ends):
    yy=max(actual,last+32);last=yy
    d.line((x0+pw+8,actual,x0+pw+35,yy),fill=host_colors[code],width=2)
    text(x0+pw+45,yy-10,f'{label}  {rates[(code,2025)]:.1f}',21)
for y in (2010,2013,2016,2019,2022,2025):
    text(x0+(y-2010)*pw/15,y0+ph+14,str(y),20,muted,anchor='ma')
text(45,673,'Population denominator: World Bank midyear estimates. Labels at right show 2025 values.',19,muted)

rule(704)
text(45, 728, '2  Where do refugees come from?', 28, bold=True)
text(45, 769, '2025 • Same origin categories and colours across all six hosts', 20, muted)
text(1025, 728, '3  Ukrainian refugees: before and after 2022', 28, bold=True)
text(1025, 769, 'Ukraine-origin year-end stocks • 2021–2025 • shared count scale', 20, muted)

# The five named categories are fixed by their combined 2025 stock in these six hosts.
x0, bw, y0 = 225, 665, 828
for i,(code,label) in enumerate(HOSTS):
    yy = y0 + i*47
    text(x0-18, yy+5, label, 21, accent if code=='IRL' else ink, anchor='ra')
    vals=values[(code,2025)]
    parts=[vals.get(c,0) for c in major]
    parts += [sum(n for c,n in vals.items() if c not in major and c not in ('UNK','XXA')),vals.get('UNK',0),vals.get('XXA',0)]
    assert sum(parts)==totals[(code,2025)]
    xx=x0
    for c,n in zip(categories,parts):
        width=bw*n/totals[(code,2025)]
        if width>0: d.rectangle((xx,yy,xx+width,yy+30),fill=palette[c])
        if width>65: text(xx+width/2,yy+5,f'{100*n/totals[(code,2025)]:.0f}%',17,'#FFFFFF' if c in major else ink,anchor='ma')
        xx+=width
for pct in (0,25,50,75,100):
    text(x0+bw*pct/100,y0+6*47+3,f'{pct}%',18,muted,anchor='ma')
for i,c in enumerate(categories):
    xx=45+(i%3)*300; yy=1168+(i//3)*31
    d.rectangle((xx,yy+3,xx+15,yy+18),fill=palette[c])
    text(xx+23,yy,labels[c],18)

ux,uy,uw,uh=1100,831,510,270
uymax=1400000
for tick in (0,400000,800000,1200000):
    yy=uy+uh*(1-tick/uymax)
    d.line((ux,yy,ux+uw,yy),fill=grid,width=1)
    text(ux-12,yy-9,short(tick),18,muted,anchor='ra')
uyears=list(range(2021,2026));uends=[]
for code,label in HOSTS:
    assert all('UKR' in values[(code,y)] for y in uyears)
    points=[(ux+i*uw/4,uy+uh*(1-values[(code,y)]['UKR']/uymax)) for i,y in enumerate(uyears)]
    d.line(points,fill=host_colors[code],width=4)
    for px,py in points:d.ellipse((px-4,py-4,px+4,py+4),fill=host_colors[code])
    uends.append((points[-1][1],code,label))
last=-1e9
for actual,code,label in sorted(uends):
    yy=max(actual,last+29);last=yy
    d.line((ux+uw+7,actual,ux+uw+25,yy),fill=host_colors[code],width=2)
    text(ux+uw+33,yy-9,f'{label}  {short(values[(code,2025)]["UKR"])}',18)
for i,y in enumerate(uyears):
    text(ux+i*uw/4-(5 if i==4 else 0),uy+uh+15,str(y),18,muted,anchor='ra' if i==4 else 'ma')
text(1025,1190,'Includes people in refugee-like situations; these are stocks, not arrivals.',18,muted)
text(1025,1220,'Germany: reporting coverage changed in 2025.',18,muted)
text(1025,1250,'2021 provides the baseline before the 2022 full-scale invasion.',18,muted)
rule(1280)
text(45,1298,'Planned linking: select a year in chart 1 or 3 → update chart 2; select a host → highlight it across all charts.',20)
text(45,1328,'Sources: UNHCR Refugee Population Statistics; World Bank SP.POP.TOTL. Reporting revisions will appear in details.',18,muted)
im.save(ROOT/'a3_design_overview.png')
im.crop((25,170,1900,695)).save(ROOT/'a3_design_trends.png')
im.crop((25,715,970,1270)).save(ROOT/'a3_design_composition.png')
im.crop((1005,715,1900,1270)).save(ROOT/'a3_design_ukraine.png')
print('Fixed 2025 origin categories:',[(c,labels[c]) for c in major])
print('Verified: 96 population-matched groups; six composition totals reconcile; 30 Ukraine endpoints present.')
for code,label in HOSTS:print(label, '2025 per 1000:',round(rates[(code,2025)],3))
