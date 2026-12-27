#!/bin/bash
# Real WeChat kernel in a throwaway copy (empty user dict, no network, sync bridge off): pick 嫩 for "nen" twice.
set -e
L=$HOME/Loli/code/AI/HX-WXim/work/pe-kernel/loader
T=$(mktemp -d /tmp/hark-dll.XXXXXX)
d=$T/k; mkdir -p "$d/run"
trap 'WXL_SOCK=$d/imed.sock "$d/imed.sh" stop >/dev/null 2>&1 || true; rm -rf "$T"' EXIT
cp "$L/imed.sh" "$L/run.sh" "$L/wxl" "$d/"
[ -d "$L/run/imgcache" ] && cp -a "$L/run/imgcache" "$d/run/"
WXL_NET_BRIDGE= WXL_FUZZY="${1:-z_zh,c_ch,s_sh,an_ang,en_eng,in_ing,ian_iang,uan_uang}" WXL_SOCK=$d/imed.sock IMED_LOG=$d/imed.log "$d/imed.sh" start >/dev/null
python3 - "$d/imed.sock" <<'PY'
import json, socket, sys, time
def ask(w, then=None):
    s = socket.socket(socket.AF_UNIX); s.connect(sys.argv[1]); f = s.makefile("rw"); r = None
    for req in [{"op": "reset"}, {"op": "key", "s": w}] + ([then] if then else []):
        f.write(json.dumps(req) + "\n"); f.flush(); r = json.loads(f.readline())
    s.close(); return r
def show(tag):
    c = ask("nen")["cands"][:6]
    print(f"   DLL {tag:22s} nen -> {' '.join(c)}   能#{c.index('能')+1 if '能' in c else None} 嫩#{c.index('嫩')+1 if '嫩' in c else None}")
show("before")
for k in (1, 2):
    c = ask("nen")["cands"]; r = ask("nen", {"op": "select", "i": c.index("嫩")}); time.sleep(0.5)
    show(f"after pick {k} ({r.get('commit')})")
PY
