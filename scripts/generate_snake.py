"""Generate assets/snake.svg: an animated contribution graph with hunting snakes.

A small ecosystem is simulated on the contribution calendar:

* snakes are born at random spots on the edge of the graph, at staggered times;
* each one hunts the best nearby contribution (it prefers bigger ones), zigzags,
  dashes when the food is far and pauses to swallow;
* every contribution eaten makes the snake grow, and each snake lives only
  until it has eaten its own quota, then it collapses into sparks;
* when the graph is empty it regrows in a wave and the loop restarts.

The choreography is seeded by the date, so it changes every day when the GitHub
Action regenerates it. Standard library only. Reads GITHUB_TOKEN / GITHUB_USER.
"""
import datetime
import heapq
import json
import math
import os
import random
import urllib.request
from pathlib import Path

USER = os.environ.get("GITHUB_USER", "DanielPortes")
TOKEN = os.environ["GITHUB_TOKEN"]
OUT = Path(__file__).resolve().parent.parent / "assets" / "snake.svg"

PITCH, SIZE = 16, 12
PAD_X, PAD_Y = 28, 58
BASE_DT = 0.095
BASE_LEN, MAX_LEN = 4, 26
MAX_SNAKES, MAX_TIME = 11, 42.0

BACKGROUND, INK = "#e1edff", "#0b1945"
BLUE, VIOLET, TEAL = "#154cc3", "#6540cf", "#007b80"
EMPTY = "#c7d8f3"
LEVEL_COLOR = {"NONE": EMPTY, "FIRST_QUARTILE": "#7fcbdc", "SECOND_QUARTILE": "#429bc5",
               "THIRD_QUARTILE": "#3364c4", "FOURTH_QUARTILE": "#312888"}
LEVEL_WEIGHT = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
SNAKE_COLORS = [BLUE, VIOLET, INK, TEAL]


def fetch():
    query = ('query{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions '
             'weeks{contributionDays{contributionCount contributionLevel weekday}}}}}}' % USER)
    req = urllib.request.Request("https://api.github.com/graphql",
                                 data=json.dumps({"query": query}).encode(),
                                 headers={"Authorization": f"Bearer {TOKEN}"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def lerp(a, b, t):
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(pa, pb))


def fmt(v):
    s = f"{min(max(v, 0.0), 1.0):.4f}".rstrip("0").rstrip(".")
    return s or "0"


def compress(points):
    """Drop keyframes that lie on a straight (time, fraction) segment."""
    out = [points[0]]
    for i in range(1, len(points) - 1):
        (t0, f0), (t1, f1), (t2, f2) = out[-1], points[i], points[i + 1]
        if abs((f1 - f0) * (t2 - t1) - (f2 - f1) * (t1 - t0)) > 1e-9:
            out.append(points[i])
    out.append(points[-1])
    return out


class Snake:
    def __init__(self, sid, born, start, quota, rng):
        self.sid, self.born, self.quota = sid, born, quota
        self.path = [start]
        self.arrive = [born]
        self.depart = [born]
        self.eat_times = []
        self.alive = True
        self.leg_factor = 1.0
        self.target = None
        self.rng = rng
        self.color = SNAKE_COLORS[sid % len(SNAKE_COLORS)]


def simulate(grid, ncols, rng):
    food = {cell: LEVEL_WEIGHT[lv] for cell, (lv, _n) in grid.items() if lv != "NONE"}
    eaten_at = {}
    snakes, heap = [], []
    t_birth = 0.5
    for sid in range(MAX_SNAKES):
        heapq.heappush(heap, (t_birth, 0, "birth", sid))
        t_birth += rng.uniform(1.3, 3.1)
    seq = 0
    now = 0.0
    while heap:
        now, _p, kind, sid = heapq.heappop(heap)
        if now > MAX_TIME:
            break
        if kind == "birth":
            if not food:
                continue
            side = rng.choice("LRTB")
            if side in "LR":
                start = (0 if side == "L" else ncols - 1, rng.randrange(7))
            else:
                start = (rng.randrange(ncols), 0 if side == "T" else 6)
            sn = Snake(len(snakes), now, start, rng.randint(26, 46), rng)
            snakes.append(sn)
            sn_id = len(snakes) - 1
            seq += 1
            heapq.heappush(heap, (now, 1, "arrive", sn_id))
            continue

        sn = snakes[sid]
        if not sn.alive:
            continue
        if kind == "arrive":
            cell = sn.path[-1]
            pause = 0.0
            if cell in food:
                level = food.pop(cell)
                eaten_at[cell] = now
                sn.eat_times.append(now)
                pause = 0.07 + 0.035 * level
            sn.depart[-1] = now + pause
            heapq.heappush(heap, (now + pause, 1, "step", sid))
            continue

        # kind == "step": decide the next move
        if len(sn.eat_times) >= sn.quota or not food:
            sn.alive = False
            continue
        x, y = sn.path[-1]
        if sn.target not in food:
            best, best_score = None, 1e9
            for (fx, fy), w in food.items():
                dist = abs(fx - x) + abs(fy - y)
                score = dist - 0.9 * w + rng.random() * 1.6
                if score < best_score:
                    best, best_score = (fx, fy), score
            sn.target = best
            dist = abs(best[0] - x) + abs(best[1] - y)
            sn.leg_factor = rng.choice([0.7, 0.85, 1.0, 1.15]) * (0.58 if dist > 8 else 1.0)
        tx, ty = sn.target
        dx, dy = tx - x, ty - y
        options = []
        if dx:
            options.append((1 if dx > 0 else -1, 0, abs(dx)))
        if dy:
            options.append((0, 1 if dy > 0 else -1, abs(dy)))
        options.sort(key=lambda o: -o[2])
        mx, my, _ = options[0]
        if len(options) > 1 and rng.random() < 0.28:
            mx, my, _ = options[1]
        prev = sn.path[-2] if len(sn.path) > 1 else None
        if prev == (x + mx, y + my) and len(options) > 1:
            mx, my, _ = options[1]
        nxt = (x + mx, y + my)
        sn.path.append(nxt)
        t_arr = now + BASE_DT * sn.leg_factor
        sn.arrive.append(t_arr)
        sn.depart.append(t_arr)
        heapq.heappush(heap, (t_arr, 1, "arrive", sid))

    for sn in snakes:
        sn.alive = False
    return snakes, eaten_at


def main():
    cal = fetch()
    weeks = cal["weeks"]
    ncols = len(weeks)
    width = PAD_X * 2 + ncols * PITCH
    height = PAD_Y + 7 * PITCH + 56
    grid = {}
    for c, week in enumerate(weeks):
        for day in week["contributionDays"]:
            grid[(c, day["weekday"])] = (day["contributionLevel"], day["contributionCount"])

    rng = random.Random(datetime.date.today().toordinal())
    snakes, eaten_at = simulate(grid, ncols, rng)
    snakes = [s for s in snakes if len(s.path) > 3]

    # extend arrival times past the head's death so the body can slither in
    swallow_dt = 0.055
    finish = 0.0
    for s in snakes:
        n = len(s.path)
        s.length = min(BASE_LEN + len(s.eat_times), MAX_LEN)
        s.t_death = s.depart[-1]
        s.gone = [s.arrive[min(n - 1, 0)]] * 0  # placeholder
        finish = max(finish, s.t_death + (s.length + 1) * swallow_dt + 0.4)
    regrow0 = finish + 0.5
    CYCLE = math.ceil(regrow0 + 1.8 + 0.6 + 0.9)

    def a_at(s, j):
        n = len(s.path)
        return s.arrive[j] if j < n else s.arrive[n - 1] + (j - (n - 1)) * swallow_dt

    def d_at(s, j):
        n = len(s.path)
        return s.depart[j] if j < n else a_at(s, j)

    defs, rings, bodies = [], [], []
    for s in snakes:
        n = len(s.path)
        pts = []
        for c, r in s.path:
            pts.append((PAD_X + c * PITCH + SIZE / 2, PAD_Y + r * PITCH + SIZE / 2))
        defs.append(f'<path id="p{s.sid}" d="M {" L ".join(f"{x:.0f} {y:.0f}" for x, y in pts)}" fill="none"/>')

        for t, rad in ((s.born, 30), (s.t_death, 26)):
            x, y = pts[0] if t == s.born else pts[-1]
            col = s.color
            rings.append(
                f'<circle cx="{x:.0f}" cy="{y:.0f}" r="3" fill="none" stroke="{col}" stroke-width="2" opacity="0">'
                f'<animate attributeName="r" values="3;3;{rad};{rad}" keyTimes="{fmt(0)};{fmt(t / CYCLE)};{fmt((t + 0.9) / CYCLE)};1" dur="{CYCLE}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0;0;.95;0;0" keyTimes="{fmt(0)};{fmt(t / CYCLE)};{fmt((t + 0.04) / CYCLE)};{fmt((t + 0.9) / CYCLE)};1" dur="{CYCLE}s" repeatCount="indefinite"/></circle>')

        segs = []
        for k in range(s.length):
            frames = []
            for i in range(n):
                j = i + k
                f = i / (n - 1)
                frames.append((a_at(s, j), f))
                if d_at(s, j) > a_at(s, j) + 1e-9:
                    frames.append((d_at(s, j), f))
            frames = compress([(0.0, 0.0)] + frames + [(float(CYCLE), 1.0)])
            kts = ";".join(fmt(t / CYCLE) for t, _f in frames)
            kps = ";".join(f"{f:.4f}".rstrip("0").rstrip(".") or "0" for _t, f in frames)

            appear = s.born if k < BASE_LEN else s.eat_times[k - BASE_LEN]
            gone = a_at(s, n - 1 + k) + 0.05
            size = SIZE + 1 if k == 0 else max(SIZE - 0.14 * k, 7.5)
            half = size / 2
            fill = lerp(s.color, "#122856", min(k / MAX_LEN, 1) * 0.75) if k else lerp(s.color, "#ffffff", 0.18)
            ok = ";".join(fmt(v) for v in (0, appear / CYCLE, (appear + 0.03) / CYCLE, gone / CYCLE, (gone + 0.15) / CYCLE, 1))
            segs.append(
                f'<rect x="{-half:.1f}" y="{-half:.1f}" width="{size:.1f}" height="{size:.1f}" rx="{4 if k == 0 else 3}" fill="{fill}" opacity="0">'
                f'<animateMotion dur="{CYCLE}s" repeatCount="indefinite" calcMode="linear" keyPoints="{kps}" keyTimes="{kts}">'
                f'<mpath href="#p{s.sid}" xlink:href="#p{s.sid}"/></animateMotion>'
                f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{ok}" dur="{CYCLE}s" repeatCount="indefinite"/></rect>')
        bodies.append("<g>" + "".join(reversed(segs)) + "</g>")

    cells = []
    for c, week in enumerate(weeks):
        for day in week["contributionDays"]:
            r, level = day["weekday"], day["contributionLevel"]
            col = LEVEL_COLOR[level]
            x, y = PAD_X + c * PITCH, PAD_Y + r * PITCH
            te = eaten_at.get((c, r))
            if level == "NONE" or te is None:
                cells.append(f'<rect x="{x}" y="{y}" width="{SIZE}" height="{SIZE}" rx="3" fill="{col}"/>')
                continue
            rg0 = regrow0 + c / ncols * 1.8
            ks = ";".join(fmt(v) for v in (0, te / CYCLE, (te + 0.07) / CYCLE, (te + 0.5) / CYCLE, rg0 / CYCLE, (rg0 + 0.5) / CYCLE, 1))
            cells.append(
                f'<rect x="{x}" y="{y}" width="{SIZE}" height="{SIZE}" rx="3" fill="{col}">'
                f'<animate attributeName="fill" values="{col};{col};#39f5da;{EMPTY};{EMPTY};{col};{col}" keyTimes="{ks}" dur="{CYCLE}s" repeatCount="indefinite"/></rect>')

    total = cal["totalContributions"]
    label_x = PAD_X + 24 + len(f"{total:,}") * 13 + 150
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Animated contribution graph: snakes are born, hunt and grow as they eat {total:,} contributions from the last year.">
  <defs>{"".join(defs)}</defs>
  <rect width="{width}" height="{height}" rx="18" fill="{BACKGROUND}"/>
  <text x="{PAD_X}" y="34" style="font:400 22px Georgia,'Times New Roman',serif;fill:{INK}">{total:,} contributions</text>
  <text x="{label_x}" y="34" style="font:500 13px Consolas,'Courier New',monospace;fill:#344b76;letter-spacing:2px">LAST 12 MONTHS</text>
  <g>{"".join(cells)}</g>
  {"".join(rings)}
  {"".join(bodies)}
  <g transform="translate({width - PAD_X - 150} {height - 30})" style="font:500 11px Consolas,'Courier New',monospace;fill:#344b76">
    <text x="-34" y="9">less</text>
    <rect x="0" y="0" width="12" height="12" rx="3" fill="{LEVEL_COLOR['NONE']}"/><rect x="18" y="0" width="12" height="12" rx="3" fill="{LEVEL_COLOR['FIRST_QUARTILE']}"/><rect x="36" y="0" width="12" height="12" rx="3" fill="{LEVEL_COLOR['SECOND_QUARTILE']}"/><rect x="54" y="0" width="12" height="12" rx="3" fill="{LEVEL_COLOR['THIRD_QUARTILE']}"/><rect x="72" y="0" width="12" height="12" rx="3" fill="{LEVEL_COLOR['FOURTH_QUARTILE']}"/>
    <text x="94" y="9">more</text>
  </g>
</svg>
'''
    OUT.write_text(svg, encoding="utf-8")
    foods = sum(1 for v in grid.values() if v[0] != "NONE")
    print(f"wrote {OUT.name}: {len(svg) // 1024} KB, {len(snakes)} snakes, "
          f"{len(eaten_at)}/{foods} contributions eaten, cycle {CYCLE}s")


if __name__ == "__main__":
    main()
