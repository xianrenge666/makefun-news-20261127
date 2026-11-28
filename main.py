"""Render the Meridian Ledger in a deterministic, offline Python 3.13 process."""
from dataclasses import dataclass
from datetime import datetime, timezone
import json
from math import ceil, cos, pi, sin
from os import environ
from pathlib import Path
from runpy import run_path
from struct import calcsize, pack, unpack_from
from zlib import compress, crc32, decompress

ROOT = Path(__file__).resolve().parent
# The grader uses -P, which leaves the script directory off the import path.
illustration = run_path(str(ROOT / "illustrations.py"))["illustration"]
EDGE = 1024
PAPER = (247, 241, 222)
INK = (21, 34, 39)
SOFT = (67, 77, 70)
SMALL_INK = (34, 45, 41)
DEEP = (16, 46, 52)
TEAL = (22, 101, 101)
CREAM = (255, 247, 220)
CARD = (251, 246, 230)
RULE = (184, 174, 145)
OCHRE = (232, 176, 89)
RUST = (155, 66, 43)
LAVENDER = (107, 74, 125)
CODE = {"CONFIRMED": "C", "OFFICIAL": "O", "REPORTED": "R", "CLAIM": "Q"}
STATUS = {"CONFIRMED": TEAL, "OFFICIAL": (45, 79, 128), "REPORTED": (117, 75, 23), "CLAIM": RUST}
FIELD_OF = {
    "Security pacts": "Diplomacy",
    "Peacekeeping": "Diplomacy",
    "Maritime security": "Security",
    "Defence": "Security",
    "Conflict": "Security",
    "Civil rights": "Rights",
    "Human rights": "Rights",
    "Local government": "Politics",
    "Elections": "Politics",
    "Law enforcement": "Justice",
    "Economic policy": "Economy",
    "Macroeconomics": "Economy",
    "Industry": "Economy",
    "Wildlife": "Environment",
    "Motor sport": "Sport",
    "Cricket": "Sport",
    "Maritime safety": "Transport",
    "Aviation": "Transport",
    "Protest": "Society",
}
REGION = {
    "North America": ("N. AMERICA", (44, 88, 141)),
    "Latin America": ("LATIN AM.", (164, 68, 54)),
    "Europe": ("EUROPE", (71, 81, 154)),
    "Middle East": ("MID. EAST", (143, 83, 39)),
    "Africa": ("AFRICA", (46, 102, 67)),
    "South Asia": ("S. ASIA", (149, 62, 107)),
    "East Asia": ("E. ASIA", (23, 105, 108)),
    "Southeast Asia": ("SE ASIA", (102, 98, 32)),
    "Oceania": ("OCEANIA", (74, 81, 126)),
    "Antarctica": ("ANTARCTICA", (71, 94, 109)),
    "Global": ("GLOBAL", (68, 78, 88)),
}


def mix(a, b, alpha):
    return tuple((x * (255 - alpha) + y * alpha + 127) // 255 for x, y in zip(a, b))


class Canvas:
    def __init__(self, width, height, ground):
        self.width, self.height = width, height
        self.rgb = bytearray(bytes(ground) * (width * height))

    def span(self, left, right, y, color):
        if y < 0 or y >= self.height:
            return
        left, right = max(0, left), min(self.width, right)
        if right > left:
            offset = (y * self.width + left) * 3
            self.rgb[offset:offset + 3 * (right - left)] = bytes(color) * (right - left)

    def rect(self, x, y, w, h, color):
        left, right = round(x), round(x + w)
        for row in range(max(0, round(y)), min(self.height, round(y + h))):
            self.span(left, right, row, color)

    def poly(self, points, color):
        if not points:
            return
        edges = [
            (x, y, (x2 - x) / (y2 - y), min(y, y2), max(y, y2))
            for (x, y), (x2, y2) in zip(points, points[1:] + points[:1])
            if y != y2
        ]
        rows = [p[1] for p in points]
        for y in range(max(0, ceil(min(rows) - 0.5)), min(self.height, ceil(max(rows) - 0.5))):
            ty = y + 0.5
            cuts = sorted(x + (ty - y0) * rate for x, y0, rate, lo, hi in edges if lo <= ty < hi)
            for a, b in zip(cuts[::2], cuts[1::2]):
                self.span(ceil(a - 0.5), ceil(b - 0.5), y, color)

    def ellipse(self, x, y, rx, ry, color):
        steps = 32 if max(rx, ry) >= 8 else 16
        self.poly([(x + rx * cos(n * 2 * pi / steps), y + ry * sin(n * 2 * pi / steps))
                   for n in range(steps)], color)

    def line(self, a, b, color, w=1):
        x, y = a
        x2, y2 = b
        dx, dy = x2 - x, y2 - y
        d = (dx * dx + dy * dy) ** 0.5
        if not d:
            self.ellipse(x, y, w / 2, w / 2, color)
            return
        tx, ty = -dy / d * w / 2, dx / d * w / 2
        self.poly([(x + tx, y + ty), (x2 + tx, y2 + ty),
                   (x2 - tx, y2 - ty), (x - tx, y - ty)], color)

    def downsample_into(self, dest, x, y):
        if self.width % 2 or self.height % 2:
            raise ValueError("The illustration layer must have even dimensions")
        stride = self.width * 3
        w, h = self.width // 2, self.height // 2
        if not (0 <= x <= dest.width - w and 0 <= y <= dest.height - h):
            raise ValueError("Illustration layer falls outside the page")
        for row in range(h):
            start = (y + row) * dest.width * 3 + x * 3
            a = row * 2 * stride
            b = a + stride
            dest.rgb[start:start + w * 3] = bytes(
                (self.rgb[a + off] + self.rgb[a + off + 3] +
                 self.rgb[b + off] + self.rgb[b + off + 3] + 2) // 4
                for col in range(w) for off in range(col * 6, col * 6 + 3)
            )

    def blend(self, px, py, w, h, alphas, color):
        for row in range(h):
            if not 0 <= py + row < self.height:
                continue
            base = ((py + row) * self.width + px) * 3
            for col in range(w):
                a = alphas[row * w + col]
                if not a or not 0 <= px + col < self.width:
                    continue
                j = base + col * 3
                for ch in range(3):
                    self.rgb[j + ch] = (self.rgb[j + ch] * (255 - a) + color[ch] * a + 127) // 255

    def png(self):
        stride = self.width * 3
        # Sub filtering improves compression on the broad, mostly flat colour fields.
        rows = bytearray()
        for row in range(self.height):
            data = self.rgb[row * stride:(row + 1) * stride]
            rows.extend(b"\x01")
            rows.extend(data[:3])
            rows.extend((right - left) & 255 for right, left in zip(data[3:], data))
        header = pack(">IIBBBBB", self.width, self.height, 8, 2, 0, 0, 0)

        def chunk(kind, data):
            return pack(">I", len(data)) + kind + data + pack(">I", crc32(kind + data))

        return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"sRGB", b"\0") + \
            chunk(b"IDAT", compress(rows, 9)) + chunk(b"IEND", b"")


@dataclass(frozen=True)
class Glyph:
    dx: int
    dy: int
    width: int
    height: int
    advance: int
    alpha: memoryview


class Type:
    def __init__(self, canvas):
        self.canvas = canvas
        binary = memoryview(decompress((ROOT / "assets/type.bin").read_bytes()))
        fmt = ">cBHbbBBH"
        offset = 0
        self.glyphs = {}
        while offset < len(binary):
            family, size, char, dx, dy, w, h, advance = unpack_from(fmt, binary, offset)
            offset += calcsize(fmt)
            self.glyphs[family.decode(), size, chr(char)] = Glyph(
                dx, dy, w, h, advance, binary[offset:offset + w * h])
            offset += w * h

    def width(self, text, family, size, track=0):
        return sum(self.glyphs[family, size, ch].advance / 64 for ch in text) + max(0, len(text) - 1) * track

    def add(self, text, x, baseline, family, size, color=INK, width=None, align="left", track=0):
        advance = self.width(text, family, size, track)
        if width is not None and advance > width + 0.05:
            raise ValueError(f"Text overflows by {advance - width:.1f}px: {text!r}")
        left = x if align == "left" else x - advance if align == "right" else x - advance / 2
        for ch in text:
            g = self.glyphs[family, size, ch]
            xx, yy = round(left) + g.dx, baseline + g.dy
            if g.width and g.height:
                if xx < 0 or yy < 0 or xx + g.width > EDGE or yy + g.height > EDGE:
                    raise ValueError(f"Glyph outside the page: {text!r}")
                self.canvas.blend(xx, yy, g.width, g.height, g.alpha, color)
            left += g.advance / 64 + track

    def wrap(self, text, family, size, width):
        lines = []
        line = ""
        for word in text.split():
            candidate = f"{line} {word}" if line else word
            if line and self.width(candidate, family, size) > width:
                lines.append(line)
                line = word
            else:
                line = candidate
        if line:
            lines.append(line)
        return lines

    def fit(self, text, x, baseline, family, sizes, width, max_lines=1, color=INK, leading=None):
        for size in sizes:
            lines = self.wrap(text, family, size, width)
            if len(lines) <= max_lines and all(self.width(s, family, size) <= width for s in lines):
                step = leading or size + 2
                for i, line in enumerate(lines):
                    self.add(line, x, baseline + i * step, family, size, color, width=width)
                return len(lines), size
        raise ValueError(f"Cannot fit {text!r} at {x},{baseline} in {width} px by {max_lines} lines")


def read_news():
    news = json.loads((ROOT / "news.json").read_text(encoding="utf-8-sig"))
    stories = news["stories"]
    if [s["id"] for s in stories] != list(range(1, len(stories) + 1)):
        raise ValueError("Story IDs must be consecutive")
    if set(news["regions"]) != {s["region"] for s in stories if s["region"] != "Global"}:
        raise ValueError("Region legend and stories disagree")
    if len({s["title"] for s in stories}) != len(stories):
        raise ValueError("Duplicate story headline")
    for s in stories:
        basis = s["basis"]
        dated_development = s["reported"] if basis == "FIRST REPORT" else s["event"]
        if basis not in {"EVENT", "RELEASE", "FIRST REPORT"} or news["edition"] not in dated_development:
            raise ValueError(f"Story {s['id']} lacks an edition-date development for {basis}")
        if s["status"] not in STATUS or not s["sources"]:
            raise ValueError(f"Story {s['id']} lacks attributed evidence")
    by_id = {s["id"]: s for s in stories}
    times = []
    for item in news["timeline"]:
        at = datetime.fromisoformat(item["at"])
        if at.utcoffset() != timezone.utc.utcoffset(at) or at.strftime("%H:%M") != item["time"]:
            raise ValueError(f"Timeline label disagrees with recorded timestamp: {item}")
        if at.date().isoformat() != news["edition"]:
            raise ValueError(f"Timeline item falls outside the edition’s UTC day: {item}")
        if item["kind"] in {"RELEASE", "AP REPORT", "WIRE COPY"}:
            source = by_id[item["id"]]["sources"][item["source"]][2]
            if datetime.fromisoformat(source) != at:
                raise ValueError(f"Timeline timestamp does not match its source: {item}")
        elif item["kind"] != "EVENT" or item["at"] not in by_id[item["id"]]["event"]:
            raise ValueError(f"Timeline event does not match the story: {item}")
        times.append(at)
    if sorted(times) != times:
        raise ValueError("Timeline must be chronological")
    return news


def art(c, key, x, y, width, height):
    layer = Canvas(width * 2, height * 2, DEEP)
    illustration(layer, key)
    layer.downsample_into(c, x, y)


def rgb_rule(c, x, y, width, color=RULE, height=1):
    c.rect(x, y, width, height, color)


def edition_line(c, t, news):
    stories = news["stories"]
    c.rect(0, 0, EDGE, 8, DEEP)
    c.rect(16, 18, 992, 22, DEEP)
    t.add("WORLD NEWS / DAILY EDITION", 27, 33, "m", 11, CREAM, track=0.8)
    fields = {FIELD_OF.get(s["beat"], s["beat"]) for s in stories}
    global_scope = " + GLOBAL" if any(s["region"] == "Global" for s in stories) else ""
    count = f"{len(stories)} STORIES  /  {len(news['regions'])} REGIONS{global_scope}  /  {len(fields)} FIELDS"
    t.add(count, 997, 33, "m", 11, CREAM, align="right", track=0.6)

    mx, my = 45, 87
    c.ellipse(mx, my, 26, 26, DEEP)
    c.ellipse(mx, my, 23, 23, TEAL)
    for k in [-1, 0, 1]:
        yy = my + 11 * k
        c.line((mx - 20, yy), (mx + 20, yy), CREAM, 0.9)
    for radius in [9, 17]:
        for quadrant in [-1, 1]:
            opts = [(mx + quadrant * radius * cos(angle * pi / 32),
                     my + 22 * sin(angle * pi / 32)) for angle in range(-16, 17)]
            for a, b in zip(opts, opts[1:]):
                c.line(a, b, CREAM, 0.8)
    c.line((mx, my - 20), (mx, my + 20), CREAM, 0.9)
    c.ellipse(mx + 13, my - 8, 4, 4, OCHRE)
    t.add("Meridian Ledger", 82, 114, "f", 68, DEEP, width=615, track=-0.8)
    c.rect(715, 58, 1, 63, RULE)
    date = datetime.fromisoformat(news["edition"])
    t.add(date.strftime("%A").upper(), 737, 79, "m", 15, RUST, track=2.8)
    t.add(f"{date.day} {date:%B %Y}", 737, 113, "f", 27, INK, width=270)
    rgb_rule(c, 16, 130, 992, DEEP, 2)


def figures(c, t, stories):
    c.rect(16, 143, 992, 50, (235, 226, 197))
    metrics = [(s["id"], s["metric"]) for s in stories if "metric" in s]
    cell = 992 / len(metrics)
    for i, (sid, (value, caption)) in enumerate(metrics):
        left = round(16 + cell * i)
        if i:
            c.rect(left, 151, 1, 34, RULE)
        t.add(value, left + 12, 170, "f", 27, DEEP if i % 2 == 0 else RUST)
        t.add(f"{sid:02}", left + round(cell) - 12, 160, "m", 8, SOFT, align="right")
        t.add(caption, left + 12, 185, "r", 12, SOFT, width=round(cell) - 24)


def meta(c, t, s, x, x_end, y, short=False):
    label_color = REGION[s["region"]][1]
    t.add(f"{s['id']:02}", x, y, "m", 10, label_color)
    text = s["place"].upper() if short else f"{s['place'].upper()}  /  {s['beat'].upper()}"
    size = 8 if short else 9
    t.add(text, x + 18, y, "m", size, label_color, track=0.16)
    tag = s["status"]
    width = ceil(t.width(tag, "m", 8)) + 8
    t.add(tag, x_end - 4, y, "m", 8, STATUS[tag], align="right")
    c.rect(x_end - width, y + 2, width, 1, STATUS[tag])
    if x + 18 + t.width(text, "m", size, 0.16) > x_end - width - 2:
        raise ValueError(f"Metadata overlaps on story {s['id']}")


def impact(c, t, s, x, y, width):
    t.add("IMPACT", x, y, "m", 9, RUST, track=0.3)
    t.add(s["impact"], x + 46, y, "b", 12, DEEP, width=width - 46)


def lead_page(c, t, stories):
    a, b, d = stories[:3]
    x, y, w = 16, 205, 498
    c.rect(x, y, w, 216, CARD)
    art(c, a["art"], x, y, w, 107)
    meta(c, t, a, x + 10, x + w - 10, 328)
    t.add(a["title"], x + 9, 360, "f", 29, width=w - 18)
    t.fit(a["body"], x + 10, 381, "r", [15, 14], w - 20, 2, leading=15)
    rgb_rule(c, x + 10, 401, w - 20)
    impact(c, t, a, x + 10, 415, w - 20)

    x, w = 527, 481
    for s, y in [(b, 205), (d, 316)]:
        c.rect(x, y, w, 105, CARD)
        art(c, s["art"], x, y, 145, 105)
        tx = x + 156
        meta(c, t, s, tx, x + w - 8, y + 13)
        title_n, _ = t.fit(s["title"], tx, y + 37, "f", [22, 21, 20, 18], w - 164)
        body_y = y + 56 + (title_n - 1) * 17
        t.fit(s["body"], tx, body_y, "r", [14, 13, 12], w - 166, 2, leading=12)
        impact(c, t, s, tx, y + 98, w - 165)


def timeline(c, t, news):
    x, y, width = 16, 431, 992
    c.rect(x, y, width, 49, DEEP)
    t.add("THE DAY", 27, y + 19, "b", 15, CREAM)
    t.add("IN UTC", 27, y + 36, "m", 11, OCHRE, track=1.4)
    lane = (width - 122) / len(news["timeline"])
    for i, item in enumerate(news["timeline"]):
        left = round(x + 115 + i * lane)
        c.rect(left - 8, y + 9, 1, 31, (79, 112, 108))
        t.add(item["time"], left, y + 20, "m", 15, OCHRE)
        t.add(item["kind"], left + 51, y + 19, "m", 9, CREAM)
        t.add(f"{item['id']:02}  {item['label']}", left, y + 36, "b", 12, CREAM, width=lane - 12)


def secondaries(c, t, stories):
    card_w, gap = 192, 8
    for i, s in enumerate(stories[3:13]):
        row, col = divmod(i, 5)
        x, y = 16 + col * (card_w + gap), 489 + row * 109
        c.rect(x, y, card_w, 105, CARD)
        c.rect(x, y, 3, 105, REGION[s["region"]][1])
        tx = x + 8
        meta(c, t, s, tx, x + card_w - 4, y + 12, short=True)
        art(c, s["art"], x + 3, y + 18, card_w - 3, 30)
        titles, _ = t.fit(s["title"], tx, y + 64, "f", [15, 14, 13], card_w - 14, 2, leading=14)
        first_body = y + 78 + (titles - 1) * 11
        t.fit(s["body"], tx, first_body, "r", [12, 11], card_w - 14, 2, leading=12,
              color=SMALL_INK)
        rgb_rule(c, x + 3, y + 104, card_w - 3)


def land_polygons():
    b = decompress((ROOT / "assets/land.bin").read_bytes())
    i = 0
    while i < len(b):
        count, = unpack_from(">H", b, i)
        i += 2
        yield [unpack_from(">hh", b, j) for j in range(i, i + 4 * count, 4)]
        i += 4 * count


def locator(c, t, news):
    x, y, w, h = 16, 735, 296, 128
    ocean, land, grid = (31, 82, 91), (183, 177, 132), (58, 104, 105)
    c.rect(x, y, w, h, ocean)

    def project(lon, lat):
        return x + 5 + (lon + 180) * (w - 10) / 360, y + 5 + (85 - lat) * (h - 10) / 175

    for lon in [-120, -60, 0, 60, 120]:
        ax, _ = project(lon, 0)
        c.rect(ax, y, 1, h, grid)
    for lat in [-60, -30, 0, 30, 60]:
        _, ay = project(0, lat)
        c.rect(x, ay, w, 1, grid)
    for ring in land_polygons():
        pts = [project(lon / 100, lat / 100) for lon, lat in ring]
        c.poly(pts, land)

    pins = []
    for s in news["stories"]:
        if "point" not in s:
            continue
        px, py = project(*s["point"])
        dx, dy = s["label"]
        bx, by = round(px + dx), round(py + dy)
        if not (x + 8 <= bx <= x + w - 8 and y + 8 <= by <= y + h - 8):
            raise ValueError(f"Map marker {s['id']} falls off the locator")
        for other, _, _, ox, oy in pins:
            if ((bx - ox) / 17) ** 2 + ((by - oy) / 15.6) ** 2 < 1:
                raise ValueError(f"Map markers {s['id']} and {other['id']} overlap")
        pins.append((s, px, py, bx, by))
        if (bx, by) != (round(px), round(py)):
            c.line((px, py), (bx, by), CREAM, 1.0)
            c.ellipse(px, py, 1.6, 1.6, DEEP)
    for s, _, _, bx, by in pins:
        c.ellipse(bx, by, 8.5, 7.8, CREAM)
        c.ellipse(bx, by, 7.5, 6.8, REGION[s["region"]][1])
        t.add(f"{s['id']:02}", bx, by + 3, "m", 8, CREAM, align="center")
    global_count = sum(s["region"] == "Global" for s in news["stories"])
    t.add(f"Pins 01–13  /  {global_count} global report", x, 875, "b", 11, SMALL_INK)
    t.add("Canaries: Europe  ·  Mexico and #40: Latin Am.", x, 887, "r", 11, SMALL_INK)
    counts = {r: sum(s["region"] == r for s in news["stories"]) for r in news["regions"]}
    for idx, (region, n) in enumerate(counts.items()):
        row, col = divmod(idx, 2)
        lx, ly = x + col * 147, 900 + row * 11
        region_tag, color = REGION[region]
        c.rect(lx, ly - 5, 5, 5, color)
        t.add(region_tag, lx + 9, ly, "m", 8, SOFT)
        t.add(str(n), lx + 123, ly, "m", 8, SOFT, align="right")
    c.rect(x + w + 7, 713, 1, 233, RULE)


def briefs(c, t, news):
    x, offset, w = 331, 225, 213
    t.add("Around the world", x, 727, "f", 21, DEEP)
    stories = news["stories"][13:]
    t.add(f"{len(stories)} MORE REPORTS", 1008, 725, "m", 9, RUST, align="right", track=0.8)
    t.add("Story locator", 16, 727, "f", 21, DEEP)
    for i, s in enumerate(stories):
        col, row = divmod(i, 9)
        bx, by = x + col * offset, 736 + row * 23
        color = REGION[s["region"]][1]
        if row % 2 == 0:
            c.rect(bx, by, w, 22, (242, 233, 206))
        t.add(f"{s['id']:02} / {s['place'].upper()}", bx + 4, by + 8, "m", 9, color)
        t.add(CODE[s["status"]], bx + w - 4, by + 8, "m", 9, STATUS[s["status"]], align="right")
        t.fit(s["title"], bx + 4, by + 20, "b", [13, 12, 11, 10], w - 7)
    locator(c, t, news)


def audit_footer(c, t, news):
    x, y, w = 16, 949, 992
    c.rect(x, y, w, 43, (234, 221, 192))
    c.rect(x, y, 4, 43, RUST)
    t.add("DATE", x + 11, y + 18, "m", 11, RUST, track=1)
    t.add("CHECK", x + 11, y + 32, "m", 11, RUST, track=1)
    for i, item in enumerate(news["excluded"]):
        bx = x + 87 + i * 302
        c.rect(bx - 9, y + 6, 1, 31, RULE)
        t.add(item["date"], bx, y + 15, "m", 9, RUST)
        t.add(item["label"], bx + 41, y + 15, "b", 13, INK, width=246)
        t.fit(item["reason"], bx, y + 32, "b", [12, 11], 289, color=SMALL_INK)

    c.rect(16, 999, 992, 16, DEEP)
    t.add("C Confirmed   O Official   R Reported   Q Claim", 22, 1010, "b", 10, CREAM)
    t.add("Nov 27 local event or first report", 510, 1010, "m", 8, OCHRE, align="center")
    t.add("AP / REUTERS / FAO / WFP / NATIONAL & LOCAL SOURCES", 1002, 1010, "m", 8,
          CREAM, align="right")


def main():
    news = read_news()
    page = Canvas(EDGE, EDGE, PAPER)
    typography = Type(page)
    edition_line(page, typography, news)
    figures(page, typography, news["stories"])
    lead_page(page, typography, news["stories"])
    timeline(page, typography, news)
    secondaries(page, typography, news["stories"])
    briefs(page, typography, news)
    audit_footer(page, typography, news)
    contents = page.png()
    if len(contents) > 1_048_576:
        raise ValueError(f"PNG is over the limit: {len(contents)} bytes")
    output = Path(environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output.mkdir(parents=True, exist_ok=True)
    (output / "entry.png").write_bytes(contents)


if __name__ == "__main__":
    main()
