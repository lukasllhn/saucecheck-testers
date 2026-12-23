import hashlib, json, os, subprocess, time, urllib.request
SHA = "7b76340b72e90d0f211bc7c4636f15009076eff07acef2f2b632b175debd8834"
URL = "https://github.com/cameroncooke/AXe/releases/download/v1.8.0/AXe-macOS-v1.8.0-universal.tar.gz"
def sh(*a, check=False, t=90):
    try:
        return subprocess.run(a, capture_output=True, text=True, check=check, timeout=t)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(a, 124, "", "timeout")
blob = urllib.request.urlopen(URL).read()
assert hashlib.sha256(blob).hexdigest() == SHA
os.makedirs("axe1", exist_ok=True); open("a.tgz", "wb").write(blob); sh("tar", "xzf", "a.tgz", "-C", "axe1", check=True)
old = [os.path.join(d, "axe") for d, _, f in os.walk(os.path.abspath("axe1")) if "axe" in f][0]
print(sh("brew", "install", "-q", "cameroncooke/axe/axe", t=600).returncode)
new = sh("which", "axe").stdout.strip()
print("old", sh(old, "--version").stdout.strip(), "new", sh(new, "--version").stdout.strip(), flush=True)
r = sh("python3", "-m", "pip", "install", "-q", "--break-system-packages", "pillow", t=300); print("pillow", r.returncode, r.stderr[-200:], flush=True)
import PIL.Image
sh("curl", "-fsSL", os.environ["SIM_APP"], "-o", "/tmp/sim.tgz", check=True, t=300); sh("tar", "xzf", "/tmp/sim.tgz", "-C", "/tmp", check=True, t=300)
xc = sorted(__import__("glob").glob("/Applications/Xcode_26.2*.app"))[-1]; sh("sudo", "xcode-select", "-s", xc)
udid = sh("python3", "scripts/ios/create_sim.py", "iPhone 16 Pro Max", os.environ["IOS"]).stdout.split("UDID=")[1].split()[0]
sh("xcrun", "simctl", "boot", udid); print("boot", sh("xcrun", "simctl", "bootstatus", udid, "-b", t=600).returncode, flush=True)
APP = "com.apple.Preferences"
def shot():
    sh("xcrun", "simctl", "io", udid, "screenshot", "--type=png", "s.png")
    from PIL import Image
    i = Image.open("s.png").convert("L"); return i.crop((0, 200, i.width, i.height)).resize((60, 120)).tobytes()
def moved(a, b): return sum(abs(x - y) > 12 for x, y in zip(a, b)) > 60
def fresh():
    sh("xcrun", "simctl", "terminate", udid, APP); sh("xcrun", "simctl", "launch", udid, APP); time.sleep(3)
ACTS = {"swipe": ["swipe", "--start-x", "220", "--start-y", "700", "--end-x", "220", "--end-y", "250", "--duration", "0.5"], "tap": ["tap", "-x", "220", "-y", "420"]}
print("cores", os.cpu_count(), "ram GB", round(os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE") / 2**30, 1), flush=True)
def top(tag):
    ls = [l.split(None, 2) for l in sh("ps", "-A", "-r", "-o", "%cpu=,rss=,comm=").stdout.splitlines()]
    vm = sh("sysctl", "-n", "vm.swapusage").stdout.strip()
    print("TOP", tag, "load", [round(x) for x in os.getloadavg()], "procs", len(ls), "|", vm, "|", "; ".join(f"{l[0]}% {int(l[1])//1024}MB {l[2].split('/')[-1][:34]}" for l in ls[:9]), flush=True)
print("install", sh("xcrun", "simctl", "install", udid, "/tmp/Saucecheck.app", t=300).returncode, flush=True)
top("before settle"); print(sh("bash", "settle.sh", t=700).stdout.strip(), flush=True); top("after settle")
r = sh("xcrun", "simctl", "launch", udid, "app.saucecheck"); time.sleep(20); print("app launch", r.returncode, r.stdout.strip(), flush=True)
print("app runs", "app.saucecheck" in sh("xcrun", "simctl", "spawn", udid, "launchctl", "list").stdout, flush=True)
sh("xcrun", "simctl", "io", udid, "screenshot", "--type=png", "app.png"); top("app open")
res, t0, n = [], time.time(), 0
while time.time() - t0 < 8 * 60:
    n += 1; top(f"tapping {int(time.time() - t0)}s") if n % 2 else None
    for who, exe in (("new", new), ("old", old)):
        for act, args in ACTS.items():
            fresh(); a = shot(); s = time.time(); r = sh(exe, *args, "--udid", udid); ms = int((time.time() - s) * 1000); time.sleep(1.2)
            out = (r.stdout + r.stderr).strip().replace("\n", " ")
            x = {"t": int(time.time() - t0), "axe": who, "act": act, "rc": r.returncode, "ms": ms, "refused": "No input was sent" in out, "moved": moved(a, shot()), "load": round(os.getloadavg()[0], 1), "out": "" if r.returncode == 0 else out[:160]}
            res.append(x); print(json.dumps(x), flush=True)
for w in ("new", "old"):
    for act in ACTS:
        g = [x for x in res if x["axe"] == w and x["act"] == act]
        print("SUM", w, act, "n", len(g), "refused", sum(x["refused"] for x in g), "failed", sum(x["rc"] != 0 for x in g), "moved", sum(x["moved"] for x in g), "median ms", sorted(x["ms"] for x in g)[len(g) // 2])
