"""Prepare the focused figures from the dashboard data and its saved screenshot."""
import json
import re
from pathlib import Path

from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent
html = (ROOT.parent / "Artifact" / "index.html").read_text()
payload = re.search(r'<script id="data" type="application/json">(.*?)</script>', html, re.S)[1]
groups = json.loads(payload)["groups"]
forest = HexColor("#176853")
blue = HexColor("#4b658a")
ink = HexColor("#183330")
muted = HexColor("#4d645e")
grid = HexColor("#d7ded3")
paper = HexColor("#f3f4ed")


def rate(host, year):
    record = groups[host][str(year)]
    return 1000 * record["total"] / record["population"]


def text_at(pdf, text, x, y, *, size=9, color=ink, bold=False, anchor="left"):
    pdf.setFillColor(color)
    pdf.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    draw = {"left": pdf.drawString, "centre": pdf.drawCentredString, "right": pdf.drawRightString}
    draw[anchor](x, y, text)


def comparison():
    pdf = canvas.Canvas(str(ROOT / "ireland-uk-2025.pdf"), pagesize=(450, 102))
    for x, title, values, labels in [
        (0, "Reported refugees (year-end)", [groups[h]["2025"]["total"] for h in ("IRL", "GBR")],
         [f'{groups[h]["2025"]["total"]:,}' for h in ("IRL", "GBR")]),
        (230, "Refugees per 1,000 residents", [rate(h, 2025) for h in ("IRL", "GBR")],
         [f"{rate(h, 2025):.2f}" for h in ("IRL", "GBR")]),
    ]:
        pdf.setFillColor(paper)
        pdf.roundRect(x, 2, 220, 98, 6, fill=1, stroke=0)
        text_at(pdf, title, x + 9, 81, size=10, bold=True)
        for i, (country, value, label, colour) in enumerate(zip(
            ("Ireland", "United Kingdom"), values, labels, (forest, blue)
        )):
            y = 56 - i * 29
            text_at(pdf, country, x + 9, y)
            text_at(pdf, label, x + 210, y, bold=True, anchor="right")
            pdf.setFillColor(colour)
            pdf.roundRect(x + 9, y - 12, 202 * value / max(values), 6, 2, fill=1, stroke=0)
    pdf.save()


def host_trends():
    pdf = canvas.Canvas(str(ROOT / "european-host-rate-trends.pdf"), pagesize=(450, 145))
    left, right, bottom, top = 29, 338, 23, 123
    x = lambda year: left + (year - 2010) / 15 * (right - left)
    y = lambda value: bottom + value / 50 * (top - bottom)
    text_at(pdf, "Refugees per 1,000 residents", left, 131, size=9, bold=True)
    for value in range(0, 51, 10):
        pdf.setStrokeColor(grid)
        pdf.setLineWidth(.5)
        pdf.line(left, y(value), right, y(value))
        text_at(pdf, str(value), left - 7, y(value) - 3, color=muted, anchor="right")
    for year in (2010, 2013, 2016, 2019, 2022, 2025):
        text_at(pdf, str(year), x(year), 8, color=muted, anchor="centre")
    series = [
        ("CZE", "Czechia", HexColor("#a05018")),
        ("DEU", "Germany", HexColor("#62428c")),
        ("IRL", "Ireland", forest),
        ("GBR", "United Kingdom", blue),
    ]
    labels = []
    for code, name, colour in series:
        points = [(x(year), y(rate(code, year))) for year in range(2010, 2026)]
        path = pdf.beginPath()
        path.moveTo(*points[0])
        for point in points[1:]:
            path.lineTo(*point)
        pdf.setStrokeColor(colour)
        pdf.setLineWidth(1.5)
        pdf.drawPath(path)
        pdf.setFillColor(colour)
        pdf.circle(*points[-1], 1.7, fill=1, stroke=0)
        labels.append((points[-1][1], name, rate(code, 2025), colour))

    previous_label_y = bottom - 13
    for endpoint_y, name, final_rate, colour in sorted(labels):
        label_y = max(endpoint_y, previous_label_y + 12)
        pdf.setStrokeColor(colour)
        pdf.setLineWidth(.5)
        pdf.line(right + 2, endpoint_y, right + 10, label_y)
        text_at(pdf, f"{name} {final_rate:.2f}", right + 13, label_y - 3, color=colour, bold=True)
        previous_label_y = label_y
    pdf.save()


comparison()
host_trends()
with Image.open(ROOT / "dashboard.jpg") as screenshot:
    # Preserve the original chart pixels and remove the surrounding dashboard.
    screenshot.crop((232, 548, 840, 807)).save(ROOT / "ireland-origins.png")
    screenshot.crop((849, 548, 1413, 807)).save(ROOT / "ireland-ukraine.png")
