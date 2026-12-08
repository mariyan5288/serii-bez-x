"""Изпраща известие през ntfy.sh за серии, които току-що са счупени с Х. Ползва NTFY_TOPIC (по желание)."""
import json, os, sys, urllib.request

MIN = int(os.environ.get("NTFY_MIN", "7"))
topic = os.environ.get("NTFY_TOPIC", "").strip()
if not topic:
    print("NTFY_TOPIC не е зададен – без известия"); sys.exit(0)
if os.environ.get("NTFY_TEST") == "true":
    raw = os.environ.get("NTFY_TOPIC", "")
    print("диагностика: дължина на темата", len(topic), "(в секрета", len(raw), "знака); интервали/нови редове:", raw != raw.strip() or any(c.isspace() for c in raw),
          "; само малки латински букви, цифри и тире:", all(c.islower() or c.isdigit() or c == "-" for c in topic if c.isascii()) and topic.isascii())
    req = urllib.request.Request("https://ntfy.sh/" + topic, data="Тест: известията работят.".encode("utf-8"), headers={"Title": "Test", "Priority": "high"})
    r = urllib.request.urlopen(req, timeout=20); print("ntfy отговор:", r.status, r.read(120).decode("utf-8", "ignore")[:0]); print("пробното известие е изпратено"); sys.exit(0)
try:
    old = json.load(open(sys.argv[1], encoding="utf-8"))
except Exception:
    print("няма стар файл – без известия (първо пускане)"); sys.exit(0)
new = json.load(open("data/site.json", encoding="utf-8"))
seen = {tuple(x[:2]) for x in old.get("broken", [])}
own = {t.strip().lower() for t in os.environ.get("NTFY_TEAMS", "").split("|") if t.strip()}
fresh = [x for x in new.get("broken", []) if tuple(x[:2]) not in seen and ((x[1].lower() in own) if own else x[3] >= MIN)]
fresh.sort(key=lambda x: -x[3])
print("нови счупени серии:", len(fresh))
if not fresh:
    sys.exit(0)
body = "\n".join(("★ " if x[1].lower() in own else "") + f"{x[1]} ({x[2]}): Х след {x[3]} мача" for x in fresh[:15])
prio = "high" if any(x[1].lower() in own for x in fresh) else "default"
req = urllib.request.Request("https://ntfy.sh/" + topic, data=body.encode("utf-8"),
                             headers={"Title": "Счупена серия (твой отбор)" if own else "Draw streaks broken", "Priority": prio})
urllib.request.urlopen(req, timeout=20).read()
print("известието е изпратено")
