"""Simulated phone -> PC sync import of 嫩 under "nen" into an isolated np-imed, and the same
preference learned by picks, side by side. Uses the worktree's dictsync (PYTHONPATH=src).
usage: probe_import.py <tmpdir> <fuzzy set>
"""
import json, os, socket, struct, subprocess, sys, time

from wxime.wtsync import dictpush as P
from wxime.wtsync import dictsync as D
from wxime.wtsync.pb import Msg, fint, fld, fstr

T, FUZZY = sys.argv[1], sys.argv[2]
SH = os.environ.get("WXV_NP_IMED_SH", os.path.expanduser("~/.local/share/np-imed/np-imed-live.sh"))
os.environ["WXV_DICT_STATE"] = os.path.join(T, "dictsync.json")
PHONE, ME, GID = 1111, 2222, 77


def rec(text, count, t, extra_count=None):
    b = text.encode()
    h = bytearray(D.HEAD)
    h[1] = len(b)
    struct.pack_into("<III", h, 3, count, t, count if extra_count is None else extra_count)
    struct.pack_into("<f", h, 35, 1.0)
    struct.pack_into("<f", h, 43, 1.0)
    return bytes(h) + b


def change(key, text, count, t, op=D.OP_PUT):
    return fld(1, fint(1, 1) + fint(2, op) + fstr(3, key) + fld(4, rec(text, count, t)) + fint(6, D.KIND_WORD))


def cloud(log):
    def call(sub, body):
        cur = Msg(body).int(2)
        e = log.get(cur + 1)
        if e is None:
            return fint(1, 0) + fint(3, cur) + fint(5, 0)
        return fint(1, 0) + fld(2, fint(1, cur + 1) + fint(2, PHONE) + fld(3, e)) + fint(3, cur + 1) + fint(5, 0)
    return call


def ask(sock, letters, then=None):
    s = socket.socket(socket.AF_UNIX); s.connect(sock); f = s.makefile("rw"); r = None
    for req in [{"op": "reset"}, {"op": "key", "s": letters}] + ([then] if then else []):
        f.write(json.dumps(req) + "\n"); f.flush(); r = json.loads(f.readline())
    s.close(); return r


def show(tag, sock, ud):
    time.sleep(1.5)  # np-imed re-reads appended lines about once a second
    c = ask(sock, "nen")["cands"][:6]
    rows = [l.rstrip("\n") for l in open(ud, encoding="utf-8") if l.startswith("nen\t")]
    pos = {ch: (c.index(ch) + 1 if ch in c else None) for ch in ("能", "嫩")}
    print(f"   {tag:34s} nen -> {' '.join(c)}   能#{pos['能']} 嫩#{pos['嫩']}   user_dict nen rows: {rows}")
    return c


def start(name):
    d = os.path.join(T, name); os.makedirs(d, exist_ok=True)
    ud = os.path.join(d, "user_dict.tsv")
    open(ud, "w").close()
    env = dict(os.environ, WXL_SOCK=os.path.join(d, "imed.sock"), IMED_LOG=os.path.join(d, "imed.log"),
               NP_USER_DICT=ud, WXL_FUZZY=FUZZY)
    subprocess.run([SH, "start"], env=env, check=True, capture_output=True)
    return env, ud


def stop(env):
    subprocess.run([SH, "stop"], env=env, capture_output=True)


def main():
    now = int(time.time())
    print(f"== native np-imed, fuzzy {FUZZY}")
    # 1) import: the phone learned 嫩 once, then again (count 2), then removed it
    env, ud = start("import")
    try:
        sock = env["WXL_SOCK"]
        show("before import", sock, ud)
        log = {1: change("nen", "嫩", 1, now)}
        D.sync_once(cloud(log), ME, GID, ud); show("after import count 1", sock, ud)
        log[2] = change("nen", "嫩", 2, now + 1)
        D.sync_once(cloud(log), ME, GID, ud); show("after import count 2", sock, ud)
        # an older, lower phone count must not lower ours (merge, not overwrite)
        log[3] = change("nen", "嫩", 1, now - 100)
        D.sync_once(cloud(log), ME, GID, ud); show("after stale import count 1", sock, ud)
        # the import must not be pushed back
        sent = []
        def pcall(sub, body):
            for it in Msg(Msg(body).bytes(2)).msgs(1):
                sent.append((it.str(3), D.parse_record(it.bytes(4))))
            return fint(1, 0)
        P.push_once(pcall, ME, GID, ud)
        print(f"   push after import: {sent}")
    finally:
        stop(env)
    # 2) learning by picks on this PC
    env, ud = start("learn")
    try:
        sock = env["WXL_SOCK"]
        for k in (1, 2):
            c = ask(sock, "nen")["cands"]
            r = ask(sock, "nen", {"op": "select", "i": c.index("嫩")})
            show(f"after local pick {k} ({r.get('commit')})", sock, ud)
    finally:
        stop(env)


if __name__ == "__main__":
    main()
