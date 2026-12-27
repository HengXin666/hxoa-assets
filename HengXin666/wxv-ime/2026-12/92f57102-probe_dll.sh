#!/bin/bash
# Reference: the real WeChat kernel (DLL loader) in a throwaway copy (fresh fake C:\, empty user dict,
# no network namespace, sync bridge off). Prints the "nen"/"neng" candidates under two fuzzy sets.
set -e
L=$HOME/Loli/code/AI/HX-WXim/work/pe-kernel/loader
T=$(mktemp -d /tmp/hark-dll.XXXXXX)
trap 'for d in "$T"/*/; do WXL_SOCK=$d/imed.sock "$d/imed.sh" stop >/dev/null 2>&1 || true; done; rm -rf "$T"' EXIT
probe() {
  local name=$1 fz=$2 d=$T/$1
  mkdir -p "$d/run"
  cp "$L/imed.sh" "$L/run.sh" "$L/wxl" "$d/"
  [ -d "$L/run/imgcache" ] && cp -a "$L/run/imgcache" "$d/run/"
  WXL_NET_BRIDGE= WXL_FUZZY=$fz WXL_SOCK=$d/imed.sock IMED_LOG=$d/imed.log "$d/imed.sh" start >/dev/null
  python3 - "$d/imed.sock" "$name" <<'PY'
import json, socket, sys
def ask(sock, w):
    s = socket.socket(socket.AF_UNIX); s.connect(sock); f = s.makefile("rw"); r = None
    for req in ({"op": "reset"}, {"op": "key", "s": w}):
        f.write(json.dumps(req) + "\n"); f.flush(); r = json.loads(f.readline())
    s.close(); return r.get("cands", [])[:9]
print("== DLL", sys.argv[2])
for w in ("nen", "neng"):
    c = ask(sys.argv[1], w)
    pos = {ch: (c.index(ch) + 1 if ch in c else None) for ch in ("能", "嫩")}
    print(f"   {w:5s} -> {' '.join(c)}   能#{pos['能']} 嫩#{pos['嫩']}")
PY
  WXL_SOCK=$d/imed.sock "$d/imed.sh" stop >/dev/null 2>&1 || true
}
probe ui_default_fuzzy "z_zh,c_ch,s_sh,an_ang,en_eng,in_ing,ian_iang,uan_uang"
probe fuzzy_none none
probe en_eng_only en_eng
