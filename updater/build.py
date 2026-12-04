"""Събира data/matches.json в data/site.json – всичко, което показва страницата."""
import json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
sys.path.insert(0, str(Path(__file__).resolve().parent))
import calc

DATA = Path(__file__).resolve().parent.parent / "data"
TZ = ZoneInfo("Europe/Sofia")          # както „Часова разлика“ в Настройки (зимно UTC+2, лятно UTC+3)
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)

def days(iso): return (datetime.fromisoformat(iso.replace("Z", "+00:00")) - EPOCH).total_seconds() / 86400
def from_days(d): return EPOCH + timedelta(days=d)
def local(d): return from_days(d).astimezone(TZ)
def r3(x): return None if x is None else round(x, 4)

def main(now=None):
    raw = json.loads((DATA / "matches.json").read_text())
    now = now or datetime.now(timezone.utc)
    ms = []
    for m in raw:
        if m["status"] not in ("FINISHED", "SCHEDULED"):
            continue
        ms.append({**m, "date": days(m["date"])})
    T = calc.build_teams(ms)
    now_d = (now - EPOCH).total_seconds() / 86400
    stat, teams, last5 = [], [], {}
    for t, d in sorted(T.items()):
        nxt = next((u for u in d["upcoming"] if u[0] > now_d - 2 / 24), None)     # [0] = дата
        if nxt:
            date, home, opp, mraw = nxt
            od = mraw.get("odds") or {}
            v = calc.team_view(T, t, opp if opp in T else None, (od.get("h"), od.get("d"), od.get("a")) if od else None)
            row = [t, d["league"], d["streak"], local(date).strftime("%Y-%m-%dT%H:%M"), "Дома" if home else "Гости",
                   od.get("d"), opp, r3(v["potential"]), r3(d["fair_odds"])]
        else:
            v = calc.team_view(T, t)
            row = [t, d["league"], d["streak"], None, "", None, "", r3(v["potential"]), r3(d["fair_odds"])]
        stat.append(row); teams.append([t, d["league"], d["streak"], d["played"], d["draws"]])
        l5 = []
        for date, gf, ga, home, opp in reversed(d["last5"]):
            l5.append(f'{local(date).strftime("%d.%m")} {"Д" if home else "Г"} {opp} {gf}:{ga}' + (" [Х]" if gf == ga else ""))
        last5[t] = l5
    broken = [[local(date).strftime("%Y-%m-%dT00:00"), t, lg, n] for date, t, lg, n in calc.broken_streaks(ms, 5)][:500]
    lg = {}
    for m in raw:
        if m["status"] == "FINISHED" and m.get("hg") is not None and m.get("ag") is not None:
            r = lg.setdefault(m["league"], [0, 0, "9", "0"])
            r[0] += 1; r[1] += m["hg"] == m["ag"]; r[2] = min(r[2], m["date"][:10]); r[3] = max(r[3], m["date"][:10])
    leagues = sorted(([k, v[0], v[1], round(100 * v[1] / v[0], 1), v[2], v[3]] for k, v in lg.items()), key=lambda x: -x[3])
    site = dict(meta=dict(upd=now.astimezone(TZ).strftime("%d.%m.%Y %H:%M"), matches=len(ms), teams=len(T)),
                stat=stat, teams=teams, broken=broken, last5=last5, leagues=leagues)
    (DATA / "site.json").write_text(json.dumps(site, ensure_ascii=False, separators=(",", ":")))
    print("site.json:", len(stat), "отбора,", len(broken), "счупени серии")

if __name__ == "__main__":
    main()
