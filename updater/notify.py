"""Изпраща известие през ntfy.sh за серии, които току-що са счупени с Х. Ползва NTFY_TOPIC (по желание)."""
import json, os, sys, urllib.request

MIN = int(os.environ.get("NTFY_MIN", "7"))
topic = os.environ.get("NTFY_TOPIC", "").strip()
if not topic:
    print("NTFY_TOPIC не е зададен – без известия"); sys.exit(0)
try:
    old = json.load(open(sys.argv[1], encoding="utf-8"))
except Exception:
    print("няма стар файл – без известия (първо пускане)"); sys.exit(0)
new = json.load(open("data/site.json", encoding="utf-8"))
seen = {tuple(x[:2]) for x in old.get("broken", [])}
fresh = [x for x in new.get("broken", []) if tuple(x[:2]) not in seen and x[3] >= MIN]
fresh.sort(key=lambda x: -x[3])
print("нови счупени серии:", len(fresh))
if not fresh:
    sys.exit(0)
body = "\n".join(f"{x[1]} ({x[2]}): Х след {x[3]} мача" for x in fresh[:15])
req = urllib.request.Request("https://ntfy.sh/" + topic, data=body.encode("utf-8"),
                             headers={"Title": "Draw streaks broken"})
urllib.request.urlopen(req, timeout=20).read()
print("известието е изпратено")
