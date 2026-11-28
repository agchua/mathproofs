"""Stage-1 driver for pk_dts.exe: runs a job queue with at most PK_MAXP (default 1) concurrent processes.

usage: python pk_dts_run.py END_HHMM START_HHMM job [job ...]
  job = n,k,M,seeds,cpu_seconds[,weight]   e.g. 7,5,116,3,60
Jobs run FIFO. No job starts after START_HHMM. The machine is oversubscribed, so the remaining wall time
until END_HHMM is shared out: a job's wall cap (PK_WALL) = remaining * weight / (sum of weights of it and
all queued jobs); weight defaults to cpu_seconds. Time a job does not use flows to later jobs.
Per-run stdout -> packing\\logs\\dts_n{n}_k{k}_M{M}_s{seed}.log, solutions -> packing\\results\\dts_n{n}_k{k}.jsonl,
summary lines -> packing\\logs\\dts_stage1_summary.txt, driver log -> packing\\logs\\dts_stage1_driver.log.
"""
import subprocess, sys, time, os, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXE = os.path.join(ROOT, "bin", "pk_dts.exe")
LOGS = os.path.join(ROOT, "logs")
RES = os.path.join(ROOT, "results")
MAXP = int(os.environ.get("PK_MAXP", "1"))


def at(hhmm):
    h, m = map(int, hhmm.split(":"))
    now = datetime.datetime.now()
    return now.replace(hour=h, minute=m, second=0, microsecond=0).timestamp()


def log(msg):
    line = "%s %s" % (datetime.datetime.now().strftime("%H:%M:%S"), msg)
    print(line, flush=True)
    with open(os.path.join(LOGS, "dts_stage1_driver.log"), "a") as f:
        f.write(line + "\n")


def main():
    end_t, start_t = at(sys.argv[1]), at(sys.argv[2])
    queue = []
    weight = {}
    for spec in sys.argv[3:]:
        f = spec.split(",")
        sd = f[3].split("-")  # seeds: "3" means 1..3, "3-5" means 3..5
        lo, hi = (1, int(sd[0])) if len(sd) == 1 else (int(sd[0]), int(sd[1]))
        f[3] = "0"
        v = list(map(int, f))
        n, k, M, _, lim = v[:5]
        for s in range(lo, hi + 1):
            queue.append((n, k, M, s, lim))
            weight[(n, k, M, s, lim)] = v[5] if len(v) > 5 else lim
    log("queue %d jobs, start deadline %s, end deadline %s" % (len(queue), sys.argv[2], sys.argv[1]))
    running = []  # (proc, job, logfile handle, logpath)
    dropped = []
    while queue or running:
        for item in running[:]:
            p, job, fh, lp = item
            if p.poll() is not None:
                fh.close()
                summ = [l for l in open(lp) if l.startswith("summary")]
                with open(os.path.join(LOGS, "dts_stage1_summary.txt"), "a") as f:
                    f.write(summ[-1] if summ else "nosummary n=%d k=%d M=%d seed=%d rc=%s\n" % (job[:4] + (p.returncode,)))
                log("done %s rc=%s %s" % (job, p.returncode, summ[-1].strip() if summ else "NO SUMMARY"))
                running.remove(item)
        while queue and len(running) < MAXP:
            # never exceed the process cap, even with a pk_dts.exe left over from an earlier driver
            tl = subprocess.run(["tasklist", "/FI", "IMAGENAME eq pk_dts.exe", "/NH"], capture_output=True, text=True).stdout
            if tl.lower().count("pk_dts.exe") >= MAXP:
                break
            now = time.time()
            if now >= start_t:
                dropped.extend(queue)
                for j in queue:
                    log("dropped (start deadline) %s" % (j,))
                queue = []
                break
            share = weight[queue[0]] / float(sum(weight[j] for j in queue))
            n, k, M, s, lim = queue.pop(0)
            lp = os.path.join(LOGS, "dts_n%d_k%d_M%d_s%d.log" % (n, k, M, s))
            out = os.path.join(RES, "dts_n%d_k%d.jsonl" % (n, k))
            env = dict(os.environ)
            env["PK_WALL"] = str(max(1, int((end_t - now) * share)))
            env["PK_PROG"] = "30"
            fh = open(lp, "w")
            p = subprocess.Popen([EXE, str(n), str(k), str(M), str(s), str(lim), out], stdout=fh, stderr=subprocess.STDOUT, env=env)
            running.append((p, (n, k, M, s, lim), fh, lp))
            log("start %s wallcap=%s pid=%d" % ((n, k, M, s, lim), env["PK_WALL"], p.pid))
        time.sleep(2)
    log("all done; dropped %d jobs" % len(dropped))


if __name__ == "__main__":
    main()
