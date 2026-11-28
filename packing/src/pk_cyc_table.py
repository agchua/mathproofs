"""Batch driver: optimal-code tables for cyclic difference packings with pk_cyc (first witness per v, CPU limit).

usage: python pk_cyc_table.py k v_from v_to cpu_limit nproc outdir [--seed S] [--retry-notfound]
  e.g. python src\\pk_cyc_table.py 5 182 257 300 2 results\\ext

For every v in [v_from, v_to] without a record in <outdir>\\table_k<k>.jsonl: run
  bin\\pk_cyc.exe v k <seed+v> 1e9 <witness file> <cpu_limit> 1
(stop at the first witness or after cpu_limit CPU-seconds of search; the enumeration is extra), verify the witness with
verify\\pk_verify.py, append one JSON record, and rewrite <outdir>\\table_k<k>.md from all records.
Resumable and safe to kill: a record is appended only after its run finished and was checked; every run writes
files tagged with a fresh run id, so leftovers of killed runs are ignored. The child processes are put in a Windows job
object that is closed (killing them) when this driver dies. "Not found" always means "not found within the limit".
--retry-notfound: rerun v whose last record is "not found" with a smaller CPU limit than the current one.
"""
import ctypes
import json
import os
import re
import subprocess
import sys
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXE = ROOT / "bin" / "pk_cyc.exe"
VERIFY = ROOT / "verify" / "pk_verify.py"
lock = threading.Lock()


def job_object():
    """Kill-on-close job object so that children die with the driver (best effort)."""
    try:
        k32 = ctypes.windll.kernel32
        job = k32.CreateJobObjectW(None, None)

        class BASIC(ctypes.Structure):
            _fields_ = [("a", ctypes.c_int64), ("b", ctypes.c_int64), ("LimitFlags", ctypes.c_uint32),
                        ("c", ctypes.c_size_t), ("d", ctypes.c_size_t), ("e", ctypes.c_uint32),
                        ("f", ctypes.c_size_t), ("g", ctypes.c_uint32), ("h", ctypes.c_uint32)]

        class IOC(ctypes.Structure):
            _fields_ = [("x", ctypes.c_uint64 * 6)]

        class EXT(ctypes.Structure):
            _fields_ = [("Basic", BASIC), ("Io", IOC), ("p", ctypes.c_size_t), ("q", ctypes.c_size_t),
                        ("r", ctypes.c_size_t), ("s", ctypes.c_size_t)]

        info = EXT()
        info.Basic.LimitFlags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        if not k32.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info)):
            return None
        return job
    except Exception:
        return None


JOB = job_object()


def attach(proc):
    if JOB:
        try:
            h = ctypes.windll.kernel32.OpenProcess(0x1F0FFF, False, proc.pid)
            ctypes.windll.kernel32.AssignProcessToJobObject(JOB, h)
            ctypes.windll.kernel32.CloseHandle(h)
        except Exception:
            pass


def load(jl):
    recs = {}
    if jl.exists():
        for line in jl.read_text(errors="replace").splitlines():
            try:
                r = json.loads(line)
                recs[r["v"]] = r
            except Exception:
                pass  # a torn last line from a kill is ignored
    return recs


def write_md(md, k, recs):
    rows = ["| v | J | s | status | CPU s to first witness | search CPU s | nodes | masks | unused distances | pk_verify |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    for v in sorted(recs):
        r = recs[v]
        st = "found" if r["found"] else f"not found within {r['cpu_limit']:g} CPU-s"
        un = " ".join(map(str, r["unused"])) if r["found"] else "-"
        fw = f"{r['cpu_first_witness']:.2f}" if r["found"] else "-"
        ver = {True: "PASS", False: "FAIL", None: "-"}[r["verified"]]
        rows.append(f"| {v} | {r['J']} | {r['s']} | {st} | {fw} | {r['search_cpu']:.1f} | {r['nodes']} | {r['masks']} | {un} | {ver} |")
    tmp = md.with_suffix(".md.tmp")
    tmp.write_text(f"# Cyclic packings, k = {k}: pk_cyc first-witness table\n\nJ = floor((v-1)/(k(k-1))) blocks, s unused "
                   f"distances. 'not found' means not found within the CPU limit, nothing stronger.\n\n" + "\n".join(rows) + "\n")
    os.replace(tmp, md)


def run_one(v, k, cpu, seed, outdir, jl, md):
    rid = uuid.uuid4().hex[:8]
    wdir, ldir = outdir / "witness", outdir / "logs"
    wfile = wdir / f"cyc_v{v}_k{k}_{rid}.jsonl"
    lfile = ldir / f"v{v}_k{k}_{rid}.log"
    with open(lfile, "w") as lf:
        p = subprocess.Popen([str(EXE), str(v), str(k), str(seed), "1000000000", str(wfile), str(cpu), "1"], stdout=lf, stderr=subprocess.STDOUT)
        attach(p)
        p.wait()
    t = lfile.read_text(errors="replace")
    en = re.search(r"classes (\d+) distinct_masks (\d+) enum_seconds [\d.]+ enum_cpu ([\d.]+)", t)
    dn = re.search(r"done: restarts \d+ nodes (\d+) .*? search_cpu ([\d.]+) .*? witnesses (\d+) first_witness_s [-\d.]+ first_witness_cpu ([-\d.]+)", t)
    hd = re.search(r"p=(\d+) s=(\d+)", t)
    hi = re.search(r"max-blocks histogram over restarts:(.*)", t)
    pk = re.findall(r"peak_MB (\d+)", t)
    if p.returncode != 0 or not (en and dn and hd):
        print(f"v={v}: run failed or incomplete (exit {p.returncode}), see {lfile}; no record written", flush=True)
        return
    found = int(dn.group(3)) > 0
    rec = {"v": v, "k": k, "J": int(hd.group(1)), "s": int(hd.group(2)), "found": found, "verified": None,
           "cpu_first_witness": float(dn.group(4)) if found else None, "search_cpu": float(dn.group(2)),
           "enum_cpu": float(en.group(3)), "nodes": int(dn.group(1)), "classes": int(en.group(1)), "masks": int(en.group(2)),
           "unused": None, "blocks": None, "max_blocks": max((int(a) for a, b in (x.split(":") for x in hi.group(1).split()) if int(b) > 0), default=0) if hi else None,
           "peak_MB": int(pk[-1]) if pk else None, "seed": seed, "cpu_limit": cpu, "log": str(lfile), "witness_file": None}
    if found:
        w = json.loads(wfile.read_text().splitlines()[0])
        rec["unused"], rec["blocks"], rec["witness_file"] = w["unused"], w["blocks"], str(wfile)
        r = subprocess.run([sys.executable, str(VERIFY), "cyclic", str(wfile)], capture_output=True, text=True)
        rec["verified"] = r.returncode == 0 and "PASS" in r.stdout
    with lock:
        with open(jl, "a") as f:
            f.write(json.dumps(rec) + "\n")
            f.flush()
            os.fsync(f.fileno())
        write_md(md, k, load(jl))
    print(f"v={v}: {'found' if found else 'not found within the limit'}"
          f"{' (verified)' if rec['verified'] else ''} search_cpu={rec['search_cpu']:.1f}", flush=True)


def main():
    a = sys.argv[1:]
    if len(a) < 6:
        print(__doc__)
        return 1
    k, v0, v1, cpu, nproc = int(a[0]), int(a[1]), int(a[2]), float(a[3]), int(a[4])
    outdir = Path(a[5])
    if not outdir.is_absolute():
        outdir = ROOT / outdir
    seed = int(a[a.index("--seed") + 1]) if "--seed" in a else 1000
    retry = "--retry-notfound" in a
    for d in (outdir, outdir / "witness", outdir / "logs"):
        d.mkdir(parents=True, exist_ok=True)
    jl, md = outdir / f"table_k{k}.jsonl", outdir / f"table_k{k}.md"
    recs = load(jl)
    todo = [v for v in range(v0, v1 + 1)
            if v not in recs or (retry and not recs[v]["found"] and recs[v]["cpu_limit"] < cpu)]
    if v1 > 257:
        print("note: pk_cyc refuses v > 257")
    print(f"k={k}: {len(todo)} values to run ({len(recs)} records exist), cpu limit {cpu:g} s, {nproc} processes", flush=True)
    with ThreadPoolExecutor(max_workers=nproc) as ex:
        for v in todo:
            ex.submit(run_one, v, k, cpu, seed + v, outdir, jl, md)
    if jl.exists():
        write_md(md, k, load(jl))
    return 0


if __name__ == "__main__":
    sys.exit(main())
