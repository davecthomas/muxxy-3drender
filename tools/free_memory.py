"""Give a render more memory by closing other programs.

  make room        list what is using memory, then close all of it or the ones you pick
  make room-list   only show it
  make room-back   start again whatever `make room` closed

Nothing closes until you choose. Apps are asked to quit the way Command-Q asks, so unsaved work
still gets its "Save?" window. An app that ignores that can be forced to quit, if you say so. Security and device management tools are never offered."""
import collections, glob, json, os, re, signal, subprocess, sys, time

SAVED = "build/room.json"; SMALL = 60                       # MB: apps under this are not worth closing
KEEP = re.compile(r"Blender|Claude|Terminal|iTerm|Ghostty|Warp|kitty|Alacritty|Finder|Jamf|Self Service|Okta|Sentinel|Ninja|CrowdStrike|Falcon|Tailscale|VPN|1Password", re.I)
NOTE = {"Granola": "do not close it during a meeting, or it stops taking notes", "QuickTime Player": "closes the films you have open"}
PLIST = os.path.expanduser("~/Library/LaunchAgents/homebrew.mxcl.colima.plist"); JOB = f"gui/{os.getuid()}/homebrew.mxcl.colima"

def run(*a, wait=60):
    try: r = subprocess.run(a, capture_output=True, text=True, timeout=wait); return r.returncode, r.stdout.strip()
    except (OSError, subprocess.TimeoutExpired) as e: return 1, str(e)

def megabytes(s):
    m = re.match(r"([\d.]+)([BKMG])", s); return float(m[1])*{"B": 1e-6, "K": 1/1024, "M": 1, "G": 1024}[m[2]] if m else 0

def programs():
    """Every process: memory in MB (with the part macOS has squeezed or moved to disk), parent, full command."""
    size = {}
    for l in run("top", "-l", "1", "-stats", "pid,mem")[1].splitlines():
        m = re.match(r"\s*(\d+)\*?\s+([\d.]+[BKMG])", l)
        if m: size[int(m[1])] = megabytes(m[2])
    out = {}
    for l in run("ps", "-Axo", "pid=,ppid=,command=")[1].splitlines():
        p, pp, c = l.split(None, 2); out[int(p)] = (size.get(int(p), 0), int(pp), c)
    return out

def survey():
    P = programs(); mine = set(); p = os.getpid(); L = []
    while p in P and p > 1: mine.add(p); p = P[p][1]
    vm = [p for p, v in P.items() if "Virtualization.VirtualMachine" in v[2]]
    if vm and run("colima", "status")[0] == 0:
        names = run("docker", "ps", "--format", "{{.Names}}")[1].split()
        gone = [n for n in names if run("docker", "inspect", "-f", "{{.HostConfig.AutoRemove}}", n)[1] == "true"]
        L.append(dict(kind="docker", name="Docker (Colima)", mb=sum(P[p][0] for p in vm), names=names, gone=gone, note=f"{len(names)} containers running"))
    if not any(re.search(r"/Cursor\.app/Contents/MacOS/Cursor( |$)", v[2]) for v in P.values()):
        ids = [p for p, v in P.items() if re.match(r"/(?!bin/).*/bin/cursor-agent --", v[2]) and v[1] == 1]
        if ids: L.append(dict(kind="stop", name=f"{len(ids)} Cursor agent helpers", mb=sum(P[p][0] for p in ids), pids=ids, note="left running, though Cursor is closed"))
    A = collections.defaultdict(list)
    for p, v in P.items():
        m = re.match(r"((?:/System)?/Applications/(?:[^/]+/)*?([^/]+)\.app)/", v[2])
        if m: A[m[1], m[2]].append(p)
    for (path, name), ids in A.items():
        mb = sum(P[p][0] for p in ids); top = [p for p in ids if P[p][1] not in ids]
        if mb >= SMALL and not KEEP.search(name) and not mine & set(ids): L.append(dict(kind="app", name=name, mb=mb, path=path, pids=top, every=ids, note=NOTE.get(name, "")))
    ours = {p for x in L for p in x.get("pids", ())}; rest = collections.Counter()
    for p, v in P.items():
        if any(p in A[k] for k in A if k[1] in {x["name"] for x in L}) or p in ours or "Virtualization.VirtualMachine" in v[2]: continue
        m = re.search(r"/([^/]+)\.app/", v[2]); rest[m[1] if m else os.path.basename(v[2].split(" -")[0])] += v[0]
    return sorted(L, key=lambda x: -x["mb"]), [(n, mb) for n, mb in rest.most_common(5) if mb > 300]

def show(L, rest=()):
    print("Programs you can close:\n")
    for i, x in enumerate(L, 1):
        print(f"  {i:2d}  {x['mb']/1024:5.1f} GB  {x['name']}" + (f"  ({x['note']})" if x["note"] else ""))
        for n in x.get("names", ()): print(f"                - {n}" + ("  DELETED when it stops" if n in x["gone"] else ""))
    print(f"\n      {sum(x['mb'] for x in L)/1024:5.1f} GB  in all")
    if rest: print("\nLeft alone: " + ", ".join(f"{n} {mb/1024:.1f} GB" for n, mb in rest))

def answer(q):
    try: return input(q).strip().lower()
    except EOFError: return ""

def pick(L):
    """The ones to close: all of them, some by number, or none."""
    while True:
        a = answer("\nClose which? Type all, or numbers such as 1 3, or press Return for none: ")
        if not a or a in ("none", "n", "no"): return []
        if a in ("all", "a"): return L[:]
        n = re.split(r"[\s,]+", a)
        if all(x.isdigit() and 1 <= int(x) <= len(L) for x in n): return [L[i-1] for i in sorted({int(x) for x in n})]
        print(f"  Not understood: {a}")

def allowed(x):
    """Docker deletes some containers when they stop, and that cannot be undone, so it needs its own yes."""
    if not x.get("gone"): return True
    print(f"\nStopping Docker DELETES {', '.join(x['gone'])} and any data kept only there."); return answer("Type delete to go on, or press Return to leave Docker running: ") == "delete"

def gone(ids, secs):
    end = time.time()+secs
    while time.time() < end:
        if not any(run("ps", "-p", str(p))[0] == 0 for p in ids): return True
        time.sleep(.5)
    return False

def quit_app(x):
    for p in x["pids"]: run("osascript", "-l", "JavaScript", "-e", f'ObjC.import("AppKit"); var a = $.NSRunningApplication.runningApplicationWithProcessIdentifier({p}); if (!a.isNil()) a.terminate')
    return gone(x["pids"], 20)

def force(x):
    """For an app that did not quit when asked. The helpers go with it."""
    for p in x["pids"]+[q for q in x["every"] if q not in x["pids"]]:
        try: os.kill(p, signal.SIGKILL)
        except ProcessLookupError: pass
    if not gone(x["every"], 5): return False
    time.sleep(2); return not any(v[2].startswith(x["path"]+"/") for v in programs().values())

def stop_docker(x):
    if x["names"] and run("docker", "stop", "-t", "30", *x["names"], wait=300)[0]: print("    A container did not stop, so Docker was left running."); return False
    x["brew"] = run("launchctl", "print", JOB)[0] == 0                       # Homebrew would start it again at once
    if x["brew"]: run("launchctl", "bootout", JOB, wait=90)
    run("colima", "stop", wait=180); return run("colima", "status")[0] != 0

def close(x):
    if x["kind"] == "docker": return stop_docker(x)
    if x["kind"] == "app": return quit_app(x)
    for p in x["pids"]:
        try: os.kill(p, signal.SIGTERM)
        except ProcessLookupError: pass
    return gone(x["pids"], 10)

def back():
    L = json.load(open(SAVED)) if os.path.exists(SAVED) else []
    if not L: print("Nothing to start again."); return
    left = []
    for x in L:
        if x["kind"] == "stop": print(f"{x['name']}: not started here. Cursor runs its own when you open it."); continue
        if x["kind"] == "app": ok = run("open", "-g", "-a", x["path"])[0] == 0
        else:
            print("Docker: starting, about a minute...", flush=True)
            run("launchctl", "bootstrap", f"gui/{os.getuid()}", PLIST) if x.get("brew") else run("colima", "start", wait=300)
            end = time.time()+240
            while run("docker", "info")[0] and time.time() < end: time.sleep(3)
            names = [n for n in x["names"] if n not in x["gone"]]; ok = run("docker", "info")[0] == 0 and (not names or run("docker", "start", *names, wait=120)[0] == 0)
        print(f"{x['name']}: {'started' if ok else 'DID NOT START'}"); left += [] if ok else [x]
    json.dump(left, open(SAVED, "w"))

def ask(L):
    todo = [x for x in pick(L) if allowed(x)]; shut = json.load(open(SAVED)) if os.path.exists(SAVED) else []; got = 0; left = []
    def closed(x):
        nonlocal got, shut
        got += x["mb"]; shut = [y for y in shut if y["name"] != x["name"]]+[x]; os.makedirs(os.path.dirname(SAVED), exist_ok=True); json.dump(shut, open(SAVED, "w")); print("closed")
    if todo: print()
    for x in todo:
        print(f"  {x['name']} ... ", end="", flush=True)
        if close(x): closed(x)
        else: print("still running"); left += [x] if x["kind"] == "app" else []
    if left:
        print(f"\nDid not quit when asked: {', '.join(x['name'] for x in left)}. One of them may be waiting for you to save something.")
        if answer("Type force to make them quit and lose anything unsaved, or press Return to leave them: ") == "force":
            for x in left:
                print(f"  {x['name']} ... ", end="", flush=True)
                if force(x): closed(x)
                else: print("still running. Something on this Mac starts it again.")
    print(f"\nFreed about {got/1024:.1f} GB. To start those again after the render: make room-back" if got else "\nNothing was closed.")

if __name__ == "__main__":
    how = sys.argv[1] if len(sys.argv) > 1 else "ask"
    if sys.platform != "darwin": print("" if how == "note" else "This works on a Mac only.", end=""); sys.exit()
    if how == "back": back(); sys.exit()
    L, rest = survey(); total = sum(x["mb"] for x in L)/1024
    if how == "note":
        if total > 4: print(f"NOTE: other programs are holding {total:.0f} GB of memory. To close some first, run: make room")
        sys.exit()
    show(L, rest)
    if how == "list" or not L: sys.exit()
    if not sys.stdin.isatty(): print("\nTo choose what to close, run this in a Terminal window: make room"); sys.exit()
    ask(L)
