"""Isolated np-imed probe for "nen": candidate order under several fuzzy sets and user dicts.

Runs its own np-imed (own socket, own user_dict copy) through the live launcher; never touches the
real daemon, socket or user_dict.tsv.
usage: probe_nen.py <tmpdir>
"""
import json, os, shutil, socket, subprocess, sys, time

T = sys.argv[1]
SH = os.environ.get("WXV_NP_IMED_SH", os.path.expanduser("~/.local/share/np-imed/np-imed-live.sh"))
REAL = os.path.expanduser("~/.local/share/np-imed/user_dict.tsv")
NOW = int(time.time())


def ask(sock, letters):
    s = socket.socket(socket.AF_UNIX)
    s.connect(sock)
    f = s.makefile("rw")
    r = None
    for req in ({"op": "reset"}, {"op": "key", "s": letters}):
        f.write(json.dumps(req) + "\n"); f.flush()
        r = json.loads(f.readline())
    s.close()
    return r


def run(name, fuzzy, dict_lines=None, copy_real=False, words=("nen", "neng")):
    d = os.path.join(T, name)
    os.makedirs(d, exist_ok=True)
    ud = os.path.join(d, "user_dict.tsv")
    if copy_real:
        shutil.copy(REAL, ud)  # read-only copy of the real dict
    else:
        with open(ud, "w") as f:
            f.writelines(dict_lines or [])
    env = dict(os.environ, WXL_SOCK=os.path.join(d, "imed.sock"), IMED_LOG=os.path.join(d, "imed.log"),
               NP_USER_DICT=ud)
    if fuzzy is None:
        env.pop("WXL_FUZZY", None)
    else:
        env["WXL_FUZZY"] = fuzzy
    subprocess.run([SH, "start"], env=env, check=True, capture_output=True)
    try:
        out = {}
        for w in words:
            c = ask(env["WXL_SOCK"], w)["cands"]
            out[w] = c[:9]
        log = open(env["IMED_LOG"]).read()
        fz = [l for l in log.splitlines() if "fuzzy" in l]
        print(f"== {name}  ({fz[0].strip() if fz else ''})")
        for w, c in out.items():
            pos = {ch: (c.index(ch) + 1 if ch in c else None) for ch in ("能", "嫩")}
            print(f"   {w:5s} -> {' '.join(c)}   能#{pos['能']} 嫩#{pos['嫩']}")
        return out
    finally:
        subprocess.run([SH, "stop"], env=env, capture_output=True)


if __name__ == "__main__":
    which = sys.argv[2:] or ["all"]
    run("A_default_fuzzy_empty_dict", None)
    run("B_ui_default_fuzzy_empty_dict", "z_zh,c_ch,s_sh,an_ang,en_eng,in_ing,ian_iang,uan_uang")
    run("C_no_en_eng_empty_dict", "z_zh,c_ch,s_sh,an_ang,in_ing,ian_iang,uan_uang")
    run("D_fuzzy_none_empty_dict", "none")
    run("E_ui_default_fuzzy_real_dict_copy", "z_zh,c_ch,s_sh,an_ang,en_eng,in_ing,ian_iang,uan_uang", copy_real=True)
    old = "nen\t嫩\t1\t1796728245\n"
    run("F_ui_fuzzy_nen_old_count1", "z_zh,c_ch,s_sh,an_ang,en_eng,in_ing,ian_iang,uan_uang", [old])
    run("G_ui_fuzzy_nen_fresh_count1", "z_zh,c_ch,s_sh,an_ang,en_eng,in_ing,ian_iang,uan_uang",
        [f"nen\t嫩\t1\t{NOW}\n"])
    run("H_ui_fuzzy_nen_fresh_count3", "z_zh,c_ch,s_sh,an_ang,en_eng,in_ing,ian_iang,uan_uang",
        [f"nen\t嫩\t3\t{NOW}\n"])
