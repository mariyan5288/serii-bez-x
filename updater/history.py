"""Най-дълги серии без равенство през последните 3 завършени сезона (football-data.co.uk).
Записва data/history.json. Пуска се рядко (кешира се), защото миналите сезони не се променят."""
import json, sys, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch as F

MAIN = {"E0": "Premier League", "E1": "Championship", "D1": "Bundesliga", "SP1": "La Liga", "I1": "Serie A",
        "F1": "Ligue 1", "N1": "Eredivisie", "P1": "Primeira Liga", **F.CO_UK_MAIN}

def longest(games):
    """games: [(date, draw)] -> (серия, от, до) най-дългата поредица без равенство."""
    best = (0, None, None); run = 0; start = None; last = None
    for d, draw in sorted(games):
        if draw:
            run = 0; start = None
        else:
            if run == 0: start = d
            run += 1; last = d
            if run > best[0]: best = (run, start, last)
    return best

def compute(rows_by_league):
    """rows_by_league: {лига: [(дата, домакин, гост, гг, гг2)]} -> списък [отбор, лига, серия, от, до]."""
    out = []
    for lg, rows in rows_by_league.items():
        per = {}
        for d, h, a, hg, ag in rows:
            per.setdefault(h, []).append((d, hg == ag)); per.setdefault(a, []).append((d, hg == ag))
        for t, g in per.items():
            n, s, e = longest(g)
            if n: out.append([t, lg, n, s, e])
    out.sort(key=lambda x: -x[2])
    return out

def parse_main(raw, tz="Europe/London"):
    res = []
    for r in F.read_csv(raw):
        dt = F.parse_date(r.get("Date", ""), "", tz)
        h, a = (r.get("HomeTeam") or "").strip(), (r.get("AwayTeam") or "").strip()
        try: hg, ag = int(float(r["FTHG"])), int(float(r["FTAG"]))
        except Exception: continue
        if dt and h and a: res.append((dt.strftime("%Y-%m-%d"), h, a, hg, ag))
    return res

def parse_new(raw):
    """new/XXX.csv съдържа много сезони. Връща последните 3 пред най-новия."""
    rows = [r for r in F.read_csv(raw) if r.get("Date") and r.get("Season")]
    seasons = sorted({r["Season"] for r in rows}, key=lambda s: s.split("/")[0])
    use = set(seasons[-4:-1])                                  # без най-новия (текущия) сезон
    res = []
    for r in rows:
        if r["Season"] not in use: continue
        dt = F.parse_date(r["Date"], "", "UTC")
        try: hg, ag = int(float(r["HG"])), int(float(r["AG"]))
        except Exception: continue
        h, a = (r.get("Home") or "").strip(), (r.get("Away") or "").strip()
        if dt and h and a: res.append((dt.strftime("%Y-%m-%d"), h, a, hg, ag))
    return res, sorted(use)

def main():
    if "--if-old" in sys.argv:
        try:
            old = json.loads((F.DATA / "history.json").read_text(encoding="utf-8"))
            age = (datetime.now(timezone.utc) - datetime.fromisoformat(old["upd"].replace("Z", "+00:00"))).days
            if age < 25 and old.get("rows"):
                print(f"history.json е на {age} дни – пропускам"); return
        except Exception:
            pass
    now = datetime.now(timezone.utc); y = now.year if now.month >= 7 else now.year - 1
    codes = [f"{(y - k) % 100:02d}{(y - k + 1) % 100:02d}" for k in (1, 2, 3)]
    labels = [f"{y - k}/{str(y - k + 1)[2:]}" for k in (3, 2, 1)]
    pool = ThreadPoolExecutor(max_workers=6)
    def g(u):
        try: return F.get(u)
        except Exception as e: return e
    jobs = {(c, code): pool.submit(g, f"https://www.football-data.co.uk/mmz4281/{code}/{c}.csv") for c in MAIN for code in codes}
    newj = {c: pool.submit(g, f"https://www.football-data.co.uk/new/{c}.csv") for c in F.CO_UK_NEW}
    by = {}; report = {}
    for (c, code), fu in jobs.items():
        raw = fu.result(); lg = MAIN[c]
        if raw is None or isinstance(raw, Exception): report[f"{lg} {code}"] = "няма"; continue
        try: by.setdefault(lg, []).extend(parse_main(raw))
        except Exception as e: report[f"{lg} {code}"] = f"грешка {e}"
    for c, fu in newj.items():
        raw = fu.result(); lg = F.CO_UK_NEW[c]
        if raw is None or isinstance(raw, Exception): report[lg] = "няма"; continue
        try:
            rows, ss = parse_new(raw); by.setdefault(lg, []).extend(rows); report[lg] = "сезони " + ",".join(ss)
        except Exception as e: report[lg] = f"грешка {e}"
    allr = compute(by)
    if not allr:
        print("Няма данни – history.json не се променя"); return
    top = allr[:100]
    per_lg = {}
    for r in allr:
        per_lg.setdefault(r[1], [])
        if len(per_lg[r[1]]) < 15: per_lg[r[1]].append(r)
    seen = {tuple(r[:2]) for r in top}
    rows = top + [r for v in per_lg.values() for r in v if tuple(r[:2]) not in seen]
    rows.sort(key=lambda x: -x[2])
    out = dict(upd=now.strftime("%Y-%m-%dT%H:%M:%SZ"), seasons=labels, rows=rows, leagues=len(by),
               matches=sum(len(v) for v in by.values()), report=report)
    (F.DATA / "history.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    print(f"history.json: {len(rows)} реда, лиги {len(by)}, мача {out['matches']}, пропуснати: {[k for k,v in report.items() if v=='няма'][:10]}")

if __name__ == "__main__":
    main()
