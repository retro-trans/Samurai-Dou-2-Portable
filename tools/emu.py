"""Start/stop this project's own muted PPSSPP (never touches another instance).
  python tools/emu.py start [iso] | stop
  SD2_EMU=headless (default, no window, port 46387; headless_2 = 46311 ...) or SD2_EMU=ppsspp (window, port 45795)"""
import os, subprocess, sys, time, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INST = os.environ.get("SD2_EMU", "headless"); HEADLESS = INST.startswith("headless")
PORT = 45795 if not HEADLESS else 46387 + (int(INST.split("_")[1]) - 1 if "_" in INST else 0)
E = os.path.join(ROOT, "work", "emulator")
EXE = os.path.join(E, "headless", "PPSSPPHeadless.exe") if HEADLESS else os.path.join(E, INST, "PPSSPPWindows64.exe")
PID = os.path.join(E, "owned-pid-%s.txt" % INST)
def port_owner(port):
    """process id listening on the port, or None"""
    for l in subprocess.run(["netstat", "-ano", "-p", "TCP"], capture_output=True, text=True).stdout.splitlines():
        f = l.split()
        if len(f) == 5 and f[3] == "LISTENING" and f[1].endswith(":%d" % port): return f[4]
def check_owned():
    """Refuse to talk to an emulator that this project did not start."""
    own = open(PID).read().strip() if os.path.exists(PID) else None; o = port_owner(PORT)
    if o is None: raise OSError("nothing listens on port %d" % PORT)
    if o != own: sys.exit("port %d belongs to process %s, not to this project's emulator (%s): not touching it" % (PORT, o, own))
def alive(pid):
    """pid runs and is this project's emulator (full path compared)"""
    import ctypes; k = ctypes.windll.kernel32; h = k.OpenProcess(0x1000, False, int(pid))
    if not h: return False
    b = ctypes.create_unicode_buffer(1024); n = ctypes.c_ulong(1024); ok = k.QueryFullProcessImageNameW(h, 0, b, ctypes.byref(n))
    c = ctypes.c_ulong(); k.GetExitCodeProcess(h, ctypes.byref(c)); k.CloseHandle(h)
    return bool(ok) and c.value == 259 and os.path.normcase(b.value) == os.path.normcase(EXE)
def stop():
    if not os.path.exists(PID): return
    pid = open(PID).read().strip()
    if alive(pid):
        subprocess.run(["taskkill", "/F", "/PID", pid], capture_output=True)
        for _ in range(40):
            if not alive(pid): break
            time.sleep(0.1)
        else: sys.exit("could not stop pid " + pid)
        print("stopped", pid)
    os.remove(PID)
def start(iso):
    if os.environ.get("SD2_UI")=="1":
        from pathlib import Path
        from ui_literals import generate
        if not HEADLESS or Path(iso).name!='Samurai2-EN-0.8.0.iso':
            sys.exit("SD2_UI requires headless PPSSPP and Samurai2-EN-0.8.0.iso")
        ui=Path(iso).with_name("ULJS00217.ini")
        if ui.read_text("ascii")!=generate():
            sys.exit("UI file differs from this build")
        target=Path(E)/"headless"/("ms_"+INST)/"PSP"/"Cheats"/ui.name
        target.parent.mkdir(parents=True,exist_ok=True)
        if target.exists() and target.read_bytes()!=ui.read_bytes():
            sys.exit("Existing cheat file differs. Choose another SD2_EMU instance.")
        if not target.exists():
            target.write_bytes(ui.read_bytes())
    stop()
    for _ in range(20):
        if not port_owner(PORT): break
        time.sleep(.3)
    if port_owner(PORT): sys.exit("port %d is in use by another process; set SD2_EMU=headless_2 ..." % PORT)
    si = subprocess.STARTUPINFO(); si.dwFlags = 1; si.wShowWindow = 4
    cmd = [EXE, os.path.abspath(iso)]; out = None
    if HEADLESS:
        ms = os.path.join(E, "headless", "ms_" + INST); os.makedirs(ms, exist_ok=True)
        cmd = [EXE, "--graphics=" + os.environ.get("SD2_GFX", "vulkan"), "--memstick=" + ms, "--debugger-run=%d" % PORT, "--realtime", "--speed=" + os.environ.get("SD2_SPEED", "100"), "--timeout-wall=7200", "--log", "--loglevel=2"] + (["--state=" + os.environ["SD2_STATE"]] if os.environ.get("SD2_STATE") else []) + [cmd[1]]
        if os.environ.get("SD2_UI")=="1":
            cmd.insert(1,"--enable-config-bool=EnableCheats")
        out = open(os.path.join(E, "headless", INST + ".log"), "wb")
    p = subprocess.Popen(cmd, startupinfo=si, creationflags=0x08000208 if HEADLESS else 0x208, close_fds=True, stdin=subprocess.DEVNULL, stdout=out, stderr=out)
    open(PID, "w").write(str(p.pid)); print("pid", p.pid, "port", PORT)
if __name__ == "__main__":
    if sys.argv[1] == "stop": stop()
    else: start(sys.argv[2] if len(sys.argv) > 2 else glob.glob(os.path.join(ROOT, "*(Japan)*.iso"))[0])

