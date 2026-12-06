"""An original, offline newspaper compositor for the 5 December 2026 edition.
Research was done manually against publisher RSS and article text during build.
Run: python3 draw.py (Pillow and system DejaVu fonts).
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import unicodedata

ROOT = Path(__file__).resolve().parent
PAPER = '#f5f1e7'
INK = '#132d3b'
ACCENT = '#b84732'
MUTED = '#52626a'
RULE = '#bbc3bf'
PALE = '#e5e8e3'
canvas = Image.new('RGB', (1024, 1024), PAPER)
pen = ImageDraw.Draw(canvas)
issues = []
font_cache = {}


def face(size, weight='regular'):
    key = (size, weight)
    if key not in font_cache:
        names = {'regular': 'DejaVuSans', 'bold': 'DejaVuSans-Bold',
                 'narrow': 'DejaVuSans-Bold', 'serif': 'DejaVuSerif-Bold'}
        font_cache[key] = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/' + names[weight] + '.ttf', size)
    return font_cache[key]


def warn(label, reason):
    message = f'WARNING [{label}]: {reason}'
    issues.append(message)
    print(message)


def text(box, words, size=12, weight='regular', color=INK, label='text', center=False):
    """Measure words, wrap, check ink bounds, and composite through a hard clip."""
    x, y, width, height = map(int, box)
    font = face(size, weight)
    usable = width - 2  # Reserve bearings on both sides, not just advance width.
    layer = Image.new('RGBA', (width, height))
    brush = ImageDraw.Draw(layer)
    lines = []
    for paragraph in words.split('\n'):
        line = ''
        for word in paragraph.split():
            if brush.textlength(word, font=font) > usable:
                warn(label, f'overwide word: {word}')
            candidate = (line + ' ' + word).strip()
            if line and brush.textlength(candidate, font=font) > usable:
                lines.append(line)
                line = word
            else:
                line = candidate
        lines.append(line)
    step = size + 3
    if len(lines) * step > height:
        warn(label, f'{len(lines)} lines need {len(lines)*step}px; box has {height}px')
    for row, line in enumerate(lines):
        for char in line:
            if unicodedata.category(char).startswith('C'):
                warn(label, f'control/unsupported glyph U+{ord(char):04X}')
        advance = brush.textlength(line, font=font)
        left = (width - advance) / 2 if center else 1
        bounds = brush.textbbox((left, row * step), line, font=font, anchor='lt')
        if bounds[0] < 0 or bounds[2] > width or bounds[3] > height:
            warn(label, f'ink exceeds clip: {bounds}')
        brush.text((left, row * step), line, font=font, fill=color, anchor='lt')
    canvas.paste(layer, (x, y), layer)


def rule(y, x=18, end=1006, color=RULE):
    pen.line((x, y, end, y), fill=color, width=1)


def chip(x, y, badge, size=8):
    f = face(size, 'bold')
    width = int(pen.textlength(badge, font=f)) + 10
    bg, fg, edge = (ACCENT, '#ffffff', ACCENT) if badge == 'CONFIRMED' else (
        (PAPER, INK, INK) if badge == 'OFFICIAL' else (PALE, INK, PALE))
    pen.rounded_rectangle((x, y, x + width, y + size + 6), radius=2, fill=bg, outline=edge)
    text((x+4, y+2, width-7, size+3), badge, size, 'bold', fg, 'badge')
    return width


# Each numbered entry is a distinct report, never a second angle on the lead.
features = [
    ('SOUTH ASIA · PAKISTAN', 'Mine siege kills eight',
     'Three foreign nationals among the dead at Reko Diq.', 'BBC + AJ', 'CONFIRMED'),
    ('EAST ASIA · CHINA', '26 tunnel-fire deaths',
     'Toll reported Saturday; Fujian truck fire began late Friday.', 'BBC + Guardian', 'CONFIRMED'),
    ('AFRICA · THE GAMBIA', 'Marbles decide the vote',
     'Presidential election: Barrow seeks a third term.', 'RFI + Africanews', 'CONFIRMED'),
    ('EUROPE · UKRAINE', 'Drones hit festive square',
     'Five hurt, including two children, in Zaporizhzhia.', 'Guardian', 'REPORTED'),
    ('N. AMERICA · TECHNOLOGY', 'AI labs tighten safeguards',
     'OpenAI and Anthropic respond to cryptography flaws.', 'Guardian + THN', 'CONFIRMED'),
    ('N. AMERICA · HEALTH', 'Indiana measles death',
     'State reports its first death; outbreak reaches 350 cases.', 'Guardian + WFYI', 'OFFICIAL'),
    ('GULF · MOTORSPORT', 'Hadjar takes first pole',
     'Red Bull driver leads Abu Dhabi GP qualifying.', 'Guardian', 'REPORTED'),
    ('EUROPE · CYBERSECURITY', 'Greek tax site goes dark',
     'Authorities investigate attack on government systems.', 'BBC', 'OFFICIAL'),
]
briefs = [
    ('Guterres floats Iran nuclear-rights deal', 'Guardian', 'REPORTED'),
    ('Hezbollah launches political movement', 'BBC', 'OFFICIAL'),
    ('US executes Fort Hood gunman Hasan', 'BBC + Gdn', 'CONFIRMED'),
    ('Rome: 1,000+ at pro-Palestine march', 'AJ', 'REPORTED'),
    ('Serbia students: arms halt if elected', 'AJ', 'REPORTED'),
    ('Bethlehem lights its Christmas tree', 'AJ', 'REPORTED'),
    ('London marches against migrant reforms', 'AJ', 'REPORTED'),
    ('London protesters demand AI regulation', 'Guardian', 'REPORTED'),
    ('Two men die in Channel crossing', 'Guardian', 'REPORTED'),
    ('Cornelius freed after 18 years in Dubai', 'Guardian', 'REPORTED'),
    ('Geely chief warns UK of EV price war', 'Guardian', 'REPORTED'),
    ('England nature-farming funds face cuts', 'Guardian', 'REPORTED'),
    ('Dorset warns of seized-tanker spill risk', 'Guardian', 'REPORTED'),
    ('Germany returns 8,000+ Greek artefacts', 'Guardian', 'OFFICIAL'),
    ('NYC march seeks justice for slain chef', 'Guardian', 'REPORTED'),
    ('NYC rally opposes public-housing razing', 'Guardian', 'REPORTED'),
    ('England women qualify: 7–0 aggregate', 'Guardian', 'REPORTED'),
    ('United beat Coventry 3–1 after protest', 'Guardian', 'REPORTED'),
    ('Brentford hold Manchester City 1–1', 'Guardian', 'REPORTED'),
    ('Short, Forrester win world swim golds', 'Guardian', 'REPORTED'),
    ('UFC: Kopylov defeats Adesanya', 'Score + MMAJ', 'CONFIRMED'),
    ('Gaia: two-billion-star map reported', 'Phys.org', 'REPORTED'),
    ('Vought Rising trailer, date unveiled', 'Variety', 'REPORTED'),
    ('Yo messaging app makes a comeback', 'The Verge', 'REPORTED'),
    ('CDC issues measles health alert', 'Hill + NBC', 'OFFICIAL'),
    ('Delhi families describe toxic-air toll', 'BBC', 'REPORTED'),
]
assert len(features) + len(briefs) + 1 == 35

# Masthead: no photographs, stock maps, or externally fetched visual assets.
text((18, 12, 988, 27), 'THE WORLD IN ONE PICTURE', 22, 'serif', label='masthead', center=True)
text((18, 43, 988, 64), 'SATURDAY 5 DECEMBER 2026', 56, 'narrow', label='date', center=True)
text((18, 109, 988, 16), '35 STORIES · 8 REGIONS · EVERY STORY SOURCED AND BADGED', 12, 'bold', center=True)
rule(131, color=INK)

# Lead: badge applies to the attribution, not verification of Iran's claim.
pen.rectangle((18, 140, 1006, 232), fill=INK)
text((30, 149, 650, 15), '01 / LEAD · HORMUZ · WAR & WORLD TRADE', 11, 'bold', '#eac8a5')
text((30, 170, 950, 33), 'Iran says five oil tankers are on fire', 29, 'serif', '#ffffff', 'lead')
text((30, 209, 720, 17), 'IRGC alleges illicit routes; this is an Iranian claim, not an independently verified tally.', 12, color='#ffffff')
text((805, 149, 180, 15), 'Al Jazeera —', 11, color='#ffffff')
chip(899, 149, 'OFFICIAL')

text((18, 243, 988, 17), 'THE DAY IN NUMBERS / figures in today’s reports, not all events at those times', 11, 'bold')
numbers = [('5', 'tankers: Iran claim'), ('8', 'Pakistan mine dead'), ('26', 'China toll reported'),
           ('3rd', 'Barrow term sought'), ('350', 'Indiana cases'), ('18', 'years: Dubai prison'),
           ('8,000+', 'artefacts returned'), ('7–0', 'England aggregate')]
for col, (value, caption) in enumerate(numbers):
    x = 18 + col * 124
    if col:
        pen.line((x-7, 265, x-7, 307), fill=RULE)
    text((x, 263, 116, 28), value, 24, 'bold', ACCENT)
    text((x, 294, 116, 14), caption, 9, label=f'number {col}')
rule(314)

for k, (region, headline, summary, source, badge) in enumerate(features):
    x = 18 + (k % 4) * 250
    y = 325 + (k // 4) * 127
    pen.rectangle((x, y, x+238, y+116), outline=RULE)
    text((x+8, y+7, 222, 14), f'{k+2:02} / {region}', 9, 'bold', ACCENT)
    text((x+8, y+27, 222, 45), headline, 18, 'narrow', label=f'headline {k+2}')
    text((x+8, y+71, 222, 29), summary, 10, label=f'summary {k+2}')
    text((x+8, y+101, 135, 13), source + ' —', 9, label='source')
    chip(x+147, y+99, badge)

# A schematic world outline, drawn by hand using longitude/latitude vertices.
rule(580, color=INK)
text((18, 589, 330, 18), 'WHERE IT HAPPENED', 12, 'bold')
continents = [
    [(-168,70),(-130,72),(-106,60),(-83,53),(-54,49),(-65,26),(-82,9),(-99,19),(-119,35),(-150,59)],
    [(-81,11),(-57,6),(-35,-9),(-48,-27),(-68,-55),(-77,-27)],
    [(-18,36),(11,38),(34,30),(51,10),(39,-14),(19,-35),(9,-9),(-16,11)],
    [(-11,36),(-8,59),(18,71),(52,67),(94,77),(177,62),(144,40),(121,15),(106,-7),(80,8),(65,25),(38,39)],
    [(112,-12),(137,-10),(154,-28),(146,-40),(116,-34)],
    [(-53,60),(-26,70),(-41,82),(-62,78)],
]

def project(lon, lat):
    return (23 + (lon+180)/360*310, 611 + (83-lat)/143*100)

for outline in continents:
    pen.polygon([project(*p) for p in outline], fill='#cbd4cd')
for n, lon, lat in [(1,56,26),(2,62,29),(3,118,26),(4,-16,13),(5,35,48),(6,-120,38),(7,-86,40),(8,54,24),(9,24,38)]:
    ground_x, ground_y = project(lon, lat)
    dx, dy = {1: (24, 5), 2: (23, -14), 8: (5, 24), 9: (-14, -12)}.get(n, (0, 0))
    px, py = ground_x + dx, ground_y + dy
    if dx or dy:
        pen.line((ground_x, ground_y, px, py), fill=ACCENT, width=1)
        pen.ellipse((ground_x-1, ground_y-1, ground_x+1, ground_y+1), fill=INK)
    pen.ellipse((px-7, py-7, px+7, py+7), fill=ACCENT, outline=PAPER)
    text((px-5, py-5, 11, 12), str(n), 8, 'bold', '#ffffff', center=True)
text((18, 702, 325, 13), 'Pins 1–9 = lead + featured reports · schematic', 9, color=MUTED)

text((359, 589, 308, 18), 'THE DAY IN UTC', 12, 'bold')
text((359, 610, 308, 13), 'Publication times, not inferred event times', 9, color=MUTED)
for row, event in enumerate(['06:05  China fire toll / BBC', '09:07  Gambia votes / RFI', '15:56  Zaporizhzhia attack / Gdn', '19:15  AI safeguards / Guardian', '23:34  Iran tanker claim / AJ']):
    text((359, 631 + row*19, 308, 17), event, 11, label='timeline')
pen.line((344, 589, 344, 728), fill=RULE)
pen.line((682, 589, 682, 728), fill=RULE)
text((697, 589, 309, 18), 'DATE CHECK / LEFT OUT', 12, 'bold', ACCENT)
text((697, 612, 309, 110), '4 DEC: US jobs −6,000; Nvidia/market slide; Bitcoin two-year low; Sarov nuclear-site blast; González returns to Venezuela.\nF-16 pilot rescue: Trump spoke Friday.\nAll excluded as earlier-day news (BBC).', 11, label='date check')

rule(723, color=INK)
text((18, 730, 988, 23), 'MORE OF THE DAY', 18, 'serif')
text((540, 735, 466, 15), '10–35 / Short reports · attribution retained', 10, color=MUTED)
for index, (headline, source, badge) in enumerate(briefs):
    column, row = divmod(index, 9)
    x = 18 + column*334
    y = 756 + row*24
    text((x, y, 322, 15), f'{index+10:02}  {headline}', 11, 'narrow', label=f'brief {index+10}')
    text((x+22, y+13, 202, 11), source + ' —', 8, color=MUTED, label='brief credit')
    chip(x+239, y+11, badge, size=7)

rule(974, color=INK)
text((18, 984, 988, 14), 'CONFIRMED = corroborated reports   OFFICIAL = attributed authority claim   REPORTED = single-source report', 10, 'bold')
text((18, 1001, 988, 13), 'Sources: BBC · Al Jazeera (AJ) · Guardian (Gdn) · RFI · Africanews · WFYI · THN · Phys.org · Variety · Verge · Hill · NBC · sports wires', 8, color=MUTED)

output = ROOT / 'entry.png'
canvas.save(output, optimize=True)
print(f'entry.png: {canvas.width}x{canvas.height}; {output.stat().st_size} bytes; {len(issues)} warnings')
assert canvas.size == (1024, 1024)
assert output.stat().st_size <= 1048576
assert not issues, 'Fix all typography warnings before publishing'
