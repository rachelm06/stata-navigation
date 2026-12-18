import heapq, json
from pathlib import Path
from math import sqrt

_EW = {
    tuple(sorted(("A", "B"))): 2.0,
    tuple(sorted(("B", "C"))): 2.0,
    tuple(sorted(("C", "D"))): sqrt(5),
    tuple(sorted(("D", "E"))): sqrt(5),
    tuple(sorted(("E", "F"))): 2.0,
    tuple(sorted(("F", "I"))): sqrt(2),
    tuple(sorted(("F", "J"))): 2.0,
    tuple(sorted(("F", "G"))): sqrt(5),
    tuple(sorted(("G", "H"))): 2.0,
    tuple(sorted(("I", "K"))): sqrt(2),
    tuple(sorted(("I", "J"))): sqrt(2),
    tuple(sorted(("K", "L"))): sqrt(5),
    tuple(sorted(("J", "L"))): sqrt(5),
    tuple(sorted(("L", "M"))): 2.0,
    tuple(sorted(("M", "N"))): sqrt(5),
    tuple(sorted(("M", "O"))): sqrt(10),
    tuple(sorted(("N", "O"))): sqrt(5),
    tuple(sorted(("O", "P"))): 2.0,
    tuple(sorted(("P", "Q"))): sqrt(5),
    tuple(sorted(("P", "R"))): 2.0,
    tuple(sorted(("R", "Q"))): 1.0,
    tuple(sorted(("Q", "S"))): sqrt(2),
    tuple(sorted(("S", "T"))): sqrt(5),
    tuple(sorted(("N", "U"))): sqrt(2),
    tuple(sorted(("U", "V"))): sqrt(2),
    tuple(sorted(("V", "W"))): sqrt(5),
    tuple(sorted(("V", "X"))): sqrt(5),
    tuple(sorted(("X", "Y"))): sqrt(10),
    tuple(sorted(("Y", "Z"))): sqrt(2),
    tuple(sorted(("M", "HH"))): 4.0,
    tuple(sorted(("HH", "AA"))): 2.0,
    tuple(sorted(("AA", "FF"))): 1.0,
    tuple(sorted(("FF", "BB"))): 1.0,
    tuple(sorted(("BB", "CC"))): sqrt(2),
    tuple(sorted(("CC", "DD"))): sqrt(2),
    tuple(sorted(("DD", "EE"))): sqrt(5),
    tuple(sorted(("FF", "GG"))): 2.0,
}
_ADJ = {
    "A": ["B"],
    "B": ["A", "C"],
    "C": ["B", "D"],
    "D": ["C", "E"],
    "E": ["D", "F"],
    "F": ["E", "I", "J", "G"],
    "G": ["F", "H"],
    "H": ["G"],
    "I": ["F", "K", "J"],
    "J": ["F", "I", "L"],
    "K": ["I", "L"],
    "L": ["J", "K", "M"],
    "M": ["L", "N", "O", "HH"],
    "N": ["M", "O", "U"],
    "O": ["M", "N", "P"],
    "P": ["O", "Q", "R"],
    "Q": ["P", "R", "S"],
    "R": ["P", "Q"],
    "S": ["Q", "T"],
    "T": ["S"],
    "U": ["N", "V"],
    "V": ["U", "W", "X"],
    "W": ["V"],
    "X": ["V", "Y"],
    "Y": ["X", "Z"],
    "Z": ["Y"],
    "AA": ["HH", "FF"],
    "BB": ["FF", "CC"],
    "CC": ["BB", "DD"],
    "DD": ["CC", "EE"],
    "EE": ["DD"],
    "FF": ["AA", "BB", "GG"],
    "GG": ["FF"],
    "HH": ["M", "AA"],
}
DESTS = json.loads(Path(__file__).with_name("destinations.json").read_text())


def _build():
    g = {n: [] for n in _ADJ}
    seen = set()
    for u, nb in _ADJ.items():
        for v in nb:
            k = tuple(sorted((u, v)))
            if k in seen:
                continue
            seen.add(k)
            w = _EW.get(k, 1.0)
            g[u].append((v, w))
            g.setdefault(v, []).append((u, w))
    return g


GR = _build()


def sp(s, g):
    if s == g:
        return [s], 0.0
    d = {n: float("inf") for n in GR}
    p = {n: None for n in GR}
    d[s] = 0.0
    pq = [(0.0, s)]
    while pq:
        dd, u = heapq.heappop(pq)
        if u == g:
            break
        if dd > d[u]:
            continue
        for v, w in GR[u]:
            nd = dd + w
            if nd < d[v]:
                d[v] = nd
                p[v] = u
                heapq.heappush(pq, (nd, v))
    if d[g] == float("inf"):
        raise ValueError(f"No path {s}->{g}")
    path, c = [], g
    while c is not None:
        path.append(c)
        c = p[c]
    return list(reversed(path)), d[g]


EB = {
    ("A", "B"): 180,
    ("B", "A"): 0,
    ("B", "C"): 180,
    ("C", "B"): 0,
    ("C", "D"): 135,
    ("D", "C"): 315,
    ("D", "E"): 135,
    ("E", "D"): 315,
    ("E", "F"): 90,
    ("F", "E"): 270,
    ("F", "G"): 135,
    ("G", "F"): 315,
    ("G", "H"): 180,
    ("H", "G"): 0,
    ("F", "I"): 45,
    ("I", "F"): 225,
    ("F", "J"): 90,
    ("J", "F"): 270,
    ("I", "J"): 135,
    ("J", "I"): 315,
    ("I", "K"): 45,
    ("K", "I"): 225,
    ("J", "L"): 45,
    ("L", "J"): 225,
    ("K", "L"): 135,
    ("L", "K"): 315,
    ("L", "M"): 90,
    ("M", "L"): 270,
    ("M", "N"): 45,
    ("N", "M"): 225,
    ("M", "O"): 90,
    ("O", "M"): 270,
    ("N", "O"): 135,
    ("O", "N"): 315,
    ("O", "P"): 90,
    ("P", "O"): 270,
    ("P", "Q"): 45,
    ("Q", "P"): 225,
    ("P", "R"): 90,
    ("R", "P"): 270,
    ("Q", "R"): 180,
    ("R", "Q"): 0,
    ("Q", "S"): 45,
    ("S", "Q"): 225,
    ("S", "T"): 315,
    ("T", "S"): 135,
    ("N", "U"): 45,
    ("U", "N"): 225,
    ("U", "V"): 45,
    ("V", "U"): 225,
    ("V", "W"): 315,
    ("W", "V"): 135,
    ("V", "X"): 45,
    ("X", "V"): 225,
    ("X", "Y"): 45,
    ("Y", "X"): 225,
    ("Y", "Z"): 225,
    ("Z", "Y"): 45,
    ("M", "HH"): 180,
    ("HH", "M"): 0,
    ("HH", "AA"): 270,
    ("AA", "HH"): 90,
    ("AA", "FF"): 270,
    ("FF", "AA"): 90,
    ("FF", "GG"): 270,
    ("GG", "FF"): 90,
    ("FF", "BB"): 180,
    ("BB", "FF"): 0,
    ("BB", "CC"): 225,
    ("CC", "BB"): 45,
    ("CC", "DD"): 225,
    ("DD", "CC"): 45,
    ("DD", "EE"): 225,
    ("EE", "DD"): 45,
}
OD = {"n": 0, "e": 90, "s": 180, "w": 270}
LM = {
    "A": "the Schwartzmann exit doors",
    "B": "the H elevators",
    "C": "the exit to Building 34",
    "E": "Classroom 32-123",
    "F": "the main hallway intersection",
    "G": "the corridor toward Alumni Wang",
    "H": "the Alumni Wang exit",
    "I": "Classroom 32-124",
    "J": "Classroom 32-141",
    "L": "Classroom 32-144",
    "M": "the staircase",
    "N": "Dean's Beans",
    "O": "Classroom 32-155",
    "P": "the ground floor restrooms",
    "Q": "Forbes Family Cafe",
    "R": "the Hockfield exit",
    "U": "the hallway toward Gates Tower",
    "V": "the Gates Tower junction",
    "W": "the Gates elevators",
    "Y": "the Vassar Street exit",
    "HH": "the parking lot elevators",
    "AA": "Classroom 32-044",
    "BB": "Classroom 32-082",
    "CC": "Classroom 32-081",
    "FF": "the basement men's restroom",
    "GG": "the basement women's restroom",
}


def _turn(ub, tb):
    d = (tb - ub) % 360
    if d <= 30 or d >= 330:
        return "continue forward"
    if d <= 75:
        return "turn slightly right"
    if d <= 120:
        return "turn right"
    if d <= 165:
        return "turn sharp right"
    if d <= 195:
        return "turn around"
    if d <= 240:
        return "turn sharp left"
    if d <= 285:
        return "turn left"
    return "turn slightly left"


def _fc(a, b):
    gr = set(chr(ord("A") + i) for i in range(26))
    bm = {"AA", "BB", "CC", "DD", "EE", "FF", "GG", "HH"}
    if a in gr and b in bm:
        return "downstairs"
    if a in bm and b in gr:
        return "upstairs"
    return None


def directions(cur, orient, dest):
    if cur == dest:
        lm = LM.get(dest)
        return {
            "arrived": True,
            "destination": DESTS[dest],
            "total_steps": 0,
            "instruction": f"You have arrived at {lm}!" if lm else "You have arrived!",
            "steps": [],
        }
    path, dist = sp(cur, dest)
    steps = []
    co = orient.lower()
    for i in range(len(path) - 1):
        fn, tn = path[i], path[i + 1]
        fc = _fc(fn, tn)
        lm = LM.get(tn)
        ek = (fn, tn)
        t = (
            _turn(OD.get(co, co) if isinstance(co, str) else co, EB[ek])
            if ek in EB
            else "continue forward"
        )
        if fc == "downstairs":
            tx = f"{t.capitalize()}, then take the stairs down"
            if lm:
                tx += f" toward {lm}"
            tx += "."
        elif fc == "upstairs":
            tx = f"{t.capitalize()}, then take the stairs up"
            if lm:
                tx += f" toward {lm}"
            tx += "."
        elif t == "continue forward":
            tx = (
                f"Continue forward until you reach {lm}." if lm else "Continue forward."
            )
        else:
            tx = (
                f"{t.capitalize()} and continue until you reach {lm}."
                if lm
                else f"{t.capitalize()} and continue forward."
            )
        steps.append({"step": i + 1, "instruction": tx, "turn": t, "floor_change": fc})
        if ek in EB:
            co = EB[ek]
    return {
        "arrived": False,
        "destination": DESTS.get(dest, dest),
        "total_steps": len(steps),
        "next_instruction": steps[0]["instruction"] if steps else "",
        "steps": steps,
    }
