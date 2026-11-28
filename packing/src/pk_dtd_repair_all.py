"""Complete repair around a known DTS: for every choice of r rulers to remove, run
`pk_dtd.exe repair n k M fixed.json r [count|first]` on the remaining n-r rulers.

usage: python pk_dtd_repair_all.py SOLFILE n k M r --out RESULTS.jsonl [--cpu 60] [--start 0] [--stop N]
           [--mode count|first] [--procs 1] [--index 0] [--wall SECONDS] [--solutions FILE] [--skip-done]
SOLFILE: .jsonl (one solution per line) or .json ({"rulers":...}, a list, or {"dts":[...]} as in lit\\dts_incumbents.json);
the --index-th object with matching n,k is used. Choices are itertools.combinations(range(n), r) in order;
choice indices [start, stop) are run, each with PK_CPU = --cpu CPU-seconds. One JSON line per choice goes to --out:
{"choice", "removed" (indices), "removed_rulers", "M", "r", "completions", "nodes", "cpu", "complete", "infeasible"}.
Completed sets are written by pk_dtd.exe to --solutions (default packing\\results\\dtd_repair_solutions.jsonl).
Resume: --start <next index>, or --skip-done to skip choices already present in --out.
"""
import argparse, itertools, json, os, re, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXE = os.path.join(ROOT, "bin", "pk_dtd.exe")
TMP = os.path.join(ROOT, "logs", "dtd_repair_tmp")


def load_solution(path, n, k, index):
    objs = []
    if path.lower().endswith(".jsonl"):
        objs = [json.loads(l) for l in open(path, encoding="utf-8-sig") if l.strip()]
    else:
        d = json.load(open(path, encoding="utf-8-sig"))
        if isinstance(d, dict) and "dts" in d:
            objs = d["dts"]
        elif isinstance(d, dict):
            objs = [d]
        else:
            objs = d
    match = [o for o in objs if o.get("n", n) == n and o.get("k", k) == k and len(o["rulers"]) == n]
    if len(match) <= index:
        sys.exit("no solution with n=%d k=%d (index %d) in %s" % (n, k, index, path))
    return match[index]["rulers"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sol"); ap.add_argument("n", type=int); ap.add_argument("k", type=int)
    ap.add_argument("M", type=int); ap.add_argument("r", type=int)
    ap.add_argument("--out", required=True); ap.add_argument("--cpu", type=float, default=60)
    ap.add_argument("--start", type=int, default=0); ap.add_argument("--stop", type=int, default=None)
    ap.add_argument("--mode", choices=["count", "first"], default="count")
    ap.add_argument("--procs", type=int, default=1); ap.add_argument("--index", type=int, default=0)
    ap.add_argument("--wall", type=float, default=None)
    ap.add_argument("--solutions", default=os.path.join(ROOT, "results", "dtd_repair_solutions.jsonl"))
    ap.add_argument("--skip-done", action="store_true")
    a = ap.parse_args()
    rulers = load_solution(a.sol, a.n, a.k, a.index)
    choices = list(itertools.combinations(range(a.n), a.r))
    stop = len(choices) if a.stop is None else min(a.stop, len(choices))
    done = set()
    if a.skip_done and os.path.exists(a.out):
        done = {json.loads(l)["choice"] for l in open(a.out) if l.strip()}
    todo = [c for c in range(a.start, stop) if c not in done]
    os.makedirs(TMP, exist_ok=True)
    print("solution rulers:", rulers, "choices %d, running %d" % (len(choices), len(todo)), flush=True)
    running = []
    tag = "%d_%d_%d_%d_%d" % (a.n, a.k, a.M, a.r, os.getpid())

    def finish(p, c, fh, logp, fixp):
        fh.close()
        txt = open(logp).read()
        m = re.search(r"summary repair .*completions=(\d+) nodes=(\d+) complete=(\d) infeasible=(\d) fixed_scope=(\d+) seconds=([\d.]+)", txt)
        rem = list(choices[c])
        rec = {"choice": c, "removed": rem, "removed_rulers": [rulers[i] for i in rem], "M": a.M, "r": a.r}
        if m:
            rec.update(completions=int(m.group(1)), nodes=int(m.group(2)), cpu=float(m.group(6)),
                       complete=int(m.group(3)), infeasible=int(m.group(4)))
        else:
            rec.update(error=txt.strip()[-300:], rc=p.returncode)
        with open(a.out, "a") as f:
            f.write(json.dumps(rec) + "\n")
        print(json.dumps(rec), flush=True)
        os.remove(logp); os.remove(fixp)

    for c in todo:
        while len(running) >= a.procs:
            for item in running[:]:
                if item[0].poll() is not None:
                    finish(*item); running.remove(item)
            time.sleep(0.2)
        fixed = [rulers[i] for i in range(a.n) if i not in choices[c]]
        fixp = os.path.join(TMP, "fixed_%s_%d.json" % (tag, c))
        logp = os.path.join(TMP, "out_%s_%d.txt" % (tag, c))
        json.dump({"rulers": fixed}, open(fixp, "w"))
        env = dict(os.environ, PK_CPU=str(a.cpu), PK_OUT=a.solutions)
        if a.wall:
            env["PK_WALL"] = str(a.wall)
        fh = open(logp, "w")
        p = subprocess.Popen([EXE, "repair", str(a.n), str(a.k), str(a.M), fixp, str(a.r), a.mode], stdout=fh,
                             stderr=subprocess.STDOUT, env=env)
        running.append((p, c, fh, logp, fixp))
    for item in running:
        item[0].wait(); finish(*item)


if __name__ == "__main__":
    main()
