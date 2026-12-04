"""Прави нови кодове за активация: python3 updater/gen_codes.py 5
Кодовете се показват само тук. В data/codes.json се пазят единствено хешовете им.
За да спреш код, изтрий реда с неговия хеш от data/codes.json (при следващото отваряне спира да важи)."""
import hashlib, json, os, secrets, sys
A = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
path = "data/codes.json"
d = json.load(open(path)) if os.path.exists(path) else {"h": []}
n = int(sys.argv[1]) if len(sys.argv) > 1 else 1
for _ in range(n):
    c = "".join(secrets.choice(A) for _ in range(12))
    d["h"].append(hashlib.sha256(c.encode()).hexdigest())
    print(c[:4] + "-" + c[4:8] + "-" + c[8:])
json.dump(d, open(path, "w"), indent=1)
