# Kaggle Part 1 (k1.py) — Run alone in Cell 1 OR combine: cat k1.py k2.py > full_kaggle.py
import subprocess, sys
print("Starting server...", flush=True)
try:
    from gradio.networking import setup_tunnel
    from openai import OpenAI
except ImportError:
    print("Installing gradio & openai (first run only)...", flush=True)
    subprocess.run(
        [sys.executable, "-m", "pip", "install", "-q", "--disable-pip-version-check", "gradio>=5.49.1", "openai"],
        check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        from gradio.networking import setup_tunnel
        from openai import OpenAI
    except ImportError:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "-q", "--no-deps", "gradio==5.49.1", "openai"],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )

import base64, json, os, re, secrets, shutil, subprocess as sp, threading, time, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

IS_KAGGLE = os.path.isdir("/kaggle/working")
IS_COLAB = (not IS_KAGGLE) and os.path.isdir("/content")
ENV_NAME = "kaggle" if IS_KAGGLE else ("colab" if IS_COLAB else "local")

PROXY_URL = os.environ.get("MODEL_PROXY_URL", "").strip()
PROXY_KEY = os.environ.get("MODEL_PROXY_API_KEY", "").strip()
HAS_KAGGLE_PROXY = bool(PROXY_URL and PROXY_KEY)
client = OpenAI(base_url=PROXY_URL, api_key=PROXY_KEY, timeout=180.0) if HAS_KAGGLE_PROXY else None
MODELS = [m.strip() for m in os.environ.get("LLMS_AVAILABLE", "").split(",") if m.strip()] if HAS_KAGGLE_PROXY else []
if not HAS_KAGGLE_PROXY:
    print(f"ℹ Running in {ENV_NAME.upper()} mode (no Kaggle proxy) — using OpenCode Free, Local GPU (Ollama), and Freebuff.", flush=True)

WORKDIR = "/kaggle/working" if IS_KAGGLE else ("/content/adda_workspace" if IS_COLAB else os.getcwd())
os.makedirs(WORKDIR, exist_ok=True)
INPUT_DIR = os.path.join(WORKDIR, "inputs")
OUTPUT_DIR = os.path.join(WORKDIR, "outputs")
os.makedirs(INPUT_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
STATE_FILE = os.path.join(WORKDIR, "gemini_gui_state.json")
STATE_LOCK = threading.Lock()
OPENCODE_BASE_URL = "https://opencode.ai/zen/v1"

# ===================== TOOL & SKILL TOGGLES (from kaggle_master) =====================
USE_1M_CONTEXT         = False   # True করলে Claude Opus/start model-এ [1m] যোগ হবে
COMPACT_WINDOW         = "1000000"
INSTALL_CLAUDE_CLI     = True    # Official standalone installer (npm লাগে না!)
INSTALL_OPENCODE_CLI   = True    # Official OpenCode CLI
INSTALL_DATASET_SKILLS = True    # /kaggle/input এর SKILL.md ফোল্ডার কপি
INSTALL_GITHUB_SKILLS  = True    # নিচের repo গুলো background-এ ডাউনলোড
INSTALL_NODE           = True    # Node 20 tarball (auto-installed before link)
INSTALL_APT_LIBS       = True    # ffmpeg, xvfb, Chrome/Blender system libs
INSTALL_PLAYWRIGHT     = True    # Playwright + Chromium
INSTALL_REMOTION       = True    # /kaggle/working/remotion-starter
INSTALL_BLENDER        = True    # Blender 4.2.3 headless
INSTALL_PY_LIBS        = True    # pillow numpy moviepy imageio opencv-python-headless
INSTALL_FREEBUFF        = True   # Freebuff CLI (npm install -g freebuff) + 1-click login & interactive TUI
INSTALL_LOCAL_GPU_MODEL = True   # GPU ডিটেক্ট হলে অটোমেটিক লোকাল মডেল (Ollama) ইনস্টল ও লোড করবে
LOCAL_MODEL_OVERRIDE   = ""      # খালি থাকলে VRAM অনুযায়ী বেস্ট মডেল অটো-সিলেক্ট হবে (e.g. "qwen2.5-coder:7b")
OLLAMA_BASE_URL        = "http://127.0.0.1:11434/v1" 
NODE_URL    = "https://nodejs.org/dist/v20.18.1/node-v20.18.1-linux-x64.tar.xz"
BLENDER_URL = "https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz"
GITHUB_SKILL_REPOS = {
    # Core, UI & Motion Graphics
    "lemomo-ai/lemo-opuscar": True,
    "lemomo-ai/lemo-wake": True,
    "remotion-dev/skills": True,
    "obra/superpowers": True,
    "anthropics/skills": True,
    "nextlevelbuilder/ui-ux-pro-max-skill": True,
    "charlie947/motion-graphics-skills": True,
    "howseen-ai/claude-motion-design": True,
    "Vincentwei1021/video-shotcraft": True,
    # 3D, 2.5D, 2D Animation & Procedural Video Repos
    "matinsizen/ai-3d-animator-skill": True,           # Three.js + Blender, 14 styles (isometric 2.5D, cel/anime, clay, low-poly, voxel)
    "artemnovitckii/claude-animation-skills": True,    # 16 reel skills (PS2, Sims, Roblox, Vox, Kurzgesagt, stick-figure, map-route)
    "imMamdouhaboammar/motion-graphics-skills": True,  # liquid-glass-25d, paper-cut-motion, title-sequence-3d, motion-director
    "qualixar/brief2mp4": True,                        # 2D explainer, HyperFrames GSAP, Three.js, Blender headless, characters
    "CloudAI-X/threejs-skills": True,                  # Three.js animation, WebGL/WebGPU, keyframes, morph targets
    "mromidev/claude-blender-skills": True,            # Realistic Blender animations, physics, camera shake, AgX
    "DisturbedMediaGroup/claude-animation-skill": True,# 3D animation directing in Blender: 11 camera moves, lens math
    "greensock/gsap-skills": True,                     # Official GSAP AI skills (timelines, ScrollTrigger, SVG, React)
    "Yusuke710/manim-skill": True,                     # Manim 2D/3D math & explainer animations
    "rive-app/skills": True,                           # Official Rive interactive 2D vector animation skills
    "wan-huiyan/pixel-art": True,                      # 2D pixel art & CSS/SVG → puppeteer → ffmpeg pipeline
}
SKILL_EXCLUDE = {
    "docx", "pdf", "pptx", "xlsx", "template-skill", "template",
    "internal-comms", "brand-guidelines", "doc-coauthoring",
}
MAX_GH_SKILLS = 300
MAX_SKILL_MB  = 80
SKIP_DIRS = {"node_modules", "tests", "test", "skill_tests", ".git"}
# =====================================================================================

import glob, platform, zipfile
HOME = os.path.expanduser("~")
BIN = os.path.join(HOME, ".local", "bin")
os.makedirs(BIN, exist_ok=True)
for _extra in (BIN, os.path.expanduser("~/.opencode/bin"), os.path.expanduser("~/.local/node/bin")):
    if _extra not in os.environ.get("PATH", ""):
        os.environ["PATH"] = _extra + ":" + os.environ.get("PATH", "")

# Exact Kaggle Anthropic proxy endpoint (strip trailing /openapi, append /anthropic)
_clean_proxy = PROXY_URL.rstrip("/")
ANTHROPIC_ENDPOINT = ((_clean_proxy.rsplit("/", 1)[0] if _clean_proxy.endswith("openapi") else _clean_proxy) + "/anthropic") if _clean_proxy else ""
_CLAUDE_MODELS = [m for m in MODELS if "claude" in m.lower()]

def _pick_claude(fam, default_id):
    if default_id in _CLAUDE_MODELS:
        return default_id
    c = [m for m in _CLAUDE_MODELS if fam in m.lower()]
    return max(c, key=lambda m: [int(x) for x in re.findall(r"\d+", m)]) if c else None

_fallback_m = _CLAUDE_MODELS[0] if _CLAUDE_MODELS else (MODELS[0] if MODELS else "claude-sonnet-4-5")
_c_opus   = _pick_claude("opus", "claude-opus-5-5") or _fallback_m
_c_sonnet = _pick_claude("sonnet", "claude-sonnet-5-5") or _c_opus
_c_haiku  = _pick_claude("haiku", "claude-haiku-5-5") or _c_sonnet
_c_opus_cc = f"{_c_opus}[1m]" if USE_1M_CONTEXT and "claude" in _c_opus.lower() else _c_opus
_c_start_cc = f"{_c_sonnet}[1m]" if USE_1M_CONTEXT and "claude" in _c_sonnet.lower() else _c_sonnet


def _ts():
    return time.strftime("%H:%M:%S")

def _log_rt(msg):
    print(f"[{_ts()}] {msg}", flush=True)

def _sh_live(cmd, label="", timeout=600, heartbeat_s=5.0):
    """Run a shell command with real-time heartbeat & last-line progress output."""
    if label:
        _log_rt(f"⏳ {label}...")
    t0 = time.time()
    last_hb = t0
    last_line = ""
    buf_out = []
    try:
        proc = sp.Popen(
            cmd, shell=True, text=True, executable="/bin/bash",
            stdout=sp.PIPE, stderr=sp.STDOUT, bufsize=1,
        )
        import select as _sel
        fd = proc.stdout.fileno() if proc.stdout else None
        while proc.poll() is None:
            if time.time() - t0 > timeout:
                try:
                    proc.kill()
                except Exception:
                    pass
                _log_rt(f"⚠ {label or 'cmd'} timed out after {int(timeout)}s")
                return sp.CompletedProcess(cmd, 124, "".join(buf_out), "timeout")
            if fd is not None:
                rlist, _, _ = _sel.select([fd], [], [], 0.5)
                if rlist:
                    ln = proc.stdout.readline()
                    if ln:
                        buf_out.append(ln)
                        if len(buf_out) > 400:
                            buf_out = buf_out[-250:]
                        clean = ln.strip()
                        if clean:
                            last_line = clean[:90]
            else:
                time.sleep(0.5)
            now = time.time()
            if now - last_hb >= heartbeat_s:
                last_hb = now
                el = int(now - t0)
                tail = f" | {last_line}" if last_line else ""
                _log_rt(f"  … {label or 'working'} ({el}s){tail}")
        # Drain remaining stdout
        if proc.stdout:
            rest = proc.stdout.read()
            if rest:
                buf_out.append(rest)
            proc.stdout.close()
        rc = proc.returncode
        dt = time.time() - t0
        if label:
            if rc == 0:
                _log_rt(f"✓ {label} done ({dt:.1f}s)")
            else:
                err_tail = ("".join(buf_out).strip().splitlines() or [""])[-1][:120]
                _log_rt(f"⚠ {label} exited {rc} ({dt:.1f}s): {err_tail}")
        return sp.CompletedProcess(cmd, rc, "".join(buf_out), "")
    except Exception as e:
        _log_rt(f"⚠ {label or 'cmd'} error: {e}")
        return sp.CompletedProcess(cmd, 1, "".join(buf_out), str(e))

def _sh(cmd, timeout=300):
    try:
        return sp.run(cmd, shell=True, text=True, capture_output=True, timeout=timeout, executable="/bin/bash")
    except sp.TimeoutExpired:
        return sp.CompletedProcess(cmd, 124, "", "timeout")

def _link_bin(src, name):
    dst = os.path.join(BIN, name)
    try:
        if os.path.lexists(dst):
            os.remove(dst)
        os.symlink(src, dst)
    except Exception:
        pass

SESS_ROOT = os.path.join(WORKDIR, "sessions")
TL = threading.local()
CFG_LOCK = threading.RLock()
CLI_SESSIONS = {}
SECRET_FILES = ("opencode.json", "gemini_gui_state.json", "gemini_gui_state.json.tmp")

def session_dir(chat_id):
    d = os.path.join(SESS_ROOT, re.sub(r"[^A-Za-z0-9_-]", "", str(chat_id)) or "default")
    os.makedirs(os.path.join(d, "outputs"), exist_ok=True)
    return d

def write_claude_config(model_id=None):
    with CFG_LOCK:
        return _write_claude_config(model_id)

def _write_claude_config(model_id=None):
    """Write ~/.claude/settings.json, ~/.claude.json onboarding flag, CLAUDE.md, and blender-3d skill."""
    selected = model_id or _c_start_cc
    if USE_1M_CONTEXT and "claude" in selected.lower() and "[1m]" not in selected:
        selected = f"{selected}[1m]"
    envs = {
        "ANTHROPIC_BASE_URL": ANTHROPIC_ENDPOINT,
        "ANTHROPIC_AUTH_TOKEN": PROXY_KEY,
        "ANTHROPIC_API_KEY": PROXY_KEY,
        "ANTHROPIC_MODEL": selected,
        "ANTHROPIC_DEFAULT_OPUS_MODEL": _c_opus_cc,
        "ANTHROPIC_DEFAULT_SONNET_MODEL": _c_sonnet,
        "ANTHROPIC_DEFAULT_HAIKU_MODEL": _c_haiku,
        "CLAUDE_CODE_AUTO_COMPACT_WINDOW": COMPACT_WINDOW,
        "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
        "DISABLE_AUTOUPDATER": "1",
        "CLAUDE_CODE_SUBAGENT_MODEL": selected,
    }
    os.makedirs(os.path.join(HOME, ".claude"), exist_ok=True)
    with open(os.path.join(HOME, ".claude", "settings.json"), "w", encoding="utf-8") as f:
        json.dump({"model": selected, "env": envs}, f, indent=2)
    cj = os.path.join(HOME, ".claude.json")
    try:
        if os.path.exists(cj):
            with open(cj, encoding="utf-8") as _cf:
                data = json.load(_cf)
        else:
            data = {}
    except Exception:
        data = {}
    data.update({"hasCompletedOnboarding": True, "theme": "dark"})
    with open(cj, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    cmd_path = os.path.join(HOME, ".claude", "CLAUDE.md")
    if not os.path.exists(cmd_path):
        with open(cmd_path, "w", encoding="utf-8") as f:
            f.write(
                "# Environment (Kaggle notebook, Linux)\n"
                "- Save deliverables in ./outputs/ inside the current working directory.\n- Do NOT read gemini_gui_state.json, opencode.json, or /kaggle/working/.virtual_documents unless explicitly asked.\n"
                "- No display: use headless modes (xvfb-run -a for GL apps).\n"
                "- Check `which <tool>` before installing anything; do not waste tokens reinstalling.\n"
                "- Keep replies concise and verify syntax/tests before finishing.\n"
            )
    b_dir = os.path.join(HOME, ".claude", "skills", "blender-3d")
    b_md = os.path.join(b_dir, "SKILL.md")
    if not os.path.exists(b_md):
        os.makedirs(b_dir, exist_ok=True)
        with open(b_md, "w", encoding="utf-8") as f:
            f.write(
                "---\nname: blender-3d\n"
                "description: Build 3D models, scenes, product shots, turntables and 3D animations headlessly with Blender (bpy).\n---\n\n"
                "# Blender 3D (headless)\n"
                "Run `blender -b -P script.py` (use `xvfb-run -a` for GL/EEVEE).\n"
                "Prefer Cycles CPU with low samples + denoising. Save outputs under /kaggle/working/outputs/.\n"
            )
    _builtin_skills = {
        "frontend-polish": (
            "---\nname: frontend-polish\n"
            "description: Build crisp, responsive, pixel-perfect web UIs with dark/light theming, clean typography, smooth micro-interactions, and mobile-first layout.\n---\n\n"
            "# Frontend Polish\n"
            "- Design mobile-first (360px+) and scale cleanly to desktop (>=900px) using CSS custom properties.\n"
            "- Ensure high contrast, consistent spacing scale (4/8/12/16/24px), accessible focus states, and subtle tactile hover/active transitions.\n"
            "- Verify JS syntax with `node --check` and confirm zero missing DOM IDs before finishing.\n"
        ),
        "fullstack-debug": (
            "---\nname: fullstack-debug\n"
            "description: Systematic root-cause debugging for Python backends, APIs, CLIs, and JS frontends.\n---\n\n"
            "# Systematic Debugging\n"
            "1. Reproduce the exact error and read the full traceback before editing.\n"
            "2. Check environment assumptions (root/non-root permissions, PATH, proxy endpoints, timeouts).\n"
            "3. Apply the minimal root-cause fix — never swallow exceptions silently.\n"
            "4. Run verification (`python3 -m py_compile`, `node --check`, or smoke test) and report exact output.\n"
        ),
        "data-analysis-viz": (
            "---\nname: data-analysis-viz\n"
            "description: Clean, verify, analyze, and plot tabular datasets with pandas, numpy, and matplotlib.\n---\n\n"
            "# Data Analysis & Visualization\n"
            "- Inspect schema, missing values, duplicates, and types before computing metrics.\n"
            "- Save clean high-DPI PNG charts (300 DPI) with labeled axes, legends, and legible fonts under /kaggle/working/outputs/.\n"
            "- Verify every calculated total, percentage, and group-by sum in Python before reporting.\n"
        ),
        "web-app-builder": (
            "---\nname: web-app-builder\n"
            "description: Create complete, self-contained HTML/CSS/JS interactive apps, dashboards, calculators, and browser games.\n---\n\n"
            "# Interactive Web App Builder\n"
            "- Output complete, runnable single-file HTML (or cleanly structured multi-file app) under /kaggle/working/outputs/.\n"
            "- Include responsive layout, clear state management, keyboard shortcuts, localStorage persistence, and graceful error handling.\n"
            "- Never leave placeholder TODOs or truncated code blocks.\n"
        ),
        "video-motion-graphics": (
            "---\nname: video-motion-graphics\n"
            "description: Design and render kinetic typography, 2D/3D motion graphics, lower thirds, and animated explainers using Remotion, FFmpeg, MoviePy, and Blender.\n---\n\n"
            "# Video & Motion Graphics\n"
            "- Prefer deterministic, frame-accurate pipelines (Remotion React compositions or FFmpeg/MoviePy scripts).\n"
            "- Keep typography crisp, motion curves eased (spring/cubic-bezier), and output H.264 MP4 (`yuv420p`) under /kaggle/working/outputs/.\n"
            "- Verify duration, resolution, frame count, and audio sync with `ffprobe` before finishing.\n"
        ),
        "videography-production": (
            "---\nname: videography-production\n"
            "description: Plan shoots, shot lists, storyboards, color grading LUTs, audio cleanup, and automated FFmpeg video editing workflows.\n---\n\n"
            "# Videography & Post-Production\n"
            "- Structure plans with clear shot framing, lens/lighting cues, pacing, transitions, and sound design.\n"
            "- For headless edits, normalize audio (`loudnorm`), apply clean color curves, and export web-ready MP4.\n"
            "- Save final renders, storyboards, and scripts cleanly under /kaggle/working/outputs/.\n"
        ),
        "code-review-verify": (
            "---\nname: code-review-verify\n"
            "description: Final pre-delivery audit checklist for syntax, edge cases, security hygiene, and verification proof.\n---\n\n"
            "# Pre-Delivery Verification\n"
            "- Run `python3 -m py_compile` on every modified Python file and `node --check` on every JS file/block.\n"
            "- Confirm no hardcoded secrets, unsafe shell injection, or unhandled null/empty states.\n"
            "- List exact output file paths, sizes, and test pass/fail results concisely.\n"
        ),
    }
    for _sk, _body in _builtin_skills.items():
        _sd = os.path.join(HOME, ".claude", "skills", _sk)
        _sm = os.path.join(_sd, "SKILL.md")
        if not os.path.exists(_sm):
            os.makedirs(_sd, exist_ok=True)
            with open(_sm, "w", encoding="utf-8") as _f:
                _f.write(_body)
    return envs

def _sk_name(md, fallback):
    try:
        with open(md, encoding="utf-8", errors="ignore") as _mf:
            t = _mf.read(3000)
        m = re.search(r"^name:\s*['\"]?([A-Za-z0-9_.-]+)", t, re.M)
        if m:
            return m.group(1)
    except Exception:
        pass
    return re.sub(r"\s*\(\d+\)$", "", fallback)

def _dir_size_mb(p):
    tot = 0
    for a, _, fs in os.walk(p):
        for fn in fs:
            try:
                tot += os.path.getsize(os.path.join(a, fn))
            except Exception:
                pass
    return tot / 1e6

def _find_skills(root, skip=True):
    for a, dirs, files in os.walk(root):
        if skip:
            dirs[:] = [d for d in dirs if d.lower() not in SKIP_DIRS]
        if "SKILL.md" in files:
            dirs[:] = []
            yield a

def install_skills_bg():
    sk_dst = os.path.join(HOME, ".claude", "skills")
    os.makedirs(sk_dst, exist_ok=True)
    installed = set(os.listdir(sk_dst))
    if INSTALL_DATASET_SKILLS and os.path.isdir("/kaggle/input"):
        ds_added = 0
        for a in _find_skills("/kaggle/input", skip=False):
            n = _sk_name(os.path.join(a, "SKILL.md"), os.path.basename(a))
            shutil.copytree(a, os.path.join(sk_dst, n), dirs_exist_ok=True)
            installed.add(n)
            ds_added += 1
        if ds_added:
            print(f"    ✓ Dataset skills: {ds_added}", flush=True)
    if INSTALL_GITHUB_SKILLS:
        import tempfile
        repos = [r for r, on in GITHUB_SKILL_REPOS.items() if on]
        gh_count = 0
        for i, repo in enumerate(repos, 1):
            if gh_count >= MAX_GH_SKILLS:
                break
            t0 = time.time()
            print(f"    ⏳ [{i}/{len(repos)}] {repo}...", flush=True)
            tmp = tempfile.mkdtemp()
            z = os.path.join(tmp, "r.zip")
            n_repo = 0
            try:
                r = _sh(f'curl -fsSL --connect-timeout 10 --max-time 45 -A "Mozilla/5.0" -o {z} https://github.com/{repo}/archive/HEAD.zip', 55)
                if r.returncode != 0 or not os.path.exists(z):
                    print(f"    ⚠ [{i}/{len(repos)}] {repo}: skipped ({r.returncode})", flush=True)
                    continue
                with zipfile.ZipFile(z) as _zf:
                    _zf.extractall(tmp)
                for a in _find_skills(tmp):
                    if gh_count >= MAX_GH_SKILLS:
                        break
                    n = _sk_name(os.path.join(a, "SKILL.md"), os.path.basename(a))
                    if n in SKILL_EXCLUDE or n in installed:
                        continue
                    if _dir_size_mb(a) > MAX_SKILL_MB:
                        continue
                    shutil.copytree(a, os.path.join(sk_dst, n), dirs_exist_ok=True)
                    installed.add(n)
                    gh_count += 1
                    n_repo += 1
                print(f"    ✓ [{i}/{len(repos)}] {repo}: +{n_repo} ({time.time()-t0:.1f}s)", flush=True)
            except Exception as e:
                print(f"    ⚠ [{i}/{len(repos)}] {repo}: {e}", flush=True)
            finally:
                shutil.rmtree(tmp, ignore_errors=True)
    SETUP_STATUS["skills"] = len(installed)

def _safe_step(label, fn):
    t0 = time.time()
    _log_rt(f"⏳ Starting: {label}...")
    try:
        fn()
        _log_rt(f"✓ Done: {label} ({time.time()-t0:.1f}s)")
    except Exception as e:
        _log_rt(f"⚠ {label}: {e} ({time.time()-t0:.1f}s)")

def _ensure_node20():
    try:
        ver_ok = int(_sh("node -v").stdout.strip().lstrip("v").split(".")[0]) >= 18
    except Exception:
        ver_ok = False
    if ver_ok:
        return True
    nd = os.path.join(HOME, ".local", "node")
    os.makedirs(nd, exist_ok=True)
    r = _sh_live(f"curl -fsSL -m 300 -o /tmp/node.tar.xz {NODE_URL} && tar -xJf /tmp/node.tar.xz -C {nd} --strip-components=1", "Downloading Node.js 20", timeout=480)
    for b in ("node", "npm", "npx"):
        if os.path.exists(f"{nd}/bin/{b}"):
            _link_bin(f"{nd}/bin/{b}", b)
    return r.returncode == 0 or bool(shutil.which("npm"))


def install_optional_toolchain_bg():
    apt_pre = "" if os.geteuid() == 0 else ("sudo " if shutil.which("sudo") else None)
    if INSTALL_APT_LIBS and apt_pre is not None:
        def _do_apt():
            _sh(f"{apt_pre}apt-get update -qq", 240)
            _asound = "libasound2t64" if _sh("apt-cache show libasound2t64 2>/dev/null | grep -q Package:").returncode == 0 else "libasound2"
            pkgs = [
                "ffmpeg", "xvfb", "zstd", "fonts-liberation", "libnss3", "libatk1.0-0", "libatk-bridge2.0-0",
                "libcups2", "libdrm2", "libxkbcommon0", "libxcomposite1", "libxdamage1", "libxfixes3",
                "libxrandr2", "libgbm1", "libpango-1.0-0", "libcairo2", _asound,
                "libxi6", "libxxf86vm1", "libxrender1", "libgl1", "libsm6", "libegl1", "libglu1-mesa",
            ]
            _sh_live(f"{apt_pre}DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends {' '.join(pkgs)}", "APT packages (ffmpeg, xvfb, gl)", timeout=600)
        _safe_step("APT libs (ffmpeg, xvfb, gl)", _do_apt)
    if INSTALL_NODE:
        def _do_node():
            try:
                ver_ok = int(_sh("node -v").stdout.strip().lstrip("v").split(".")[0]) >= 18
            except Exception:
                ver_ok = False
            if not ver_ok:
                nd = os.path.join(HOME, ".local", "node")
                os.makedirs(nd, exist_ok=True)
                _sh_live(f"curl -fsSL -m 300 -o /tmp/node.tar.xz {NODE_URL} && tar -xJf /tmp/node.tar.xz -C {nd} --strip-components=1", "Downloading Node.js 20", timeout=480)
                for b in ("node", "npm", "npx"):
                    if os.path.exists(f"{nd}/bin/{b}"):
                        _link_bin(f"{nd}/bin/{b}", b)
        _safe_step("Node.js 20", _do_node)
    if INSTALL_PY_LIBS:
        def _do_py():
            _sh_live(f"{sys.executable} -m pip install -q pillow numpy moviepy imageio imageio-ffmpeg opencv-python-headless", "Python media libs (pillow, moviepy, cv2)", timeout=480)
        _safe_step("Python media libs (pillow, moviepy, cv2)", _do_py)
    if INSTALL_PLAYWRIGHT:
        def _do_pw():
            _sh_live(f"{sys.executable} -m pip install -q playwright", "Installing Playwright", timeout=240)
            _sh_live(f"{sys.executable} -m playwright install chromium", "Installing Chromium browser", timeout=600)
        _safe_step("Playwright + Chromium", _do_pw)
    if INSTALL_REMOTION and shutil.which("npm"):
        def _do_rem():
            rm = os.path.join(WORKDIR, "remotion-starter")
            if not os.path.exists(os.path.join(rm, "node_modules")):
                os.makedirs(os.path.join(rm, "src"), exist_ok=True)
                with open(os.path.join(rm, "package.json"), "w", encoding="utf-8") as _f:
                    json.dump({
                        "name": "remotion-starter", "private": True,
                        "scripts": {"studio": "remotion studio", "render": "remotion render src/index.ts Hello out/hello.mp4"},
                        "dependencies": {"remotion": "latest", "@remotion/cli": "latest", "react": "^18", "react-dom": "^18"},
                        "devDependencies": {"typescript": "^5", "@types/react": "^18"},
                    }, _f, indent=2)
                with open(os.path.join(rm, "tsconfig.json"), "w", encoding="utf-8") as _f:
                    json.dump({
                        "compilerOptions": {"target": "ES2020", "module": "commonjs", "jsx": "react-jsx", "strict": True, "esModuleInterop": True, "skipLibCheck": True},
                        "include": ["src"],
                    }, _f, indent=2)
                with open(os.path.join(rm, "src", "index.ts"), "w", encoding="utf-8") as _f:
                    _f.write("import {registerRoot} from 'remotion';\nimport {Root} from './Root';\nregisterRoot(Root);\n")
                with open(os.path.join(rm, "src", "Root.tsx"), "w", encoding="utf-8") as _f:
                    _f.write(
                        "import {Composition, AbsoluteFill} from 'remotion';\n"
                        "export const Root = () => (<Composition id='Hello' component={() => <AbsoluteFill style={{background:'#111',color:'#fff',justifyContent:'center',alignItems:'center',fontSize:80}}>Hello</AbsoluteFill>} durationInFrames={90} fps={30} width={1280} height={720} />);\n"
                    )
                _sh_live(f"cd {rm} && npm install --no-audit --no-fund", "Remotion npm install", timeout=600)
            _sh_live(f"cd {rm} && npx remotion browser ensure", "Remotion browser setup", timeout=600)
        _safe_step("Remotion starter", _do_rem)
    if INSTALL_BLENDER and not shutil.which("blender"):
        def _do_bl():
            bd = os.path.join(HOME, ".local", "blender")
            os.makedirs(bd, exist_ok=True)
            _sh_live(f"curl -fsSL --progress-bar -m 900 -o /tmp/blender.tar.xz {BLENDER_URL} && tar -xJf /tmp/blender.tar.xz -C {bd} --strip-components=1", "Downloading & extracting Blender 4.2.3", timeout=1200, heartbeat_s=4.0)
            if os.path.exists(f"{bd}/blender"):
                _link_bin(f"{bd}/blender", "blender")
        _safe_step("Blender 4.2.3 headless", _do_bl)

def ensure_opencode_cli():
    if shutil.which("opencode"):
        return shutil.which("opencode")
    local_bin = os.path.expanduser("~/.opencode/bin/opencode")
    if os.path.exists(local_bin):
        return local_bin
    try:
        sp.run("curl -fsSL --connect-timeout 10 --max-time 60 https://opencode.ai/install | bash", shell=True, timeout=75, stdout=sp.DEVNULL, stderr=sp.DEVNULL)
        if os.path.exists(local_bin):
            return local_bin
    except Exception:
        pass
    return shutil.which("opencode")

def ensure_claude_cli():
    """Install Claude Code CLI via official standalone installer (NO npm required!)."""
    global CLAUDE_BIN
    for p in (CLAUDE_BIN, shutil.which("claude"), os.path.join(BIN, "claude")):
        if p and os.path.exists(p):
            CLAUDE_BIN = p
            return p
    if INSTALL_CLAUDE_CLI:
        try:
            sp.run("curl -fsSL --connect-timeout 10 --max-time 90 https://claude.ai/install.sh | bash", shell=True, timeout=105, stdout=sp.DEVNULL, stderr=sp.DEVNULL)
            for p in (shutil.which("claude"), os.path.join(BIN, "claude")):
                if p and os.path.exists(p):
                    CLAUDE_BIN = p
                    return p
        except Exception:
            pass
    return None

GPU_INFO = {"available": False, "name": "", "count": 0, "vram_mb": 0, "total_vram_mb": 0, "model": "", "ready": False}
LOCAL_MODELS = []

def pick_local_model_for_gpu(total_vram_mb: int) -> str:
    if LOCAL_MODEL_OVERRIDE and LOCAL_MODEL_OVERRIDE.strip():
        return LOCAL_MODEL_OVERRIDE.strip()
    if total_vram_mb >= 40000:
        return "qwen2.5-coder:32b"
    if total_vram_mb >= 24000:
        return "qwen2.5-coder:14b"
    if total_vram_mb >= 12000:
        return "qwen2.5-coder:7b"
    if total_vram_mb >= 6000:
        return "qwen2.5-coder:3b"
    return "qwen2.5-coder:1.5b"

def detect_gpu_info():
    info = {"available": False, "name": "", "count": 0, "vram_mb": 0, "total_vram_mb": 0, "model": "", "ready": False}
    try:
        r = _sh("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader,nounits", 10)
        if r.returncode != 0 or not r.stdout.strip():
            return info
        lines = [ln.strip() for ln in r.stdout.splitlines() if ln.strip()]
        vrams = []
        names = []
        for ln in lines:
            parts = [p.strip() for p in ln.split(",")]
            if len(parts) >= 2:
                names.append(parts[0])
                try:
                    vrams.append(int(float(parts[1])))
                except Exception:
                    vrams.append(0)
        if names and sum(vrams) > 0:
            total_vram = sum(vrams)
            info.update({
                "available": True,
                "name": names[0],
                "count": len(names),
                "vram_mb": vrams[0],
                "total_vram_mb": total_vram,
                "model": pick_local_model_for_gpu(total_vram),
            })
    except Exception:
        pass
    return info

def _ollama_alive():
    try:
        with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=3) as resp:
            return resp.status == 200
    except Exception:
        return False

def setup_local_gpu_model():
    global GPU_INFO, LOCAL_MODELS
    GPU_INFO = detect_gpu_info()
    if not GPU_INFO["available"]:
        print("  ℹ No GPU detected — running normal cloud model flow.", flush=True)
        return
    m_tag = GPU_INFO["model"]
    gb_tot = GPU_INFO["total_vram_mb"] / 1024.0
    print(f"  ✓ GPU detected: {GPU_INFO['count']}× {GPU_INFO['name']} ({gb_tot:.1f} GB VRAM) → target local model: {m_tag}", flush=True)
    if not INSTALL_LOCAL_GPU_MODEL:
        return
    # Install Ollama if missing
    if not shutil.which("ollama"):
        if not shutil.which("zstd"):
            _sh("DEBIAN_FRONTEND=noninteractive apt-get install -y -qq zstd", 120)
        _sh_live("curl -fsSL --connect-timeout 15 --max-time 180 https://ollama.com/install.sh | sh", "Installing Ollama for local GPU model", timeout=240)
    ollama_bin = shutil.which("ollama")
    if not ollama_bin:
        print("  ⚠ Ollama install failed — skipping local GPU model.", flush=True)
        return
    # Start Ollama daemon if not running
    if not _ollama_alive():
        env_ol = dict(os.environ)
        env_ol["OLLAMA_HOST"] = "127.0.0.1:11434"
        env_ol["OLLAMA_KEEP_ALIVE"] = "30m"
        try:
            with open("/tmp/ollama.log", "ab") as _olf:
                sp.Popen([ollama_bin, "serve"], env=env_ol, stdout=_olf, stderr=_olf, start_new_session=True, stdin=sp.DEVNULL)
        except Exception as e:
            print(f"  ⚠ Ollama start failed: {e}", flush=True)
            return
        for _ in range(25):
            if _ollama_alive():
                break
            time.sleep(0.6)
    if not _ollama_alive():
        print("  ⚠ Ollama server did not come online — continuing without local model.", flush=True)
        return
    # Pull target model
    print(f"  … Pulling local model {m_tag} (first run may take a minute)...", flush=True)
    pr = _sh(f"{ollama_bin} pull {m_tag}", 900)
    if pr.returncode != 0:
        print(f"  ⚠ Pull failed for {m_tag}: {pr.stderr[:180]}", flush=True)
        return
    # Pre-warm model into VRAM so first chat is fast
    try:
        req_body = json.dumps({"model": m_tag, "prompt": "hi", "stream": False, "keep_alive": "30m"}).encode("utf-8")
        req = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=req_body, headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=120):
            pass
    except Exception:
        pass
    GPU_INFO["ready"] = True
    full_id = "local/" + m_tag
    if full_id not in LOCAL_MODELS:
        LOCAL_MODELS.append(full_id)
    print(f"  ✓ Local GPU model ready & loaded: {full_id} (FREE $0)", flush=True)

# ===================== FREEBUFF INTEGRATION (1-CLICK LOGIN + PTY BRIDGE) =====================
FB_LOGIN_TTL = 900   # login link stays alive 15 min (the link dies when the CLI process dies)
FB_INSTALL_LOCK = threading.Lock()
FREEBUFF_BIN = shutil.which("freebuff") or (os.path.join(BIN, "freebuff") if os.path.exists(os.path.join(BIN, "freebuff")) else None)
FB_LOCK = threading.Lock()
FB_LOGIN = {"running": False, "url": "", "log": "", "done": False, "error": "", "gen": 0, "proc": None, "expires": 0.0}
FB_TERM = {"proc": None, "fd": None, "buf": "", "base": 0, "running": False, "lock": threading.Lock()}
_URL_DONE_RE = re.compile(r'https?://[^\s\x1b"\'<>]+(?=\s)')

def _fb_cfg_dirs():
    dirs = []
    env_d = os.environ.get("FREEBUFF_CONFIG_DIR", "").strip()
    if env_d and os.path.isabs(env_d):
        dirs.append(env_d)
    for d in (os.path.join(HOME, ".config", "manicode"), os.path.join(HOME, ".config", "manicode-dev"), os.path.join(HOME, ".config", "manicode-staging")):
        if d not in dirs:
            dirs.append(d)
    return dirs

FREEBUFF_CREDS = os.path.join(_fb_cfg_dirs()[0], "credentials.json")

def _fb_has_token(obj):
    if isinstance(obj, dict):
        tok = obj.get("authToken")
        if isinstance(tok, str) and tok.strip():
            return True
        return any(_fb_has_token(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_fb_has_token(v) for v in obj)
    return False

def is_freebuff_logged_in():
    for d in _fb_cfg_dirs():
        fp = os.path.join(d, "credentials.json")
        if not os.path.isfile(fp):
            continue
        try:
            with open(fp, encoding="utf-8") as _f:
                if _fb_has_token(json.load(_f)):
                    return True
        except Exception:
            # half-written / unknown format: trust a non-trivial file
            try:
                if os.path.getsize(fp) > 20:
                    return True
            except OSError:
                pass
    return False

def _node_major():
    try:
        return int(_sh("node -v", 10).stdout.strip().lstrip("v").split(".")[0])
    except Exception:
        return 0

def _fb_find_bin():
    cands = [FREEBUFF_BIN, shutil.which("freebuff"), os.path.join(BIN, "freebuff"), os.path.join(HOME, ".local", "node", "bin", "freebuff")]
    try:
        r = _sh("npm prefix -g", 15)
        if r.returncode == 0 and r.stdout.strip():
            cands.append(os.path.join(r.stdout.strip(), "bin", "freebuff"))
    except Exception:
        pass
    for p in cands:
        if p and os.path.exists(p):
            return p
    return None

def ensure_freebuff_cli(log=None):
    """Install (or locate) the Freebuff CLI. Safe to call from many threads; installs once."""
    global FREEBUFF_BIN
    say = log or (lambda m: None)
    p = _fb_find_bin()
    if p and _node_major() >= 16:
        FREEBUFF_BIN = p
        return p
    if not INSTALL_FREEBUFF:
        return p
    with FB_INSTALL_LOCK:
        p = _fb_find_bin()
        if p and _node_major() >= 16:
            FREEBUFF_BIN = p
            return p
        if _node_major() < 18 and INSTALL_NODE:
            say("Installing Node.js 20 (Freebuff needs Node 18+)...")
            try:
                _ensure_node20()
            except Exception as e:
                say(f"Node install note: {e}")
        if not shutil.which("npm"):
            say("npm not found — cannot install Freebuff.")
            return None
        say("Installing Freebuff CLI (npm)...")
        r = _sh_live("npm install -g freebuff --no-audit --no-fund", "Freebuff npm install", timeout=300)
        p = _fb_find_bin()
        if not p:
            say("Global npm install failed — retrying into ~/.local ...")
            _sh_live(f"npm install -g --prefix {HOME}/.local freebuff --no-audit --no-fund", "Freebuff npm install (user prefix)", timeout=300)
            p = _fb_find_bin()
        if p:
            FREEBUFF_BIN = p
            return p
        _log_rt(f"  ⚠ Freebuff npm install note: {((r.stderr or '') + (r.stdout or ''))[-200:]}")
    return None

def _fb_prefetch_binary():
    """The npm package is a tiny launcher that downloads the real ~130MB binary on first run; do it early."""
    try:
        p = ensure_freebuff_cli()
        if p:
            sp.run([p, "--version"], stdin=sp.DEVNULL, stdout=sp.DEVNULL, stderr=sp.DEVNULL, timeout=240)
    except Exception:
        pass

def get_freebuff_status():
    logged = is_freebuff_logged_in()
    with FB_LOCK:
        left = int(max(0, FB_LOGIN["expires"] - time.time())) if FB_LOGIN["running"] else 0
        st = {
            "installed": bool(FREEBUFF_BIN or _fb_find_bin()),
            "logged_in": logged,
            "login_running": FB_LOGIN["running"],
            "login_url": FB_LOGIN["url"] if not logged else "",
            "login_log": FB_LOGIN["log"][-1500:],
            "login_error": FB_LOGIN["error"] if not logged else "",
            "login_expires_in": left,
            "term_running": bool(FB_TERM["running"]),
            "note": "1-time login (ad-funded free models). Interactive TUI is bridged into the chat box.",
        }
    return st

def _fb_kill(proc):
    if proc is None:
        return
    try:
        os.killpg(proc.pid, 9)
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass
    try:
        proc.wait(timeout=2)
    except Exception:
        pass

def _fb_set_winsize(fd, rows=50, cols=160):
    try:
        import fcntl, termios, struct
        fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))
    except Exception:
        pass

def _fb_spawn(args, cwd=None, rows=50, cols=160):
    """Start a CLI on a real PTY via Popen (no fork-in-threads hazards). Returns (proc, master_fd)."""
    import pty
    master, slave = pty.openpty()
    _fb_set_winsize(slave, rows, cols)
    env = dict(os.environ)
    env.pop("CI", None)
    env.update({"TERM": "xterm-256color", "NO_COLOR": "1", "COLUMNS": str(cols), "LINES": str(rows), "FORCE_COLOR": "0"})
    try:
        proc = sp.Popen(args, stdin=slave, stdout=slave, stderr=slave, cwd=cwd or WORKDIR, env=env, start_new_session=True, close_fds=True)
    except Exception:
        os.close(master)
        os.close(slave)
        raise
    os.close(slave)
    return proc, master

def start_freebuff_login(force=False):
    if is_freebuff_logged_in():
        with FB_LOCK:
            FB_LOGIN.update({"running": False, "done": True, "error": "", "url": ""})
        return get_freebuff_status()
    with FB_LOCK:
        if FB_LOGIN["running"] and not force and (time.time() < FB_LOGIN["expires"]):
            return get_freebuff_status()
        FB_LOGIN["gen"] += 1
        gen = FB_LOGIN["gen"]
        old = FB_LOGIN["proc"]
        FB_LOGIN.update({"running": True, "url": "", "log": "Starting Freebuff login...\n", "done": False, "error": "", "proc": None, "expires": time.time() + FB_LOGIN_TTL})
    _fb_kill(old)

    def _flog(msg):
        with FB_LOCK:
            if FB_LOGIN["gen"] == gen:
                FB_LOGIN["log"] = (FB_LOGIN["log"] + msg + "\n")[-4000:]

    def _run_login():
        import select, codecs
        proc = None
        master = None
        ok = False
        try:
            fb_bin = ensure_freebuff_cli(_flog)
            if not fb_bin:
                with FB_LOCK:
                    if FB_LOGIN["gen"] == gen:
                        FB_LOGIN["error"] = "Freebuff CLI could not be installed (needs Node.js 18+, npm and Internet)."
                return
            _flog("Launching `freebuff login` (first run downloads the binary — can take a minute)...")
            proc, master = _fb_spawn([fb_bin, "login"], WORKDIR, rows=40, cols=300)
            with FB_LOCK:
                if FB_LOGIN["gen"] != gen:
                    return
                FB_LOGIN["proc"] = proc
            dec = codecs.getincrementaldecoder("utf-8")("replace")
            text = ""
            deadline = time.time() + FB_LOGIN_TTL
            while time.time() < deadline:
                with FB_LOCK:
                    if FB_LOGIN["gen"] != gen:
                        return
                if is_freebuff_logged_in():
                    ok = True
                    break
                rl, _, _ = select.select([master], [], [], 0.5)
                if rl:
                    try:
                        chunk = os.read(master, 4096)
                    except OSError:
                        chunk = b""
                    if chunk:
                        text += _strip_ansi(dec.decode(chunk))
                        text = text[-6000:]
                        urls = [u.rstrip(".,;:)") for u in _URL_DONE_RE.findall(text + "\n")]
                        best = ""
                        for u in urls:
                            if "freebuff.com/login" in u or "auth_code=" in u:
                                best = u
                        if not best and urls:
                            best = urls[-1]
                        with FB_LOCK:
                            if FB_LOGIN["gen"] == gen:
                                FB_LOGIN["log"] = ("Starting Freebuff login...\n" + text)[-4000:]
                                if best:
                                    FB_LOGIN["url"] = best
                if proc.poll() is not None and not rl:
                    time.sleep(1.0)  # credentials may land just after exit
                    ok = is_freebuff_logged_in()
                    break
            if ok:
                with FB_LOCK:
                    if FB_LOGIN["gen"] == gen:
                        FB_LOGIN["log"] += "\n✓ Login complete!"
                        FB_LOGIN["done"] = True
                        FB_LOGIN["url"] = ""
                        FB_LOGIN["error"] = ""
            else:
                with FB_LOCK:
                    if FB_LOGIN["gen"] == gen:
                        FB_LOGIN["url"] = ""   # link is dead once the CLI process ends
                        FB_LOGIN["error"] = "Login link expired or the login process stopped. Tap “Restart Login Link” for a fresh one."
        except Exception as e:
            with FB_LOCK:
                if FB_LOGIN["gen"] == gen:
                    FB_LOGIN["error"] = f"Login error: {str(e)[:200]}"
        finally:
            _fb_kill(proc)
            if master is not None:
                try:
                    os.close(master)
                except OSError:
                    pass
            with FB_LOCK:
                if FB_LOGIN["gen"] == gen:
                    FB_LOGIN["running"] = False
                    FB_LOGIN["proc"] = None

    threading.Thread(target=_run_login, daemon=True).start()
    return get_freebuff_status()

def fb_term_start(cwd=None):
    fb_bin = ensure_freebuff_cli()
    if not fb_bin:
        return {"ok": False, "error": "Freebuff CLI not installed."}
    with FB_TERM["lock"]:
        if FB_TERM["running"]:
            return {"ok": True, "already": True}
        target = cwd if (cwd and os.path.isdir(cwd)) else WORKDIR
        try:
            proc, fd = _fb_spawn([fb_bin], target, rows=40, cols=140)
        except Exception as e:
            return {"ok": False, "error": str(e)}
        FB_TERM.update({"buf": "", "base": 0, "running": True, "proc": proc, "fd": fd})

    def _reader(proc_r, fd_r):
        import select, codecs
        dec = codecs.getincrementaldecoder("utf-8")("replace")
        while True:
            with FB_TERM["lock"]:
                if not FB_TERM["running"] or FB_TERM["fd"] != fd_r:
                    return
            try:
                rl, _, _ = select.select([fd_r], [], [], 0.3)
                if rl:
                    data = os.read(fd_r, 8192)
                    if not data:
                        break
                    clean = _strip_ansi(dec.decode(data))
                    with FB_TERM["lock"]:
                        FB_TERM["buf"] += clean
                        if len(FB_TERM["buf"]) > 60000:
                            cut = len(FB_TERM["buf"]) - 60000
                            FB_TERM["buf"] = FB_TERM["buf"][cut:]
                            FB_TERM["base"] += cut
                elif proc_r.poll() is not None:
                    break
            except (OSError, TypeError, ValueError):
                break
        with FB_TERM["lock"]:
            if FB_TERM["fd"] == fd_r:
                FB_TERM["running"] = False

    threading.Thread(target=_reader, args=(proc, fd), daemon=True).start()
    return {"ok": True}

def fb_term_send(text: str):
    with FB_TERM["lock"]:
        fd_w = FB_TERM["fd"]
        if not FB_TERM["running"] or fd_w is None:
            return {"ok": False, "error": "Freebuff terminal is not running."}
        try:
            os.write(fd_w, (text or "").encode("utf-8"))
            return {"ok": True}
        except OSError as e:
            FB_TERM["running"] = False
            return {"ok": False, "error": str(e)}

def fb_term_poll(offset: int = 0):
    """Offsets are absolute character counts (stay valid after the rolling buffer trims)."""
    with FB_TERM["lock"]:
        base = FB_TERM["base"]
        b = FB_TERM["buf"]
        total = base + len(b)
        off = max(base, min(int(offset or 0), total))
        return {"text": b[off - base:], "next": total, "running": FB_TERM["running"]}

def fb_term_stop():
    with FB_TERM["lock"]:
        proc, fd_c = FB_TERM["proc"], FB_TERM["fd"]
        FB_TERM.update({"running": False, "proc": None, "fd": None})
    _fb_kill(proc)
    if fd_c is not None:
        try:
            os.close(fd_c)
        except OSError:
            pass
    return {"ok": True}


# ===================== FREEBUFF REAL VT100 SCREEN BUFFER & BRIDGE =====================
FB_BRIDGE = {"proc": None, "fd": None, "screen": None, "running": False, "bp": False, "lock": threading.Lock(), "turn_lock": threading.Lock()}
_FB_CHROME_LINE_RE = re.compile(
    r'(?:Session active|hours? remaining|day streak|End session|'
    r'Enter a coding task|/ for commands|Type prompt or|\bctrl\+[a-z]\b|esc to interrupt|'
    r'Every streak day earns XP|May use data for AI training|'
    r'Freebuff v?\d|Welcome to Freebuff|left\s*[·•]\s*[\d.]+K|\(\d+%\)|'
    r'(?:working\s*\.?\s*){2,}|'
    r'^[\s─│┌┐└┘├┤┬┴┼╭╮╰╯═║▀▄█▌▐░▒▓■□▪▫△▽▲▼◆◇●○⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏•·|/\\\-_=+*×?>$🎁]+$)',
    re.I
)
_FB_TS_RE = re.compile(r'\[\d{1,2}:\d{2}\s*(?:AM|PM)\]', re.I)
_FB_BUSY_RE = re.compile(r'(?:esc to interrupt|[⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏]|\b(?:working|thinking|generating|planning|reading|editing|running)\b\s*(?:\.{2,}|…))', re.I)
_FB_READY_MARKERS = ("Enter a coding task", "/ for commands", "Type prompt or")

class _MiniVTScreen:
    """Lightweight pure-Python VT100 screen grid (with scrollback) so TUI redraws NEVER duplicate text."""
    def __init__(self, rows=50, cols=160, max_hist=2000):
        self.rows = rows
        self.cols = cols
        self.max_hist = max_hist
        self.grid = [[" "] * cols for _ in range(rows)]
        self.hist = []
        self.r = 0
        self.c = 0
        self._saved = (0, 0)
        self._esc_buf = ""
        self._in_esc = False
        self._in_osc = False

    def _scroll(self):
        top = "".join(self.grid.pop(0)).rstrip()
        self.hist.append(top)
        if len(self.hist) > self.max_hist:
            del self.hist[:len(self.hist) - self.max_hist]
        self.grid.append([" "] * self.cols)
        self.r = self.rows - 1

    def _newline(self):
        self.r += 1
        if self.r >= self.rows:
            self._scroll()

    def _clear_line(self, mode=0):
        row = self.grid[self.r]
        if mode == 2:
            self.grid[self.r] = [" "] * self.cols
        elif mode == 1:
            for i in range(0, min(self.c + 1, self.cols)):
                row[i] = " "
        else:
            for i in range(max(0, self.c), self.cols):
                row[i] = " "

    def _clear_screen(self, mode=2):
        if mode in (2, 3):
            self.grid = [[" "] * self.cols for _ in range(self.rows)]
            if mode == 3:
                self.hist = []
        elif mode == 0:
            self._clear_line(0)
            for rr in range(self.r + 1, self.rows):
                self.grid[rr] = [" "] * self.cols
        elif mode == 1:
            self._clear_line(1)
            for rr in range(0, self.r):
                self.grid[rr] = [" "] * self.cols

    def _handle_csi(self, body, final):
        private = body[:1] in ("?", ">", "<", "=")
        nums = []
        clean_b = body.lstrip("?><=")
        if clean_b:
            for p in clean_b.split(";"):
                nums.append(int(p) if p.isdigit() else 0)
        n1 = nums[0] if nums else 0
        k = max(1, n1)
        if private:
            if final in ("h", "l") and n1 in (47, 1047, 1049) and final == "h":
                self._clear_screen(2)
                self.r = self.c = 0
            return
        if final in ("H", "f"):
            rr = (nums[0] if len(nums) >= 1 and nums[0] > 0 else 1) - 1
            cc = (nums[1] if len(nums) >= 2 and nums[1] > 0 else 1) - 1
            self.r = max(0, min(self.rows - 1, rr))
            self.c = max(0, min(self.cols - 1, cc))
        elif final == "A":
            self.r = max(0, self.r - k)
        elif final == "B":
            self.r = min(self.rows - 1, self.r + k)
        elif final == "C":
            self.c = min(self.cols - 1, self.c + k)
        elif final == "D":
            self.c = max(0, self.c - k)
        elif final == "E":
            self.r = min(self.rows - 1, self.r + k)
            self.c = 0
        elif final == "F":
            self.r = max(0, self.r - k)
            self.c = 0
        elif final == "G":
            self.c = max(0, min(self.cols - 1, k - 1))
        elif final == "d":
            self.r = max(0, min(self.rows - 1, k - 1))
        elif final == "K":
            self._clear_line(n1)
        elif final == "J":
            self._clear_screen(n1)
        elif final == "X":
            for i in range(self.c, min(self.cols, self.c + k)):
                self.grid[self.r][i] = " "
        elif final == "P":
            row = self.grid[self.r]
            del row[self.c:self.c + k]
            row.extend([" "] * (self.cols - len(row)))
        elif final == "@":
            row = self.grid[self.r]
            row[self.c:self.c] = [" "] * k
            del row[self.cols:]
        elif final == "L":
            for _ in range(k):
                self.grid.insert(self.r, [" "] * self.cols)
                self.grid.pop()
        elif final == "M":
            for _ in range(k):
                if self.r < len(self.grid):
                    self.grid.pop(self.r)
                    self.grid.append([" "] * self.cols)
        elif final == "S":
            for _ in range(k):
                self.grid.pop(0)
                self.grid.append([" "] * self.cols)
        elif final == "T":
            for _ in range(k):
                self.grid.pop()
                self.grid.insert(0, [" "] * self.cols)
        elif final == "s":
            self._saved = (self.r, self.c)
        elif final == "u":
            self.r, self.c = self._saved

    def feed(self, text: str):
        for ch in text:
            if self._in_osc:
                if ch == "\x07":
                    self._in_osc = False
                elif ch == "\x1b":          # ST = ESC \
                    self._in_osc = False
                    self._in_esc = True
                    self._esc_buf = ""
                continue
            if self._in_esc:
                if not self._esc_buf and ch == "]":
                    self._in_osc = True
                    self._in_esc = False
                    continue
                if not self._esc_buf and ch == "[":
                    self._esc_buf = "["
                    continue
                if self._esc_buf.startswith("["):
                    self._esc_buf += ch
                    if "@" <= ch <= "~":
                        self._handle_csi(self._esc_buf[1:-1], ch)
                        self._in_esc = False
                        self._esc_buf = ""
                    elif len(self._esc_buf) > 40:
                        self._in_esc = False
                        self._esc_buf = ""
                    continue
                # single-char escapes
                if ch == "7":
                    self._saved = (self.r, self.c)
                elif ch == "8":
                    self.r, self.c = self._saved
                elif ch == "M":
                    self.r = max(0, self.r - 1)
                elif ch == "D":
                    self._newline()
                elif ch == "E":
                    self._newline()
                    self.c = 0
                elif ch == "c":
                    self._clear_screen(2)
                    self.r = self.c = 0
                self._in_esc = False
                self._esc_buf = ""
                continue
            if ch == "\x1b":
                self._in_esc = True
                self._esc_buf = ""
            elif ch == "\r":
                self.c = 0
            elif ch == "\n":
                self._newline()
            elif ch == "\b":
                self.c = max(0, self.c - 1)
            elif ch == "\t":
                self.c = min(self.cols - 1, ((self.c // 8) + 1) * 8)
            elif ord(ch) >= 32 and ord(ch) != 127:
                if self.c >= self.cols:
                    self._newline()
                    self.c = 0
                self.grid[self.r][self.c] = ch
                self.c += 1

    def get_lines(self, with_history=False):
        out = [h for h in self.hist if h] if with_history else []
        for row in self.grid:
            ln = "".join(row).rstrip()
            if ln:
                out.append(ln)
        return out

def _fb_clean_lines(raw_lines, prompt_text=""):
    p_flat = re.sub(r'\s+', ' ', (prompt_text or "").strip()).lower()
    p_head = p_flat[:24]
    cleaned = []
    for ln in raw_lines:
        ln = re.sub(r'[─│┌┐└┘├┤┬┴┼╭╮╰╯═║▀▄█▌▐░▒▓■□▪▫△▽▲▼◆◇●○⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏🎁]+', ' ', ln)
        ln = _FB_TS_RE.sub("", ln)
        ln = re.sub(r'(?:working\s*\.?\s*){2,}', ' ', ln, flags=re.I)
        ln = re.sub(r'\s{2,}', ' ', ln).strip()
        if not ln:
            continue
        if _FB_CHROME_LINE_RE.search(ln):
            continue
        if re.match(r'^[·•]?\s*\d+(?:\.\d+)?s\s*$', ln):
            continue
        if re.match(r'^\d+m left\b', ln, re.I):
            continue
        cleaned.append(ln)
    if p_head:
        last_echo_idx = -1
        for i, ln in enumerate(cleaned):
            low = ln.lower()
            if p_head in low or (len(low) >= 12 and low in p_flat):
                last_echo_idx = i
        if last_echo_idx != -1:
            cleaned = cleaned[last_echo_idx + 1:]
    joined = "\n".join(cleaned).strip()
    if not joined:
        return ""
    m_bn = re.search(r'(?:Checking what capabilities|Thinking\s*\.\.\.).*?([\u0980-\u09FF].*)', joined, re.S)
    if m_bn and len(m_bn.group(1).strip()) >= 15:
        joined = m_bn.group(1).strip()
    else:
        joined = re.sub(r'^(?:Checking what capabilities[^\n]*\n?)+', '', joined, flags=re.I).strip()
    return joined.strip()

def _fb_screen_text():
    with FB_BRIDGE["lock"]:
        scr = FB_BRIDGE["screen"]
        return scr.get_lines(with_history=True) if scr is not None else []

_FB_LOGIN_SCREEN_RE = re.compile(r'(?:cli_flow=|auth_code=|press enter to login|appears to be invalid|please log in again)', re.I)

def _fb_invalidate_creds():
    """The CLI told us the stored key is dead: park it so status flips back to 'login needed'."""
    for d in _fb_cfg_dirs():
        fp = os.path.join(d, "credentials.json")
        if os.path.isfile(fp):
            try:
                os.replace(fp, fp + ".invalid")
            except OSError:
                pass

def fb_bridge_stop():
    with FB_BRIDGE["lock"]:
        proc, fd = FB_BRIDGE["proc"], FB_BRIDGE["fd"]
        FB_BRIDGE.update({"running": False, "proc": None, "fd": None, "screen": None, "bp": False})
    _fb_kill(proc)
    if fd is not None:
        try:
            os.close(fd)
        except OSError:
            pass

def fb_bridge_ensure(cwd=None, emit=None):
    fb_bin = ensure_freebuff_cli()
    if not fb_bin:
        return False, "Freebuff CLI not installed (requires Node.js 18+ & npm)."
    if not is_freebuff_logged_in():
        return False, "FREEBUFF_NOT_LOGGED_IN"
    with FB_BRIDGE["lock"]:
        alive = FB_BRIDGE["running"] and FB_BRIDGE["fd"] is not None and FB_BRIDGE["screen"] is not None and FB_BRIDGE["proc"] is not None and FB_BRIDGE["proc"].poll() is None
    if alive:
        return True, ""
    fb_bridge_stop()
    target = cwd if (cwd and os.path.isdir(cwd)) else WORKDIR
    try:
        proc, fd = _fb_spawn([fb_bin, "--cwd", target], target, rows=50, cols=160)
    except Exception as e:
        return False, f"Freebuff launch error: {e}"
    with FB_BRIDGE["lock"]:
        FB_BRIDGE.update({"proc": proc, "fd": fd, "screen": _MiniVTScreen(rows=50, cols=160), "running": True, "bp": False})

    def _bridge_reader(proc_r, fd_r):
        import select, codecs
        dec = codecs.getincrementaldecoder("utf-8")("replace")
        while True:
            with FB_BRIDGE["lock"]:
                if not FB_BRIDGE["running"] or FB_BRIDGE["fd"] != fd_r:
                    return
            try:
                rl, _, _ = select.select([fd_r], [], [], 0.25)
                if rl:
                    data = os.read(fd_r, 8192)
                    if not data:
                        break
                    txt = dec.decode(data)
                    with FB_BRIDGE["lock"]:
                        if "\x1b[?2004h" in txt:
                            FB_BRIDGE["bp"] = True
                        if "\x1b[?2004l" in txt:
                            FB_BRIDGE["bp"] = False
                        if FB_BRIDGE["screen"] is not None:
                            FB_BRIDGE["screen"].feed(txt)
                elif proc_r.poll() is not None:
                    break
            except (OSError, TypeError, ValueError):
                break
        with FB_BRIDGE["lock"]:
            if FB_BRIDGE["fd"] == fd_r:
                FB_BRIDGE["running"] = False

    threading.Thread(target=_bridge_reader, args=(proc, fd), daemon=True).start()
    deadline = time.time() + 40.0
    nudged = 0
    while time.time() < deadline:
        with FB_BRIDGE["lock"]:
            if not FB_BRIDGE["running"]:
                return False, "Freebuff exited during startup."
            scr = FB_BRIDGE["screen"]
            lines = scr.get_lines() if scr else []
        blob = "\n".join(lines)
        if any(mk in blob for mk in _FB_READY_MARKERS):
            return True, ""
        low = blob.lower()
        if _FB_LOGIN_SCREEN_RE.search(blob):
            fb_bridge_stop()
            _fb_invalidate_creds()
            return False, "FREEBUFF_NOT_LOGGED_IN"
        if emit and lines:
            emit({"type": "status", "text": ("Freebuff: " + lines[-1].strip())[:80]})
        if nudged < 4 and any(k in low for k in ("press enter", "press any key", "(y/n)", "trust this", "continue?")):
            nudged += 1
            try:
                os.write(fd, b"\r")
            except OSError:
                pass
            time.sleep(1.0)
            continue
        time.sleep(0.4)
    return True, ""   # screen markers differ between versions — try anyway

def _fb_type_prompt(fd_w, text):
    with FB_BRIDGE["lock"]:
        bp = FB_BRIDGE["bp"]
    data = text.encode("utf-8")
    if bp:
        data = b"\x1b[200~" + data + b"\x1b[201~"
    for i in range(0, len(data), 1024):
        os.write(fd_w, data[i:i + 1024])
        time.sleep(0.02)
    time.sleep(0.4)
    os.write(fd_w, b"\r")

def run_freebuff_bridge(prompt: str, emit, is_stopped, cwd=None, timeout_s=600):
    ok, err = fb_bridge_ensure(cwd, emit)
    if not ok:
        return None, err
    if not FB_BRIDGE["turn_lock"].acquire(blocking=False):
        return None, "Freebuff is busy with another request. Wait a moment and retry."
    try:
        with FB_BRIDGE["lock"]:
            fd_w = FB_BRIDGE["fd"]
            if not FB_BRIDGE["running"] or fd_w is None or FB_BRIDGE["screen"] is None:
                return None, "Freebuff session stopped unexpectedly."
        clean_prompt = re.sub(r'[\r\n]+', ' ', (prompt or "").strip())[:8000]
        if not clean_prompt:
            return None, "Empty prompt."
        emit({"type": "status", "text": "Freebuff thinking..."})
        emit({"type": "tool", "label": "freebuff (interactive session)", "kind": "term", "output": f"cwd: {cwd or WORKDIR}"})
        before_n = len(_fb_screen_text())
        _fb_type_prompt(fd_w, clean_prompt)

        t0 = time.time()
        last_change = t0
        last_snap = ""
        last_status = ""
        last_hb = t0
        while time.time() - t0 < timeout_s:
            if is_stopped():
                try:
                    os.write(fd_w, b"\x03")
                except OSError:
                    pass
                break
            time.sleep(0.5)
            with FB_BRIDGE["lock"]:
                alive = FB_BRIDGE["running"]
            all_lines = _fb_screen_text()
            visible = [ln for ln in all_lines]
            cleaned = _fb_clean_lines(visible, clean_prompt)
            busy = any(_FB_BUSY_RE.search(ln) for ln in visible[-12:])
            if cleaned != last_snap:
                last_snap = cleaned
                last_change = time.time()
                tail = cleaned.splitlines()[-1] if cleaned else ""
                if tail and tail != last_status:
                    last_status = tail
                    emit({"type": "status", "text": ("Freebuff: " + tail)[:90]})
            elif time.time() - last_hb >= 5:
                emit({"type": "status", "text": f"Freebuff working... {int(time.time() - t0)}s"})
            if time.time() - last_hb >= 5:
                last_hb = time.time()
            idle = time.time() - last_change
            tail_lines = all_lines[-8:]
            if (time.time() - t0) < 30 and not any(mk in ln for ln in all_lines for mk in _FB_READY_MARKERS) and _FB_LOGIN_SCREEN_RE.search("\n".join(all_lines)):
                fb_bridge_stop()
                _fb_invalidate_creds()
                return None, "FREEBUFF_NOT_LOGGED_IN"
            has_prompt_back = any(mk in ln for ln in tail_lines for mk in _FB_READY_MARKERS)
            if (time.time() - t0) > 3.0 and not busy and idle >= 3.0 and (has_prompt_back or idle >= 8.0):
                break
            if not alive:
                break

        reply = last_snap
        if not reply:
            return None, "Freebuff returned no readable output (session may need re-login)."
        emit({"type": "token", "text": reply})
        return reply, None
    except Exception as e:
        return None, f"Freebuff bridge error: {e}"
    finally:
        FB_BRIDGE["turn_lock"].release()

# ====================================================================================


# ===================== GOOGLE DRIVE AUTO-NUMBERED SESSION BACKUP & SYNC =====================
GDRIVE_LOCK = threading.Lock()
GDRIVE_STATE = {
    "connected": False,
    "mode": "",            # "colab_mount" or "oauth_api"
    "folder_name": "",     # e.g. "Adda (1) 2026-12-18 16-30"
    "folder_id": "",       # Drive API folder ID (when using oauth_api)
    "mount_path": "",      # Local path on Colab mount
    "access_token": "",    # Drive OAuth access token (Kaggle / API mode)
    "last_sync": 0.0,
    "last_sync_count": 0,
    "last_error": "",
    "synced_meta": {},     # rel_path -> (mtime, size)
    "loop_started": False,
}

def _gd_next_session_name(existing_names):
    max_n = 0
    for nm in existing_names:
        if not nm:
            continue
        if nm.strip() == "Adda":
            max_n = max(max_n, 1)
        m = re.match(r'^Adda\s*\((\d+)\)', nm.strip(), re.I)
        if m:
            max_n = max(max_n, int(m.group(1)))
        m2 = re.match(r'^Adda\s+(\d+)\b', nm.strip(), re.I)
        if m2:
            max_n = max(max_n, int(m2.group(1)))
    nxt = max_n + 1
    stamp = time.strftime("%Y-%m-%d %H-%M")
    return f"Adda ({nxt}) {stamp}"

def _gd_api_req(url, token, method="GET", data=None, content_type="application/json"):
    hdrs = {"Authorization": f"Bearer {token}"}
    if content_type:
        hdrs["Content-Type"] = content_type
    req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
    with urllib.request.urlopen(req, timeout=45) as resp:
        return resp.read()

def gdrive_connect_colab():
    if not IS_COLAB:
        return {"ok": False, "error": "Native Drive mount is only available on Google Colab. Use OAuth token on Kaggle."}
    try:
        from google.colab import drive
        mount_root = "/content/drive"
        if not os.path.isdir(os.path.join(mount_root, "MyDrive")):
            return {"ok": False, "error": "Drive not mounted yet. Run: from google.colab import drive; drive.mount('/content/drive') in a Colab cell first, then tap Continue with Google again."}
        my_drive = os.path.join(mount_root, "MyDrive")
        existing = [d for d in os.listdir(my_drive) if os.path.isdir(os.path.join(my_drive, d)) and d.lower().startswith("adda")]
        fname = _gd_next_session_name(existing)
        fpath = os.path.join(my_drive, fname)
        os.makedirs(fpath, exist_ok=True)
        os.makedirs(os.path.join(fpath, "outputs"), exist_ok=True)
        os.makedirs(os.path.join(fpath, "inputs"), exist_ok=True)
        with GDRIVE_LOCK:
            GDRIVE_STATE.update({
                "connected": True, "mode": "colab_mount",
                "folder_name": fname, "mount_path": fpath,
                "folder_id": "", "last_error": "", "synced_meta": {},
            })
        _gd_start_backup_loop()
        gdrive_sync_now()
        return gdrive_status()
    except Exception as e:
        with GDRIVE_LOCK:
            GDRIVE_STATE["last_error"] = str(e)[:200]
        return {"ok": False, "error": str(e)}


def _ensure_rclone_bin():
    rc = shutil.which("rclone")
    if rc:
        return rc
    _sh_live("curl -fsSL https://rclone.org/install.sh | bash", "Installing rclone for permanent Drive sync", timeout=180)
    return shutil.which("rclone")

def gdrive_connect_rclone_token(token_json_str: str):
    raw = (token_json_str or "").strip()
    if not raw:
        return {"ok": False, "error": 'Paste the JSON token from: rclone authorize "drive"'}
    try:
        # Validate JSON (accepts raw token object or pasted snippet containing {...})
        m = re.search(r'\{.*\}', raw, re.S)
        tok_obj = json.loads(m.group(0) if m else raw)
        if not tok_obj.get("access_token") and not tok_obj.get("refresh_token"):
            return {"ok": False, "error": "Invalid rclone token JSON (missing access_token / refresh_token)."}
        tok_str = json.dumps(tok_obj)
    except Exception as e:
        return {"ok": False, "error": f"Invalid JSON token: {e}"}
    rc_bin = _ensure_rclone_bin()
    if not rc_bin:
        return {"ok": False, "error": "rclone could not be installed."}
    conf_dir = os.path.join(HOME, ".config", "rclone")
    os.makedirs(conf_dir, exist_ok=True)
    conf_path = os.path.join(conf_dir, "rclone.conf")
    with open(conf_path, "w", encoding="utf-8") as _f:
        _f.write(
            "[adda_gdrive]\n"
            "type = drive\n"
            "scope = drive\n"
            f"token = {tok_str}\n"
        )
    try:
        r = _sh(f'"{rc_bin}" lsd adda_gdrive: --fast-list', 45)
        if r.returncode != 0:
            return {"ok": False, "error": f"rclone Drive check failed: {(r.stderr or r.stdout)[:180]}"}
        existing = []
        for ln in (r.stdout or "").splitlines():
            parts = ln.strip().split(None, 4)
            if len(parts) >= 5 and parts[4].lower().startswith("adda"):
                existing.append(parts[4])
        fname = _gd_next_session_name(existing)
        _sh(f'"{rc_bin}" mkdir "adda_gdrive:{fname}"', 30)
        with GDRIVE_LOCK:
            GDRIVE_STATE.update({
                "connected": True,
                "mode": "rclone",
                "folder_name": fname,
                "folder_id": "",
                "mount_path": "",
                "last_error": "",
                "synced_meta": {},
            })
        _gd_start_backup_loop()
        gdrive_sync_now()
        return gdrive_status()
    except Exception as e:
        with GDRIVE_LOCK:
            GDRIVE_STATE["last_error"] = str(e)[:200]
        return {"ok": False, "error": str(e)}

def gdrive_connect_token(token: str):
    tok = (token or "").strip()
    if not tok:
        return {"ok": False, "error": "Access token is required."}
    try:
        # List existing Adda folders in My Drive root
        q_str = urllib.parse.quote("mimeType='application/vnd.google-apps.folder' and trashed=false and name contains 'Adda'")
        raw = _gd_api_req(f"https://www.googleapis.com/drive/v3/files?q={q_str}&fields=files(id,name)&pageSize=100", tok)
        files = json.loads(raw.decode("utf-8")).get("files", [])
        fname = _gd_next_session_name([f.get("name", "") for f in files])
        body = json.dumps({"name": fname, "mimeType": "application/vnd.google-apps.folder"}).encode("utf-8")
        created = json.loads(_gd_api_req("https://www.googleapis.com/drive/v3/files?fields=id,name", tok, method="POST", data=body).decode("utf-8"))
        fid = created.get("id", "")
        with GDRIVE_LOCK:
            GDRIVE_STATE.update({
                "connected": True, "mode": "oauth_api",
                "folder_name": fname, "folder_id": fid,
                "mount_path": "", "access_token": tok,
                "last_error": "", "synced_meta": {},
            })
        _gd_start_backup_loop()
        gdrive_sync_now()
        return gdrive_status()
    except Exception as e:
        with GDRIVE_LOCK:
            GDRIVE_STATE["last_error"] = str(e)[:220]
        return {"ok": False, "error": f"Drive API error: {e}"}

def gdrive_status():
    with GDRIVE_LOCK:
        return {
            "ok": True,
            "env": ENV_NAME,
            "connected": GDRIVE_STATE["connected"],
            "mode": GDRIVE_STATE["mode"],
            "folder_name": GDRIVE_STATE["folder_name"],
            "folder_id": GDRIVE_STATE["folder_id"],
            "last_sync": GDRIVE_STATE["last_sync"],
            "last_sync_count": GDRIVE_STATE["last_sync_count"],
            "last_error": GDRIVE_STATE["last_error"],
            "auto_interval_s": 120,
        }

def _gd_iter_local_files():
    items = []
    if os.path.isfile(STATE_FILE):
        items.append(("gemini_gui_state.json", STATE_FILE))
    for sub, root_d in (("outputs", OUTPUT_DIR), ("inputs", INPUT_DIR)):
        if not os.path.isdir(root_d):
            continue
        for r, _, fs in os.walk(root_d):
            for fn in fs:
                fp = os.path.join(r, fn)
                rel = os.path.join(sub, os.path.relpath(fp, root_d)).replace("\\", "/")
                items.append((rel, fp))
    return items

def gdrive_sync_now():
    _gd_refresh_if_needed()
    with GDRIVE_LOCK:
        if not GDRIVE_STATE["connected"]:
            return {"ok": False, "error": "Google Drive not connected."}
        mode = GDRIVE_STATE["mode"]
        mount_p = GDRIVE_STATE["mount_path"]
        fid = GDRIVE_STATE["folder_id"]
        tok = GDRIVE_STATE["access_token"]
        meta = dict(GDRIVE_STATE["synced_meta"])
    count = 0
    try:
        for rel, fp in _gd_iter_local_files():
            if not os.path.isfile(fp):
                continue
            st = os.stat(fp)
            sig = (int(st.st_mtime), int(st.st_size))
            if meta.get(rel) == sig:
                continue
            if mode == "colab_mount" and mount_p:
                dst = os.path.join(mount_p, rel)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(fp, dst)
                meta[rel] = sig
                count += 1
            elif mode == "oauth_api" and fid and tok:
                # Simple multipart upload into the session Drive folder
                safe_name = rel.replace("/", "__")
                q_str = urllib.parse.quote(f"'{fid}' in parents and name='{safe_name}' and trashed=false")
                found = json.loads(_gd_api_req(f"https://www.googleapis.com/drive/v3/files?q={q_str}&fields=files(id,name)", tok).decode("utf-8")).get("files", [])
                with open(fp, "rb") as fbin:
                    raw = fbin.read()
                if found:
                    ex_id = found[0]["id"]
                    _gd_api_req(f"https://www.googleapis.com/upload/drive/v3/files/{ex_id}?uploadType=media", tok, method="PATCH", data=raw, content_type="application/octet-stream")
                else:
                    boundary = "===ADDA_GD==="
                    metadata = json.dumps({"name": safe_name, "parents": [fid]})
                    body = (
                        f"--{boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{metadata}\r\n"
                        f"--{boundary}\r\nContent-Type: application/octet-stream\r\n\r\n"
                    ).encode("utf-8") + raw + f"\r\n--{boundary}--\r\n".encode("utf-8")
                    _gd_api_req("https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart", tok, method="POST", data=body, content_type=f"multipart/related; boundary={boundary}")
                meta[rel] = sig
                count += 1
        if mode == "rclone":
            rc_bin = _ensure_rclone_bin()
            fname = GDRIVE_STATE["folder_name"]
            if rc_bin and fname:
                if os.path.isfile(STATE_FILE):
                    _sh(f'"{rc_bin}" copyto "{STATE_FILE}" "adda_gdrive:{fname}/gemini_gui_state.json"', 60)
                    count += 1
                if os.path.isdir(OUTPUT_DIR):
                    _sh(f'"{rc_bin}" copy "{OUTPUT_DIR}" "adda_gdrive:{fname}/outputs" --update', 180)
                    count += 1
                if os.path.isdir(INPUT_DIR):
                    _sh(f'"{rc_bin}" copy "{INPUT_DIR}" "adda_gdrive:{fname}/inputs" --update', 180)
                    count += 1
        with GDRIVE_LOCK:
            GDRIVE_STATE["synced_meta"] = meta
            GDRIVE_STATE["last_sync"] = time.time()
            GDRIVE_STATE["last_sync_count"] = count
            GDRIVE_STATE["last_error"] = ""
        return {"ok": True, "synced": count, "folder_name": GDRIVE_STATE["folder_name"]}
    except Exception as e:
        with GDRIVE_LOCK:
            GDRIVE_STATE["last_error"] = str(e)[:200]
        return {"ok": False, "error": str(e)}

def gdrive_list_files():
    with GDRIVE_LOCK:
        if not GDRIVE_STATE["connected"]:
            return {"ok": False, "files": [], "error": "Not connected"}
        mode, mount_p, fid, tok = GDRIVE_STATE["mode"], GDRIVE_STATE["mount_path"], GDRIVE_STATE["folder_id"], GDRIVE_STATE["access_token"]
    files = []
    try:
        if mode == "colab_mount" and mount_p and os.path.isdir(mount_p):
            for r, _, fs in os.walk(mount_p):
                for fn in fs:
                    fp = os.path.join(r, fn)
                    rel = os.path.relpath(fp, mount_p).replace("\\", "/")
                    st = os.stat(fp)
                    files.append({"id": rel, "name": fn, "rel": rel, "size": st.st_size, "mtime": st.st_mtime})
        elif mode == "oauth_api" and fid and tok:
            q_str = urllib.parse.quote(f"'{fid}' in parents and trashed=false")
            raw = _gd_api_req(f"https://www.googleapis.com/drive/v3/files?q={q_str}&fields=files(id,name,size,modifiedTime)&pageSize=100", tok)
            for f in json.loads(raw.decode("utf-8")).get("files", []):
                files.append({"id": f["id"], "name": f["name"], "rel": f["name"], "size": int(f.get("size") or 0), "mtime": 0})
        if mode == "rclone":
            rc_bin = _ensure_rclone_bin()
            fname = GDRIVE_STATE["folder_name"]
            if rc_bin and fname:
                r = _sh(f'"{rc_bin}" lsjson "adda_gdrive:{fname}" -R --files-only', 45)
                if r.returncode == 0:
                    for it in json.loads(r.stdout or "[]"):
                        files.append({"id": it.get("Path", ""), "name": it.get("Name", ""), "rel": it.get("Path", ""), "size": int(it.get("Size") or 0), "mtime": 0})
        return {"ok": True, "folder_name": GDRIVE_STATE["folder_name"], "files": files}
    except Exception as e:
        return {"ok": False, "files": [], "error": str(e)}

def gdrive_import_file(file_id: str, name: str):
    with GDRIVE_LOCK:
        if not GDRIVE_STATE["connected"]:
            return {"ok": False, "error": "Not connected"}
        mode, mount_p, tok = GDRIVE_STATE["mode"], GDRIVE_STATE["mount_path"], GDRIVE_STATE["access_token"]
    safe_fn = os.path.basename((name or file_id).replace("__", "/")) or "drive_file"
    dst = os.path.join(INPUT_DIR, safe_fn)
    try:
        if mode == "colab_mount" and mount_p:
            src = os.path.join(mount_p, file_id)
            if not os.path.isfile(src):
                return {"ok": False, "error": "File not found in Drive folder."}
            shutil.copy2(src, dst)
        elif mode == "oauth_api" and tok:
            raw = _gd_api_req(f"https://www.googleapis.com/drive/v3/files/{urllib.parse.quote(file_id)}?alt=media", tok)
            with open(dst, "wb") as f:
                f.write(raw)
        if mode == "rclone":
            rc_bin = _ensure_rclone_bin()
            fname = GDRIVE_STATE["folder_name"]
            if not rc_bin or not fname:
                return {"ok": False, "error": "rclone Drive not ready."}
            r = _sh(f'"{rc_bin}" copyto "adda_gdrive:{fname}/{file_id}" "{dst}"', 90)
            if r.returncode != 0:
                return {"ok": False, "error": (r.stderr or r.stdout)[:160]}
        return {"ok": True, "name": safe_fn, "full_path": dst, "rel": "inputs/" + safe_fn}
    except Exception as e:
        return {"ok": False, "error": str(e)}


GDRIVE_CLIENT_ID = os.environ.get("GDRIVE_CLIENT_ID", "").strip()
GDRIVE_CLIENT_SECRET = os.environ.get("GDRIVE_CLIENT_SECRET", "").strip()
GDRIVE_STATE.setdefault("refresh_token", "")
GDRIVE_STATE.setdefault("token_expiry", 0.0)
GDRIVE_STATE.setdefault("public_url", "")

def gdrive_save_oauth_client(cid: str, csec: str):
    global GDRIVE_CLIENT_ID, GDRIVE_CLIENT_SECRET
    cid = (cid or "").strip()
    csec = (csec or "").strip()
    if not cid or not csec:
        return {"ok": False, "error": "Both Client ID and Client Secret are required."}
    GDRIVE_CLIENT_ID = cid
    GDRIVE_CLIENT_SECRET = csec
    try:
        with open(os.path.join(HOME, ".adda_gdrive_oauth.json"), "w", encoding="utf-8") as _f:
            json.dump({"client_id": cid, "client_secret": csec}, _f)
    except Exception:
        pass
    return {"ok": True, "configured": True}

def _gd_load_oauth_client():
    global GDRIVE_CLIENT_ID, GDRIVE_CLIENT_SECRET
    if GDRIVE_CLIENT_ID and GDRIVE_CLIENT_SECRET:
        return GDRIVE_CLIENT_ID, GDRIVE_CLIENT_SECRET
    fp = os.path.join(HOME, ".adda_gdrive_oauth.json")
    if os.path.isfile(fp):
        try:
            with open(fp, encoding="utf-8") as _f:
                d = json.load(_f)
            GDRIVE_CLIENT_ID = d.get("client_id", "").strip()
            GDRIVE_CLIENT_SECRET = d.get("client_secret", "").strip()
        except Exception:
            pass
    return GDRIVE_CLIENT_ID, GDRIVE_CLIENT_SECRET

def gdrive_build_auth_url():
    cid, csec = _gd_load_oauth_client()
    pub = GDRIVE_STATE.get("public_url", "").rstrip("/")
    if not cid or not csec:
        return None, "OAuth Client ID/Secret not configured yet. Open 'One-time Google OAuth Setup' below."
    if not pub:
        return None, "Public tunnel URL not ready yet."
    redir = pub + "/gdrive_callback"
    params = urllib.parse.urlencode({
        "client_id": cid,
        "redirect_uri": redir,
        "response_type": "code",
        "scope": "https://www.googleapis.com/auth/drive.file",
        "access_type": "offline",
        "prompt": "consent",
        "state": ACCESS_TOKEN,
    })
    return "https://accounts.google.com/o/oauth2/v2/auth?" + params, ""

def gdrive_exchange_code(code: str):
    cid, csec = _gd_load_oauth_client()
    pub = GDRIVE_STATE.get("public_url", "").rstrip("/")
    if not cid or not csec or not pub:
        return {"ok": False, "error": "OAuth Client ID/Secret or public URL missing."}
    redir = pub + "/gdrive_callback"
    data = urllib.parse.urlencode({
        "code": code,
        "client_id": cid,
        "client_secret": csec,
        "redirect_uri": redir,
        "grant_type": "authorization_code",
    }).encode("utf-8")
    try:
        req = urllib.request.Request(
            "https://oauth2.googleapis.com/token",
            data=data,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            tok_d = json.loads(resp.read().decode("utf-8"))
        at = tok_d.get("access_token", "")
        rt = tok_d.get("refresh_token", "")
        exp = time.time() + float(tok_d.get("expires_in", 3500)) - 60
        if not at:
            return {"ok": False, "error": "No access_token returned by Google."}
        with GDRIVE_LOCK:
            GDRIVE_STATE["refresh_token"] = rt or GDRIVE_STATE.get("refresh_token", "")
            GDRIVE_STATE["token_expiry"] = exp
        return gdrive_connect_token(at)
    except Exception as e:
        return {"ok": False, "error": f"Token exchange failed: {e}"}

def _gd_refresh_if_needed():
    with GDRIVE_LOCK:
        mode = GDRIVE_STATE.get("mode")
        rt = GDRIVE_STATE.get("refresh_token", "")
        exp = float(GDRIVE_STATE.get("token_expiry", 0.0) or 0.0)
    if mode != "oauth_api" or not rt or time.time() < exp:
        return
    cid, csec = _gd_load_oauth_client()
    if not cid or not csec:
        return
    try:
        data = urllib.parse.urlencode({
            "client_id": cid,
            "client_secret": csec,
            "refresh_token": rt,
            "grant_type": "refresh_token",
        }).encode("utf-8")
        req = urllib.request.Request(
            "https://oauth2.googleapis.com/token",
            data=data,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=25) as resp:
            d = json.loads(resp.read().decode("utf-8"))
        if d.get("access_token"):
            with GDRIVE_LOCK:
                GDRIVE_STATE["access_token"] = d["access_token"]
                GDRIVE_STATE["token_expiry"] = time.time() + float(d.get("expires_in", 3500)) - 60
    except Exception:
        pass

def _gd_start_backup_loop():
    with GDRIVE_LOCK:
        if GDRIVE_STATE["loop_started"]:
            return
        GDRIVE_STATE["loop_started"] = True
    def _loop():
        while True:
            time.sleep(120)
            if GDRIVE_STATE.get("connected"):
                gdrive_sync_now()
    threading.Thread(target=_loop, daemon=True).start()

SETUP_STATUS = {"claude": False, "opencode": False, "skills": 0, "done": False}
OPENCODE_BIN = shutil.which("opencode") or (os.path.expanduser("~/.opencode/bin/opencode") if os.path.exists(os.path.expanduser("~/.opencode/bin/opencode")) else None)
CLAUDE_BIN = shutil.which("claude") or (os.path.join(BIN, "claude") if os.path.exists(os.path.join(BIN, "claude")) else None)

def _run_setup_all():
    global OPENCODE_BIN, CLAUDE_BIN
    t_all = time.time()
    _log_rt("▶ Starting Adda setup (real-time progress enabled)...")
    try:
        write_claude_config()
        _log_rt("✓ Claude config + CLAUDE.md + blender-3d ready")
    except Exception as e:
        _log_rt(f"⚠ Claude config note: {e}")

    # 1) OpenCode CLI
    if INSTALL_OPENCODE_CLI and not OPENCODE_BIN:
        _log_rt("⏳ Installing OpenCode CLI...")
        OPENCODE_BIN = ensure_opencode_cli()
    SETUP_STATUS["opencode"] = bool(OPENCODE_BIN)
    _log_rt(f"{'✓' if OPENCODE_BIN else '⚠'} OpenCode CLI: {OPENCODE_BIN or 'not installed'}")

    # 2) Claude Code CLI
    if INSTALL_CLAUDE_CLI and not CLAUDE_BIN:
        _log_rt("⏳ Installing Claude Code CLI (standalone, no npm needed)...")
        CLAUDE_BIN = ensure_claude_cli()
    SETUP_STATUS["claude"] = bool(CLAUDE_BIN)
    _log_rt(f"{'✓' if CLAUDE_BIN else '⚠'} Claude Code CLI: {CLAUDE_BIN or 'not installed'}")

    # 3) Freebuff CLI — RIGHT AFTER CLAUDE CODE (auto-installs Node.js 20 if missing)
    if INSTALL_FREEBUFF:
        try:
            if INSTALL_NODE and not shutil.which("npm"):
                _ensure_node20()
            _log_rt("⏳ Installing Freebuff CLI (right after Claude Code)...")
            fb_p = ensure_freebuff_cli(lambda m: _log_rt(f"  {m}"))
            _log_rt(f"{'✓' if fb_p else '⚠'} Freebuff CLI: {fb_p or 'not installed (needs Node 18+)'}")
            if fb_p:
                threading.Thread(target=_fb_prefetch_binary, daemon=True).start()
        except Exception as e:
            _log_rt(f"⚠ Freebuff setup note: {e}")

    # 4) Skills (dataset + 20 GitHub animation/3D/2.5D/2D repos)
    if INSTALL_DATASET_SKILLS or INSTALL_GITHUB_SKILLS:
        _log_rt("⏳ Installing skills from dataset & GitHub repos...")
        try:
            install_skills_bg()
            _log_rt(f"✓ Skills ready: {SETUP_STATUS['skills']} installed")
        except Exception as e:
            _log_rt(f"⚠ Skills install note: {e}")

    # 5) Optional toolchains (APT, Node, Python media, Playwright, Remotion, Blender 4.2.3)
    if any((INSTALL_APT_LIBS, INSTALL_NODE, INSTALL_PY_LIBS, INSTALL_PLAYWRIGHT, INSTALL_REMOTION, INSTALL_BLENDER)):
        _log_rt("⏳ Installing toolchains (APT, Python media, Playwright, Remotion, Blender)...")
        try:
            install_optional_toolchain_bg()
            _log_rt("✓ All toolchains finished")
        except Exception as e:
            _log_rt(f"⚠ Toolchain note: {e}")

    # 6) Local GPU model (Ollama)
    try:
        setup_local_gpu_model()
    except Exception as e:
        _log_rt(f"⚠ Local GPU setup note: {e}")

    SETUP_STATUS["done"] = True
    _log_rt(f"✅ All setup finished in {time.time()-t_all:.1f}s! Starting Part 2...")

_run_setup_all()

def write_opencode_kaggle_config(model_id: str, folder: str = None):
    """Write opencode.json in WORKDIR so OpenCode CLI uses Kaggle proxy or local Ollama GPU model."""
    cfg_path = os.path.join(folder or WORKDIR, "opencode.json")
    is_local = model_id.startswith("local/")
    is_kilo = model_id.startswith("kilo/")
    clean_id = model_id.replace("opencode/", "", 1).replace("local/", "", 1).replace("kilo/", "", 1)
    prov_name = "Local GPU (Ollama)" if is_local else ("Kilo Free Gateway" if is_kilo else "Kaggle Proxy")
    prov_url = OLLAMA_BASE_URL if is_local else (KILO_BASE_URL if is_kilo else PROXY_URL)
    prov_key = "ollama" if is_local else (KILO_KEY if is_kilo else PROXY_KEY)
    prov_id = "kilo-free" if is_kilo else "kaggle"
    oc_cfg = {
        "$schema": "https://opencode.ai/config.json",
        "provider": {
            prov_id: {
                "npm": "@ai-sdk/openai-compatible",
                "name": prov_name,
                "options": {
                    "baseURL": prov_url,
                    "apiKey": prov_key,
                },
                "models": {
                    clean_id: {"name": clean_id}
                },
            }
        },
        "permission": {
            "*": "allow",
            "edit": "allow",
            "bash": "allow",
            "webfetch": "allow",
            "external_directory": "allow",
            "doom_loop": "allow",
            "question": "deny",
        },
        "model": f"{prov_id}/{clean_id}",
    }
    with open(cfg_path, "w", encoding="utf-8") as f:
        json.dump(oc_cfg, f, indent=2)
    return f"{prov_id}/{clean_id}"

def scan_claude_jsonl(since_dt):
    """Read real input/output/cache tokens from ~/.claude/projects/**/*.jsonl since since_dt."""
    seen = {}
    in_t = out_t = 0
    for f in glob.glob(os.path.join(HOME, ".claude", "projects", "**", "*.jsonl"), recursive=True):
        try:
            with open(f, encoding="utf-8", errors="ignore") as _jf:
              for line in _jf:
                try:
                    d = json.loads(line)
                except Exception:
                    continue
                msg = d.get("message") or {}
                u = msg.get("usage")
                if not isinstance(u, dict) or not msg.get("model"):
                    continue
                try:
                    t = datetime.fromisoformat(d.get("timestamp", "").replace("Z", "+00:00"))
                except Exception:
                    continue
                if t < since_dt:
                    continue
                seen[(msg.get("id"), d.get("requestId"), f if not msg.get("id") else "")] = u
        except Exception:
            pass
    for u in seen.values():
        in_t += (u.get("input_tokens", 0) or 0) + (u.get("cache_creation_input_tokens", 0) or 0) + (u.get("cache_read_input_tokens", 0) or 0)
        out_t += (u.get("output_tokens", 0) or 0)
    return in_t, out_t

def snapshot_outputs(base=None):
    target = base or WORKDIR
    snap = {}
    for root, dirs, files in os.walk(target):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("node_modules", "__pycache__")]
        for fn in files:
            if fn not in SECRET_FILES:
                try:
                    snap[os.path.join(root, fn)] = os.stat(os.path.join(root, fn)).st_mtime
                except OSError:
                    pass
    return snap

_ANSI_RE = re.compile(r"(?:\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b[@-Z\\-_])")

def _strip_ansi(s: str) -> str:
    if not s:
        return ""
    s = _ANSI_RE.sub("", s)
    cleaned = []
    for ln in s.replace("\r\n", "\n").split("\n"):
        if "\r" in ln:
            ln = ln.split("\r")[-1]
        cleaned.append(ln)
    return "\n".join(cleaned)

def _fmt_tool_detail(name: str, inp):
    if not isinstance(inp, dict):
        return str(name), ""
    if name in ("Bash", "bash", "shell"):
        cmd_s = str(inp.get("command") or inp.get("cmd") or "").strip()
        return f"Bash: {cmd_s[:80]}" if cmd_s else "Bash", cmd_s
    if name in ("Write", "Edit", "MultiEdit", "Read", "write", "edit", "read"):
        fp = str(inp.get("file_path") or inp.get("path") or inp.get("filePath") or "").strip()
        return f"{name}: {os.path.basename(fp) or fp}", fp
    if name in ("Glob", "Grep", "glob", "grep"):
        pat = str(inp.get("pattern") or inp.get("query") or "").strip()
        return f"{name}: {pat[:70]}", pat
    summary = json.dumps(inp, ensure_ascii=False)[:120]
    return f"{name}", summary

def run_cli_engine(engine: str, model_id: str, prompt: str, emit, is_stopped, effort: str = "auto", chat_id="", history="", fresh=False):
    """Run OpenCode CLI (--format json) or Claude Code CLI (--output-format stream-json --verbose)
    in an isolated per-chat session directory with live streaming, auto-permissions, and watchdog kill."""
    env = dict(os.environ)
    env["PATH"] = os.environ.get("PATH", "")
    env["NO_COLOR"] = "1"
    env["FORCE_COLOR"] = "0"
    env["TERM"] = "dumb"
    env["CI"] = "1"
    env["PYTHONUNBUFFERED"] = "1"
    since_dt = datetime.now(timezone.utc)
    sess = session_dir(chat_id)
    key = (str(chat_id or "default"), engine)
    if fresh:
        CLI_SESSIONS.pop(key, None)
    sid = CLI_SESSIONS.get(key)
    if not sid and history:
        prompt = f"Earlier conversation (context only):\n{history}\n\n{prompt}"

    wrote = {"text": False, "need_sep": False}
    raw_emit = emit
    def emit(ev):
        et = ev.get("type")
        if et == "token":
            if wrote["text"] and wrote["need_sep"] and not ev.get("raw_delta"):
                ev = {**ev, "text": "\n\n" + ev["text"]}
            wrote["text"] = True
            wrote["need_sep"] = False
        elif et in ("tool", "think"):
            wrote["need_sep"] = True
        if "raw_delta" in ev:
            ev = {k: v for k, v in ev.items() if k != "raw_delta"}
        raw_emit(ev)

    if engine == "opencode":
        oc_bin = OPENCODE_BIN or ensure_opencode_cli()
        if not oc_bin:
            return None, "OpenCode CLI not available; switching to Native Agent.", (0, 0)
        oc_model = write_opencode_kaggle_config(model_id, sess) if not model_id.startswith("opencode/") else model_id
        # Safe flags supported across OpenCode CLI versions (permissions enforced via opencode.json + env)
        cmd = [oc_bin, "run", "--format", "json", "-m", oc_model]
        env["OPENCODE_PERMISSION"] = '{"*":"allow","external_directory":"allow","doom_loop":"allow","question":"deny"}'
        if sid:
            cmd += ["--session", sid]
        cmd.append(prompt)
        emit({"type": "status", "text": f"Starting OpenCode ({oc_model.split('/', 1)[-1]})..."})
        emit({"type": "tool", "label": f"opencode run -m {oc_model}", "kind": "term", "output": f"Session: {sess} · live JSON stream"})
    elif engine == "claude":
        c_bin = CLAUDE_BIN or ensure_claude_cli()
        if not c_bin:
            return None, "Claude Code CLI install failed (check Kaggle Internet ON); switching to Native Agent.", (0, 0)
        is_gw = model_id.startswith("kilo/")
        if not is_gw and not HAS_KAGGLE_PROXY:
            return None, "Claude Code CLI needs a Kaggle Anthropic proxy or a free gateway model (pick a kilo/… free model).", (0, 0)
        if not is_gw and "claude" not in model_id.lower() and "anthropic" not in model_id.lower():
            return None, "Claude Code CLI supports Claude models and Kilo free-gateway models only — switch to OpenCode CLI or pick another model.", (0, 0)
        eff = (effort or "auto").strip().lower()
        gw_settings = None
        if is_gw:
            # Claude Code talks Anthropic-format to the free Kilo gateway (no login / no key). Per-session --settings
            # overrides the global Kaggle settings.json so concurrent chats never clash.
            cc_model = model_id.split("/", 1)[1]
            gw_env = {
                "ANTHROPIC_BASE_URL": KILO_BASE_URL,
                "ANTHROPIC_AUTH_TOKEN": KILO_KEY,
                "ANTHROPIC_MODEL": cc_model,
                "ANTHROPIC_DEFAULT_OPUS_MODEL": cc_model,
                "ANTHROPIC_DEFAULT_SONNET_MODEL": cc_model,
                "ANTHROPIC_DEFAULT_HAIKU_MODEL": cc_model,
                "ANTHROPIC_SMALL_FAST_MODEL": cc_model,
                "CLAUDE_CODE_SUBAGENT_MODEL": cc_model,
                "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
                "DISABLE_AUTOUPDATER": "1",
            }
            env.update(gw_env)
            env.pop("ANTHROPIC_API_KEY", None)
            gw_settings = os.path.join(sess, ".claude_gateway_settings.json")
            with open(gw_settings, "w", encoding="utf-8") as _gf:
                json.dump({"env": gw_env}, _gf)
            try:
                write_claude_config(cc_model)  # keeps onboarding flag/skills/CLAUDE.md in place
            except Exception:
                pass
        else:
            clean_m = model_id.split("/")[-1].split("@")[0]
            cc_envs = write_claude_config(clean_m)
            env.update(cc_envs)
            env["OPENAI_BASE_URL"] = PROXY_URL.rstrip("/")
            env["OPENAI_API_KEY"] = PROXY_KEY
            cc_model = cc_envs["ANTHROPIC_MODEL"]
        cmd = [
            c_bin, "-p", prompt,
            "--model", cc_model,
            "--output-format", "stream-json",
            "--verbose",
            "--append-system-prompt",
            "Answer directly and concisely. Save deliverables to ./outputs/. Never read gemini_gui_state.json, opencode.json, or /kaggle/working/.virtual_documents unless explicitly asked.",
        ]
        if gw_settings:
            cmd += ["--settings", gw_settings]
        env["IS_SANDBOX"] = "1"
        cmd += ["--permission-mode", "bypassPermissions", "--disallowedTools", "AskUserQuestion"]
        if sid:
            cmd += ["--resume", sid]
        if eff in ("low", "medium", "high", "max"):
            env["CLAUDE_CODE_EFFORT_LEVEL"] = eff
            cmd.extend(["--effort", eff])
        eff_tag = f" · effort={eff}" if eff != "auto" else ""
        emit({"type": "status", "text": f"Starting Claude CLI ({cc_model}{eff_tag})..."})
        emit({"type": "tool", "label": f"claude -p --model {cc_model}{eff_tag}", "kind": "term", "output": f"Endpoint: {KILO_BASE_URL if is_gw else ANTHROPIC_ENDPOINT} · session={os.path.basename(sess)}"})
    else:
        return None, "", (0, 0)

    before = snapshot_outputs(sess)
    plain_lines = []
    streamed_any_text = False
    streamed_in = 0
    streamed_out = 0
    seen_tools = set()
    rc = -1

    try:
        proc = sp.Popen(
            cmd,
            cwd=sess,
            start_new_session=True,
            env=env,
            stdin=sp.DEVNULL,
            stdout=sp.PIPE,
            stderr=sp.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
        )
        last_status = ""
        def watchdog():
            end = time.time() + 3600
            while proc.poll() is None:
                if is_stopped() or time.time() > end:
                    try:
                        os.killpg(proc.pid, 9)
                    except OSError:
                        pass
                    return
                time.sleep(0.5)
        threading.Thread(target=watchdog, daemon=True).start()

        for raw_line in proc.stdout:
            line = _strip_ansi(raw_line).strip()
            if not line:
                continue

            ev = None
            if line.startswith("{"):
                try:
                    ev = json.loads(line)
                except Exception:
                    ev = None

            if isinstance(ev, dict):
                etype = str(ev.get("type") or "")
                new_sid = ev.get("session_id") or ev.get("sessionID")
                if new_sid:
                    CLI_SESSIONS[key] = new_sid

                if engine == "claude":
                    if etype == "system":
                        if ev.get("subtype") == "init":
                            emit({"type": "status", "text": f"Connected · {ev.get('model', cc_model)}"})
                        continue
                    if etype == "assistant":
                        msg = ev.get("message") or {}
                        for blk in (msg.get("content") or []):
                            if not isinstance(blk, dict):
                                continue
                            btype = blk.get("type")
                            if btype == "thinking":
                                th = blk.get("thinking") or ""
                                if th:
                                    emit({"type": "status", "text": "Thinking..."})
                                    emit({"type": "think", "text": th + "\n"})
                            elif btype == "text":
                                tx = blk.get("text") or ""
                                if tx:
                                    streamed_any_text = True
                                    emit({"type": "status", "text": "Writing response..."})
                                    emit({"type": "token", "text": tx})
                            elif btype == "tool_use":
                                tid = blk.get("id") or f"{blk.get('name')}-{len(seen_tools)}"
                                if tid not in seen_tools:
                                    seen_tools.add(tid)
                                    tname = blk.get("name") or "tool"
                                    lbl, out_s = _fmt_tool_detail(tname, blk.get("input"))
                                    emit({"type": "status", "text": lbl[:80]})
                                    emit({"type": "tool", "label": lbl[:95], "kind": "term" if tname.lower() in ("bash", "shell") else "step", "output": out_s[:600]})
                        continue
                    if etype == "user":
                        msg = ev.get("message") or {}
                        for blk in (msg.get("content") or []):
                            if isinstance(blk, dict) and blk.get("type") == "tool_result":
                                content = blk.get("content")
                                if isinstance(content, list):
                                    res_txt = " ".join(str(x.get("text", "")) for x in content if isinstance(x, dict))
                                else:
                                    res_txt = str(content or "")
                                res_txt = _strip_ansi(res_txt).strip()
                                if blk.get("is_error"):
                                    emit({"type": "tool", "label": "⚠ Tool error", "kind": "term", "output": res_txt[:500]})
                                elif res_txt:
                                    emit({"type": "status", "text": res_txt.splitlines()[0][:75]})
                        continue
                    if etype == "result":
                        u = ev.get("usage") or {}
                        streamed_in = (u.get("input_tokens", 0) or 0) + (u.get("cache_creation_input_tokens", 0) or 0) + (u.get("cache_read_input_tokens", 0) or 0)
                        streamed_out = (u.get("output_tokens", 0) or 0)
                        final_res = ev.get("result")
                        if not streamed_any_text and isinstance(final_res, str) and final_res.strip():
                            streamed_any_text = True
                            emit({"type": "token", "text": final_res})
                        continue
                    if etype == "stream_event":
                        sev = ev.get("event") or {}
                        if sev.get("type") == "content_block_delta":
                            d = sev.get("delta") or {}
                            if d.get("type") == "text_delta" and d.get("text"):
                                streamed_any_text = True
                                emit({"type": "token", "text": d["text"], "raw_delta": True})
                            elif d.get("type") == "thinking_delta" and d.get("thinking"):
                                emit({"type": "think", "text": d["thinking"]})
                        continue

                elif engine == "opencode":
                    part = ev.get("part") if isinstance(ev.get("part"), dict) else {}
                    ptype = str(part.get("type") or etype)
                    if etype in ("step_start", "step-start"):
                        emit({"type": "status", "text": "OpenCode step started..."})
                        continue
                    if etype in ("step_finish", "step-finish"):
                        toks = part.get("tokens") or ev.get("tokens") or {}
                        if isinstance(toks, dict):
                            streamed_in += int(toks.get("input", 0) or 0)
                            streamed_out += int(toks.get("output", 0) or 0)
                        continue
                    if ptype == "reasoning" or etype == "reasoning":
                        tx = part.get("text") or ev.get("text") or ""
                        if tx:
                            emit({"type": "status", "text": "Thinking..."})
                            emit({"type": "think", "text": tx})
                        continue
                    if ptype == "text" or etype == "text":
                        tx = part.get("text") or ev.get("text") or ""
                        if tx:
                            streamed_any_text = True
                            emit({"type": "status", "text": "Writing response..."})
                            emit({"type": "token", "text": tx})
                        continue
                    if ptype in ("tool", "tool_use") or etype in ("tool", "tool_use"):
                        tid = part.get("callID") or part.get("id") or ev.get("id") or f"oc-{len(seen_tools)}"
                        tname = part.get("tool") or ev.get("tool") or ev.get("name") or "tool"
                        state = part.get("state") if isinstance(part.get("state"), dict) else {}
                        tinp = state.get("input") or part.get("input") or ev.get("input")
                        tout = state.get("output") or state.get("error") or ""
                        tstatus = state.get("status") or ""
                        lbl, det = _fmt_tool_detail(str(tname), tinp)
                        if tid not in seen_tools:
                            seen_tools.add(tid)
                            emit({"type": "status", "text": lbl[:80]})
                            emit({"type": "tool", "label": lbl[:95], "kind": "term" if str(tname).lower() in ("bash", "shell") else "step", "output": (str(tout)[:500] if tout else det[:400])})
                        elif tstatus in ("completed", "error") and tout:
                            emit({"type": "status", "text": f"{'✗' if tstatus == 'error' else '✓'} {lbl[:70]}"})
                        continue
                    if etype == "retry":
                        r_err = ev.get("error") if isinstance(ev.get("error"), dict) else {}
                        emit({"type": "status", "text": f"Rate-limited ({r_err.get('status', '?')}) · retry #{ev.get('attempt', '?')} — free tier is busy, waiting..."})
                        continue
                    if etype == "error":
                        err_obj = ev.get("error")
                        if isinstance(err_obj, dict):
                            err_txt = (err_obj.get("data") or {}).get("message") if isinstance(err_obj.get("data"), dict) else None
                            err_txt = err_txt or err_obj.get("message") or err_obj.get("name") or str(err_obj)
                        else:
                            err_txt = str(err_obj or ev.get("message") or line)
                        plain_lines.append(f"Error: {err_txt}")
                        emit({"type": "status", "text": f"Error: {str(err_txt)[:70]}"})
                        continue

            if isinstance(ev, dict):
                continue  # unknown structured CLI event: never leak raw JSON into the chat
            plain_lines.append(line)
            if len(line) < 110 and line != last_status:
                last_status = line
                emit({"type": "status", "text": line[:80]})
                low_s = line.lower()
                if any(k in low_s for k in ("writing", "created", "running", "bash", "edit", "error", "passed", "failed", "saved", "outputs/", "✓", "✗")):
                    emit({"type": "tool", "label": line[:90], "kind": "term", "output": ""})

        try:
            if proc.stdout:
                proc.stdout.close()
        except Exception:
            pass
        try:
            rc = proc.wait(timeout=10)
        except Exception:
            proc.kill()
            rc = -1
    except Exception as e:
        return None, f"{engine} CLI error: {e}", (0, 0)

    after = snapshot_outputs(sess)
    for fp, mtime in after.items():
        if fp not in before or mtime > before[fp]:
            emit({"type": "file", "path": os.path.relpath(fp, WORKDIR), "name": os.path.basename(fp)})

    plain_text = _strip_ansi("\n".join(plain_lines)).strip()
    if streamed_in or streamed_out:
        tok_pair = (streamed_in, streamed_out)
    else:
        tok_pair = scan_claude_jsonl(since_dt) if engine == "claude" else (0, 0)

    if rc != 0 and not streamed_any_text and not plain_text:
        return None, f"{engine} CLI exited with code {rc}; switching to Native Agent.", tok_pair
    if not streamed_any_text and any(k in plain_text.lower() for k in ("freeusagelimit", "rate limit", "rate-limited", "429")):
        return None, f"{engine} CLI: free tier rate-limited ({plain_text[:90]}); switching model.", tok_pair
    if rc != 0 and not streamed_any_text and any(k in plain_text.lower() for k in ("unknown option", "cannot be used with root", "not authenticated", "invalid api key")):
        return None, f"{engine} CLI failed ({plain_text[:120]}); switching to Native Agent.", tok_pair

    if streamed_any_text:
        return "", "", tok_pair
    return plain_text or "Completed via CLI.", "", tok_pair

def _parse_skill_frontmatter(md_text: str, fallback_name: str):
    name = fallback_name
    desc = ""
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", md_text, re.S)
    if m:
        fm = m.group(1)
        mn = re.search(r"^name:\s*['\"]?([^'\"\n]+)['\"]?", fm, re.M)
        md = re.search(r"^description:\s*['\"]?(.*?)['\"]?\s*$", fm, re.M)
        if mn:
            name = mn.group(1).strip()
        if md:
            desc = md.group(1).strip()
    if not desc:
        body = re.sub(r"^---\s*\n.*?\n---\s*\n", "", md_text, flags=re.S).strip()
        for ln in body.splitlines():
            ln = ln.strip().lstrip("#").strip()
            if ln:
                desc = ln[:140]
                break
    return name, desc

def list_installed_skills():
    sk_root = os.path.join(HOME, ".claude", "skills")
    if not os.path.isdir(sk_root):
        return []
    out = []
    for entry in sorted(os.listdir(sk_root)):
        sd = os.path.join(sk_root, entry)
        md = os.path.join(sd, "SKILL.md")
        if os.path.isdir(sd) and os.path.isfile(md):
            try:
                with open(md, encoding="utf-8", errors="ignore") as _f:
                    raw = _f.read(4096)
                name, desc = _parse_skill_frontmatter(raw, entry)
                out.append({"id": entry, "name": name, "description": desc[:180]})
            except Exception:
                continue
    out.sort(key=lambda x: x["name"].lower())
    return out

def read_skill_body(skill_id: str, max_chars: int = 5000):
    sid = os.path.basename((skill_id or "").strip())
    if not sid:
        return "", ""
    sk_root = os.path.join(HOME, ".claude", "skills")
    md = os.path.join(sk_root, sid, "SKILL.md")
    if not os.path.isfile(md):
        # fallback match by frontmatter name
        for item in list_installed_skills():
            if item["name"].lower() == sid.lower():
                md = os.path.join(sk_root, item["id"], "SKILL.md")
                sid = item["id"]
                break
    if not os.path.isfile(md):
        return "", ""
    try:
        with open(md, encoding="utf-8", errors="ignore") as _f:
            raw = _f.read(max_chars + 1000)
        name, _ = _parse_skill_frontmatter(raw, sid)
        body = re.sub(r"^---\s*\n.*?\n---\s*\n", "", raw, flags=re.S).strip()
        return name, body[:max_chars]
    except Exception:
        return "", ""

_PW_CACHE = {"t": 0.0, "v": False}
def _cached_playwright_ok():
    if time.time() - _PW_CACHE["t"] > 120:
        _PW_CACHE["v"] = _sh(f"{sys.executable} -c 'import playwright'", 8).returncode == 0
        _PW_CACHE["t"] = time.time()
    return _PW_CACHE["v"]

def get_tools_status():
    return {
        "claude_cli": bool(CLAUDE_BIN or shutil.which("claude")),
        "opencode_cli": bool(OPENCODE_BIN or shutil.which("opencode")),
        "node": bool(shutil.which("node")),
        "npm": bool(shutil.which("npm")),
        "ffmpeg": bool(shutil.which("ffmpeg")),
        "blender": bool(shutil.which("blender")),
        "remotion": os.path.isdir(os.path.join(WORKDIR, "remotion-starter", "node_modules")),
        "playwright": _cached_playwright_ok(),
        "skills_count": len(list_installed_skills()),
        "gpu": GPU_INFO,
        "local_models": list(LOCAL_MODELS),
        "env": ENV_NAME,
        "freebuff": get_freebuff_status(),
        "free_gateways": {
            "opencode_zen": len(OPENCODE_MODELS),
            "kilo": len(KILO_MODELS),
        },
    }

def format_memory_block(mem_list, max_chars: int = 900):
    if not isinstance(mem_list, list):
        return ""
    lines = []
    used = 0
    for item in mem_list:
        if not isinstance(item, dict) or not item.get("enabled", True):
            continue
        txt = str(item.get("text") or "").strip()
        if not txt:
            continue
        txt = re.sub(r"\s+", " ", txt)[:220]
        row = f"- {txt}"
        if used + len(row) + 1 > max_chars:
            break
        lines.append(row)
        used += len(row) + 1
    if not lines:
        return ""
    return "USER MEMORY (compact, follow silently):\n" + "\n".join(lines)

def trim_messages_for_budget(messages: list, max_hist_chars: int = 24000):
    """Keep system + recent turns verbatim; trim bulky older messages to save tokens."""
    if not messages:
        return []
    sys_msgs = [m for m in messages if m.get("role") == "system"]
    rest = [m for m in messages if m.get("role") != "system"]
    if len(rest) <= 4:
        return sys_msgs + rest
    tail = rest[-4:]
    head = rest[:-4]
    total = sum(len(str(m.get("content", ""))) for m in tail)
    kept_head = []
    for m in reversed(head):
        c = m.get("content", "")
        if isinstance(c, list):
            sz = sum(len(str(x.get("text", ""))) for x in c if isinstance(x, dict))
            if total + sz > max_hist_chars:
                continue
            kept_head.append(m)
            total += sz
        else:
            cs = str(c)
            if total + len(cs) > max_hist_chars:
                if len(cs) > 420:
                    shortened = cs[:220] + "\n...[trimmed to save tokens]...\n" + cs[-160:]
                    if total + len(shortened) <= max_hist_chars + 600:
                        kept_head.append({"role": m.get("role", "user"), "content": shortened})
                        total += len(shortened)
                break
            kept_head.append(m)
            total += len(cs)
    kept_head.reverse()
    return sys_msgs + kept_head + tail

def get_or_create_token():
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, encoding="utf-8") as _sf:
                d = json.load(_sf)
            if d.get("accessToken"):
                return d["accessToken"]
        except Exception:
            pass
    return secrets.token_urlsafe(12)

def get_or_create_user_id():
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, encoding="utf-8") as _sf:
                d = json.load(_sf)
            if d.get("userId"):
                return str(d["userId"])
        except Exception:
            pass
    return "u_" + secrets.token_hex(5)

ACCESS_TOKEN = get_or_create_token()
USER_ID = get_or_create_user_id()
STATE_REV = {"v": 1}

# --- Actual Official API Pricing ($ per 1M tokens: input, output, Dec 2026) ---
PRICE_TABLE = [
    ("local/", (0.0, 0.0)),
    ("opencode/", (0.0, 0.0)),
    ("kilo/", (0.0, 0.0)),
    # Anthropic Claude (platform.claude.com/docs/en/about-claude/pricing)
    ("fable-5-2", (8.0, 40.0)),
    ("mythos-5-2", (8.0, 40.0)),
    ("fable-5-1", (10.0, 50.0)),
    ("mythos-5-1", (10.0, 50.0)),
    ("fable-5", (10.0, 50.0)),
    ("mythos-5", (10.0, 50.0)),
    ("opus-5-5", (4.0, 20.0)),
    ("opus-5", (5.0, 25.0)),
    ("opus-4-8", (5.0, 25.0)),
    ("opus-4-7", (5.0, 25.0)),
    ("opus-4-6", (5.0, 25.0)),
    ("opus-4-5", (5.0, 25.0)),
    ("opus-4-1", (15.0, 75.0)),
    ("opus-4", (15.0, 75.0)),
    ("3-opus", (15.0, 75.0)),
    ("sonnet-5-5", (2.0, 10.0)),
    ("sonnet-5", (2.0, 10.0)),
    ("sonnet-4-6", (3.0, 15.0)),
    ("sonnet-4-5", (3.0, 15.0)),
    ("sonnet-4", (3.0, 15.0)),
    ("3-5-sonnet", (3.0, 15.0)),
    ("haiku-5-5", (0.10, 0.50)),
    ("haiku-4-5", (1.00, 5.00)),
    ("3-haiku", (0.25, 1.25)),
    ("opus", (5.0, 25.0)),
    ("sonnet", (3.0, 15.0)),
    ("haiku", (1.00, 5.00)),
    ("fable", (8.0, 40.0)),
    # Google Gemini (aistudio.google.com/docs/pricing)
    ("gemini-4-carbon", (4.0, 20.0)),
    ("gemini-4-argon", (4.0, 20.0)),
    ("gemini-4-neon", (3.0, 15.0)),
    ("gemini-4-hydrogen", (1.50, 7.50)),
    ("gemini-4-live", (0.75, 4.50)),
    ("gemini-3-8-live", (0.75, 4.50)),
    ("gemini-3-8-flash", (0.75, 3.75)),
    ("gemini-3-7-flash", (0.75, 3.75)),
    ("gemini-3-6-flash", (0.75, 3.75)),
    ("gemini-3-5-flash-lite", (0.30, 2.50)),
    ("gemini-3-5-flash", (1.50, 9.00)),
    ("gemini-3-1-pro", (2.00, 12.00)),
    ("gemini-3-1-flash-lite", (0.25, 1.50)),
    ("gemini-3-pro", (2.00, 12.00)),
    ("gemini-3-flash", (0.50, 3.00)),
    ("gemini-2-5-pro", (1.25, 10.00)),
    ("gemini-2-5-flash-lite", (0.10, 0.40)),
    ("gemini-2-5-flash", (0.30, 2.50)),
    ("gemini", (1.25, 10.00)),
    # OpenAI (developers.openai.com/api/docs/pricing)
    ("gpt-6-3-astra", (8.0, 40.0)),
    ("gpt-6-2-astra", (8.0, 40.0)),
    ("gpt-6-astra", (10.0, 50.0)),
    ("gpt-6-2-sol", (2.0, 10.0)),
    ("gpt-6-1-sol", (2.0, 10.0)),
    ("gpt-6-sol", (2.0, 10.0)),
    ("gpt-6-1-terra", (1.0, 5.0)),
    ("gpt-6-luna", (0.10, 0.50)),
    ("gpt-5-6-sol", (5.0, 30.0)),
    ("gpt-5-6-terra", (2.0, 12.0)),
    ("gpt-5-6-luna", (0.20, 1.20)),
    ("gpt-5-5-pro", (30.0, 180.0)),
    ("gpt-5-4-pro", (30.0, 180.0)),
    ("gpt-5-5", (5.0, 30.0)),
    ("gpt-5-4-mini", (0.75, 4.50)),
    ("gpt-5-4-nano", (0.20, 1.25)),
    ("gpt-5-4", (2.50, 15.0)),
    ("gpt-5-3", (1.75, 14.0)),
    ("gpt-5-2-pro", (21.0, 168.0)),
    ("gpt-5-2", (1.75, 14.0)),
    ("gpt-5-1", (1.25, 10.0)),
    ("gpt-5-pro", (15.0, 120.0)),
    ("gpt-5-mini", (0.25, 2.00)),
    ("gpt-5-nano", (0.05, 0.40)),
    ("gpt-5", (1.25, 10.0)),
    ("gpt-4-1-mini", (0.40, 1.60)),
    ("gpt-4-1-nano", (0.10, 0.40)),
    ("gpt-4-1", (2.00, 8.00)),
    ("gpt-4o-mini", (0.15, 0.60)),
    ("gpt-4o", (2.50, 10.00)),
    ("o3-pro", (20.0, 80.0)),
    ("o3-mini", (1.10, 4.40)),
    ("o3", (2.00, 8.00)),
    ("o4-mini", (1.10, 4.40)),
    ("o1-pro", (150.0, 600.0)),
    ("o1", (15.0, 60.0)),
    # DeepSeek (api-docs.deepseek.com/quick_start/pricing/)
    ("deepseek-v4-1-flash", (0.30, 1.20)),
    ("deepseek-flash", (0.30, 1.20)),
    ("deepseek-v4-pro", (1.32, 3.96)),
    ("deepseek", (0.55, 2.19)),
    # Qwen (Alibaba Cloud Model Studio)
    ("qwen4-max", (1.50, 4.50)),
    ("qwen3-5-397b", (0.60, 3.60)),
    ("qwen3-5-plus", (0.40, 2.40)),
    ("qwen3-5-flash", (0.10, 0.40)),
    ("qwen3-7-flash", (0.03, 0.13)),
    ("qwen", (0.40, 2.40)),
    # xAI Grok, Mistral, Kimi
    ("grok-4-1-fast", (0.20, 0.50)),
    ("grok-4-1", (3.00, 15.00)),
    ("grok-4-3", (1.25, 2.50)),
    ("grok-4-5", (2.00, 6.00)),
    ("grok-4-6", (2.00, 6.00)),
    ("grok-4-7", (2.00, 6.00)),
    ("mistral-large-4", (0.70, 2.10)),
    ("mistral-large-3", (0.50, 1.50)),
    ("mistral-medium-3-5", (1.50, 7.50)),
    ("mistral-medium-3", (0.40, 2.00)),
    ("kimi-k3-1-pro", (2.00, 10.00)),
    ("kimi-k3", (3.00, 15.00)),
    ("kimi-2-6", (0.95, 4.00)),
    ("kimi-k2-6", (0.95, 4.00)),
]

def get_price(model_id: str):
    low = model_id.lower()
    if low.startswith(("freebuff/", "kilo/")):
        return (0.0, 0.0)
    if low.startswith("opencode/") and ("free" in low or "big-pickle" in low or "x-preview" in low):
        return (0.0, 0.0)
    norm = low.replace(".", "-").replace("_", "-")
    for key, pr in PRICE_TABLE:
        if key in norm or key in low:
            return pr
    return (1.0, 4.0)

def get_provider(model_id: str) -> str:
    if model_id.startswith("freebuff/"):
        return "freebuff-free"
    if model_id.startswith("local/"):
        return "local-gpu"
    if model_id.startswith("opencode/"):
        return "opencode-free"
    if model_id.startswith("kilo/"):
        return "kilo-free"
    if "/" in model_id:
        return model_id.split("/")[0].lower()
    low = model_id.lower()
    if "claude" in low:
        return "anthropic"
    if "gemini" in low:
        return "google"
    if any(k in low for k in ("gpt", "o1", "o3", "o4")):
        return "openai"
    if "deepseek" in low:
        return "deepseek"
    return "other"

def get_brand_name(model_id: str) -> str:
    low = (model_id or "").lower()
    if low.startswith("freebuff/"):
        return "Freebuff"
    if low.startswith("local/"):
        return "Local GPU"
    if low.startswith("opencode/"):
        return "OpenCode"
    if low.startswith("kilo/"):
        return "Kilo"
    if "gemini" in low:
        return "Gemini"
    if "claude" in low:
        return "Claude"
    if any(k in low for k in ("gpt", "o1", "o3", "o4")):
        return "OpenAI"
    if "deepseek" in low:
        return "DeepSeek"
    if "qwen" in low:
        return "Qwen"
    return "Adda"

_O_SERIES_RE = re.compile(r"(?<![a-z0-9])o[134](?![a-z0-9])")

def get_model_profile(model_id: str) -> dict:
    m = model_id.lower()
    norm = m.replace(".", "-").replace("_", "-")
    is_o_series = bool(_O_SERIES_RE.search(norm))
    # Max output tokens per single API call (1M/1.1M is context window; auto-continue handles even longer outputs)
    if any(k in norm for k in ("gpt-6", "gpt-5")):
        max_out = 128000
    elif is_o_series or "x-preview" in norm:
        max_out = 100000
    elif any(k in norm for k in ("fable", "mythos", "opus-5-5", "sonnet-5-5", "haiku-5-5")):
        max_out = 128000
    elif "claude" in norm and any(k in norm for k in ("4-5", "4-6", "4-7", "4-8", "5", "opus-4", "sonnet-4", "haiku-4")):
        max_out = 64000
    elif any(k in norm for k in ("gemini-4", "gemini-3", "gemini-2-5", "gemini-2-0-pro")):
        max_out = 65536
    elif "deepseek" in norm:
        max_out = 65536
    elif norm.startswith("local/"):
        max_out = 16384
    elif norm.startswith(("opencode/", "kilo/")):
        max_out = 32768
    elif any(k in norm for k in ("qwen", "grok", "mistral", "kimi")):
        max_out = 32768
    else:
        max_out = 32768

    # Temperature rules per model family
    if is_o_series or any(k in norm for k in ("gpt-5-codex", "gpt-6")):
        temp_min, temp_max, temp_def, supports_temp = 1.0, 1.0, None, False
    elif "claude" in norm and any(k in norm for k in ("4-5", "4-6", "4-7", "4-8", "5", "fable", "mythos", "opus-4", "sonnet-4", "haiku-4")):
        temp_min, temp_max, temp_def, supports_temp = 0.0, 1.0, None, False
    elif "claude" in norm:
        temp_min, temp_max, temp_def, supports_temp = 0.0, 1.0, 0.7, True
    elif "deepseek" in norm and "r1" in norm:
        temp_min, temp_max, temp_def, supports_temp = 0.0, 1.5, 0.6, True
    else:
        temp_min, temp_max, temp_def, supports_temp = 0.0, 2.0, 0.7, True

    use_completion_tokens = is_o_series or any(k in norm for k in ("gpt-5", "gpt-6"))
    return {
        "max_output": max_out,
        "supports_temp": supports_temp,
        "temp_min": temp_min,
        "temp_max": temp_max,
        "temp_default": temp_def,
        "token_param": "max_completion_tokens" if use_completion_tokens else "max_tokens",
    }

KILO_BASE_URL = "https://api.kilo.ai/api/gateway"
KILO_KEY = "anonymous"          # the Kilo gateway serves its free models without any account
FREE_MODEL_META = {}            # full id -> {"name","ctx","tools","reasoning","rank"}

# Ordered "how frontier is it" hints (substring of the lower-cased model id -> score). Higher = better.
_FRONTIER_HINTS = [
    ("nemotron-3-ultra", 100), ("kimi-k3", 99), ("glm-5.3", 98), ("qwen4-max", 97), ("glm-5", 96), ("kimi-k2.5", 95),
    ("deepseek-v4.1", 95), ("deepseek-v4", 94), ("minimax-m3", 93), ("ring-2.6-1t", 92), ("qwen3.6-plus", 91),
    ("mimo-v2.6", 90), ("mimo-v2-pro", 90), ("minimax-m2.5", 89), ("mimo-v2.5", 88), ("grok-code", 87), ("step-5", 86),
    ("big-pickle", 86), ("longcat-2.5", 85), ("nemotron-3.5-super", 85), ("nemotron-3-super", 84), ("flint", 83),
    ("hy4", 82), ("hy3", 80), ("glm-4.7", 80), ("minimax-m2.1", 79), ("muse-spark", 78), ("laguna", 77),
    ("trinity-large", 76), ("subq-savant", 75), ("kilo-auto/free", 74), ("openrouter/free", 70), ("longcat", 70),
    ("nemotron-3.5", 68), ("nemotron", 65), ("mimo", 64), ("ling-3", 60),
]

def free_model_rank(model_id: str) -> int:
    low = (model_id or "").lower()
    for key, sc in _FRONTIER_HINTS:
        if key in low:
            return sc
    return 40

def _http_json(url, headers=None, timeout=8):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))

def fetch_opencode_free_models():
    fallback = [
        "opencode/deepseek-v4-flash-free",
        "opencode/big-pickle",
        "opencode/mimo-v2.5-free",
        "opencode/nemotron-3-ultra-free",
        "opencode/x-preview-f-free",
    ]
    try:
        data = _http_json(OPENCODE_BASE_URL + "/models", {"Authorization": "Bearer public"})
        found = []
        for it in data.get("data") or []:
            mid = it.get("id", "")
            low = mid.lower()
            if not mid:
                continue
            outm = (it.get("modalities") or {}).get("output") or ["text"]
            if "text" not in outm or any(x not in ("text",) for x in outm):
                continue   # skip decision/image/audio-only entries
            price = (((it.get("cost") or {}).get("text") or {}).get("input") or {}).get("price")
            if "free" in low or mid in ("big-pickle", "grok-code") or price == 0:
                tools_ok = ((it.get("capabilities") or {}).get("tools") or {}).get("supported", True)
                if not tools_ok:
                    continue
                full = "opencode/" + mid
                FREE_MODEL_META[full] = {
                    "name": it.get("name") or mid,
                    "ctx": int((it.get("limit") or {}).get("context") or 0),
                    "tools": bool(tools_ok),
                    "reasoning": bool(((it.get("capabilities") or {}).get("reasoning") or {}).get("supported")),
                    "rank": free_model_rank(mid),
                }
                found.append(full)
        found = sorted(set(found), key=lambda m: (-free_model_rank(m), m))[:45]
        return found if found else fallback
    except Exception:
        return fallback

def fetch_kilo_free_models():
    """Kilo Code gateway: free frontier models (Nemotron Ultra, GLM, Flint, …) with NO login, NO API key."""
    fallback = ["kilo/kilo-auto/free", "kilo/nvidia/nemotron-3-ultra-550b-a55b:free", "kilo/z-ai/glm-5.3:free"]
    try:
        data = _http_json(KILO_BASE_URL + "/models", timeout=10)
        found = []
        for it in data.get("data") or []:
            mid = it.get("id", "")
            if not mid or mid.startswith("~"):
                continue
            arch = it.get("architecture") or {}
            if (arch.get("output_modalities") or ["text"]) != ["text"]:
                continue
            pr = it.get("pricing") or {}
            zero = str(pr.get("prompt", "1")) in ("0", "0.0") and str(pr.get("completion", "1")) in ("0", "0.0")
            if not (zero and (mid.endswith(":free") or mid.endswith("-free") or mid == "kilo-auto/free")):
                continue
            if "tools" not in (it.get("supported_parameters") or []):
                continue
            full = "kilo/" + mid
            FREE_MODEL_META[full] = {
                "name": it.get("name") or mid,
                "ctx": int(it.get("context_length") or 0),
                "tools": True,
                "reasoning": "reasoning" in (it.get("supported_parameters") or []),
                "rank": free_model_rank(mid),
            }
            found.append(full)
        found = sorted(set(found), key=lambda m: (-free_model_rank(m), m))[:30]
        return found if found else fallback
    except Exception:
        return fallback

FREEBUFF_MODELS = [
    "freebuff/auto-free",
    "freebuff/buffy-coder-free",
]
OPENCODE_MODELS = fetch_opencode_free_models()
KILO_MODELS = fetch_kilo_free_models()
FREE_GATEWAY_MODELS = sorted(set(OPENCODE_MODELS + KILO_MODELS), key=lambda m: (-free_model_rank(m), m))
_seen_models = set()
ALL_MODELS = []
for _m in list(MODELS) + FREEBUFF_MODELS + list(LOCAL_MODELS) + KILO_MODELS + OPENCODE_MODELS:
    if _m not in _seen_models:
        _seen_models.add(_m)
        ALL_MODELS.append(_m)

# --- Persistent State ---
def default_state():
    return {
        "chats": [],
        "memory": [],
        "accessToken": ACCESS_TOKEN,
        "userId": USER_ID,
        "rev": STATE_REV["v"],
        "selectedModel": "auto",
        "cfg": {
            "temp": "auto",
            "effort": "auto",
            "theme": "oled",
            "system": "",
            "dailyQuota": 10.0,
            "monthlyQuota": 100.0,
            "dailyOffset": 0.0,
            "monthlyOffset": 0.0,
            "opencodeKey": "public",
            "resetUtcHour": 0,
        },
        "usage": {
            "dailyDate": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "monthlyKey": datetime.now(timezone.utc).strftime("%Y-%m"),
            "dailySpent": 0.0,
            "monthlySpent": 0.0,
            "byModel": {},
        },
    }

def rollover_usage(st):
    try:
        reset_h = int((st.get("cfg") or {}).get("resetUtcHour", 0) or 0)
    except Exception:
        reset_h = 0
    reset_h = max(0, min(23, reset_h))
    now = datetime.now(timezone.utc) - timedelta(hours=reset_h)
    today = now.strftime("%Y-%m-%d")
    month = now.strftime("%Y-%m")
    u = st["usage"]
    if u.get("dailyDate") != today:
        u["dailyDate"] = today
        u["dailySpent"] = 0.0
        st["cfg"]["dailyOffset"] = 0.0
    if u.get("monthlyKey") != month:
        u["monthlyKey"] = month
        u["monthlySpent"] = 0.0
        st["cfg"]["monthlyOffset"] = 0.0

def load_state():
    with STATE_LOCK:
        st = default_state()
        if os.path.exists(STATE_FILE):
            try:
                with open(STATE_FILE, encoding="utf-8") as _sf:
                    disk = json.load(_sf)
                st["chats"] = disk.get("chats", [])
                st["memory"] = disk.get("memory", []) if isinstance(disk.get("memory"), list) else []
                st["userId"] = disk.get("userId", USER_ID)
                disk_rev = int(disk.get("rev", STATE_REV["v"]) or 1)
                if disk_rev > STATE_REV["v"]:
                    STATE_REV["v"] = disk_rev
                st["rev"] = STATE_REV["v"]
                st["selectedModel"] = disk.get("selectedModel", "auto")
                st["cfg"].update(disk.get("cfg", {}))
                st["usage"].update(disk.get("usage", {}))
            except Exception:
                pass
        rollover_usage(st)
        return st

def save_state(st):
    with STATE_LOCK:
        rollover_usage(st)
        STATE_REV["v"] += 1
        st["rev"] = STATE_REV["v"]
        st["userId"] = USER_ID
        tmp = STATE_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(st, f, ensure_ascii=False, indent=2)
        os.replace(tmp, STATE_FILE)

def record_usage(model_id: str, in_tok: int, out_tok: int):
    pin, pout = get_price(model_id)
    cost = (in_tok * pin + out_tok * pout) / 1_000_000.0
    st = load_state()
    u = st["usage"]
    u["dailySpent"] = round(u.get("dailySpent", 0.0) + cost, 6)
    u["monthlySpent"] = round(u.get("monthlySpent", 0.0) + cost, 6)
    bm = u.setdefault("byModel", {}).setdefault(model_id, {"in": 0, "out": 0, "cost": 0.0})
    bm["in"] += in_tok
    bm["out"] += out_tok
    bm["cost"] = round(bm["cost"] + cost, 6)
    save_state(st)
    return cost, st["usage"], st["cfg"]

def get_client_for_model(model_id: str, cfg: dict):
    if model_id.startswith("local/"):
        return OpenAI(base_url=OLLAMA_BASE_URL, api_key="ollama", timeout=300.0), model_id.split("/", 1)[1]
    if model_id.startswith("opencode/"):
        key = (cfg.get("opencodeKey") or "public").strip() or "public"
        return OpenAI(base_url=OPENCODE_BASE_URL, api_key=key, timeout=60.0, max_retries=1), model_id.split("/", 1)[1]
    if model_id.startswith("kilo/"):
        return OpenAI(base_url=KILO_BASE_URL, api_key=KILO_KEY, timeout=90.0, max_retries=1), model_id.split("/", 1)[1]
    if client is None:
        key = (cfg.get("opencodeKey") or "public").strip() or "public"
        return OpenAI(base_url=OPENCODE_BASE_URL, api_key=key, timeout=30.0), (model_id.split("/", 1)[1] if "/" in model_id else model_id)
    return client, model_id

def parse_limit_from_error(err_msg: str):
    patterns = [
        r"(?:<=|at most|maximum(?: is|:)?|max(?:imum)?(?: output)? tokens(?: is|:)?|limit(?: of| is)?)\s*(\d{3,6})",
        r"(\d{3,6})\s*tokens?\s*(?:max|limit|allowed)",
    ]
    for pat in patterns:
        m = re.search(pat, err_msg, re.IGNORECASE)
        if m:
            val = int(m.group(1))
            if 512 <= val <= 200000:
                return val
    return None

MODEL_UNSUPPORTED_PARAMS = {}
JOBS = {}
JOBS_LOCK = threading.Lock()

def sanitize_temp(full_model_id: str, raw_temp, mode: str):
    prof = get_model_profile(full_model_id)
    if not prof["supports_temp"]:
        return None
    if raw_temp in (None, "", "auto"):
        return 0.2 if mode == "work" else prof["temp_default"]
    try:
        t = float(raw_temp)
    except Exception:
        return prof["temp_default"]
    return max(prof["temp_min"], min(prof["temp_max"], t))

def call_llm(api_client, real_model: str, full_model_id: str, messages: list, raw_temp, mode: str, stream: bool = True, tools: list = None, effort: str = "auto"):
    prof = get_model_profile(full_model_id)
    top = prof["max_output"]
    candidates = sorted({c for c in [top, 128000, 65536, 32768, 16384, 8192] if c <= top}, reverse=True) or [16384, 8192]
    bad = MODEL_UNSUPPORTED_PARAMS.setdefault(full_model_id, set())
    use_completion_tokens = ("max_completion_tokens" in bad and "max_tokens" not in bad) or (
        prof["token_param"] == "max_completion_tokens" and "max_completion_tokens" not in bad
    )

    base_args = {"model": real_model, "messages": messages, "stream": stream}
    if stream and "stream_options" not in bad:
        base_args["stream_options"] = {"include_usage": True}
    t_val = sanitize_temp(full_model_id, raw_temp, mode)
    if t_val is not None and "temperature" not in bad:
        base_args["temperature"] = t_val
    if tools:
        base_args["tools"] = tools
    eff = (effort or "auto").strip().lower()
    if eff in ("low", "medium", "high", "max") and "reasoning_effort" not in bad:
        # Map "max" to "high" for OpenAI-compatible reasoning_effort endpoints
        base_args["reasoning_effort"] = "high" if eff == "max" else eff

    idx = 0
    retries = 0
    last_err = None
    while idx < len(candidates) and retries < 8:
        retries += 1
        cap = candidates[idx]
        kwargs = dict(base_args)
        key = "max_completion_tokens" if use_completion_tokens else "max_tokens"
        if key not in bad:
            kwargs[key] = cap
        try:
            return api_client.chat.completions.create(**kwargs), cap
        except Exception as e:
            last_err = e
            msg = str(e)
            low = msg.lower()
            if ("reasoning_effort" in low or "reasoning" in low or "effort" in low) and "reasoning_effort" in base_args:
                bad.add("reasoning_effort")
                del base_args["reasoning_effort"]
                continue
            if "temperature" in low and "temperature" in base_args:
                bad.add("temperature")
                del base_args["temperature"]
                continue
            if "top_p" in low and "top_p" in base_args:
                bad.add("top_p")
                del base_args["top_p"]
                continue
            if "stream_options" in low and "stream_options" in base_args:
                bad.add("stream_options")
                del base_args["stream_options"]
                continue
            if "max_completion_tokens" in low and not use_completion_tokens:
                use_completion_tokens = True
                continue
            if "max_tokens" in low and use_completion_tokens:
                use_completion_tokens = False
                continue
            if ("max_tokens" in low or "max_completion_tokens" in low) and key not in bad:
                parsed = parse_limit_from_error(msg)
                if parsed and parsed < cap:
                    candidates.insert(idx + 1, parsed)
                    idx += 1
                    continue
            if any(k in low for k in ("429", "rate limit", "rate-limit", "freeusagelimit", "401", "403", "unauthorized", "invalid api key", "connection error", "timed out", "timeout", "503", "502", "overloaded", "temporarily")):
                raise   # not a parameter problem — let the caller fail over to another model
            if idx + 1 < len(candidates):
                idx += 1
                continue
            kwargs.pop("max_tokens", None)
            kwargs.pop("max_completion_tokens", None)
            return api_client.chat.completions.create(**kwargs), None
    if last_err is not None:
        raise last_err
    return api_client.chat.completions.create(**base_args), None

def run_opencode_cli(model_id: str, messages: list):
    """Run via official OpenCode CLI when API key is 'public' so free tier works natively."""
    if not OPENCODE_BIN:
        return None
    prompt_parts = []
    for m in messages[-8:]:
        role = m.get("role", "user").upper()
        c = m.get("content", "")
        if isinstance(c, list):
            c = " ".join(x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text")
        prompt_parts.append(f"[{role}]\n{c}")
    prompt = "\n\n".join(prompt_parts)
    try:
        r = sp.run(
            [OPENCODE_BIN, "run", "-m", model_id, prompt],
            cwd=WORKDIR,
            text=True,
            capture_output=True,
            timeout=35,
        )
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
        return None
    except Exception:
        return None

# --- Work Mode Tools ---
WORK_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "run_bash",
            "description": f"Run a bash command inside {WORKDIR} and return stdout, stderr, and exit code.",
            "parameters": {
                "type": "object",
                "properties": {"command": {"type": "string", "description": "Shell command to execute"}},
                "required": ["command"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read contents of a file from the workspace.",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string", "description": "File path"}},
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write or overwrite a file in the workspace.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "File path"},
                    "content": {"type": "string", "description": "Full file content"},
                },
                "required": ["path", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List files and folders in a directory.",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string", "description": "Directory path (default: workspace root)"}},
            },
        },
    },
]

def resolve_ws_path(p: str) -> str:
    p = (p or ".").strip()
    return p if os.path.isabs(p) else os.path.abspath(os.path.join(getattr(TL, "dir", WORKDIR), p))

def exec_work_tool(name: str, args: dict) -> str:
    try:
        if name == "run_bash":
            cmd = args.get("command", "")
            r = sp.run(cmd, shell=True, cwd=getattr(TL, "dir", WORKDIR), text=True, capture_output=True, timeout=120, executable="/bin/bash")
            out = (r.stdout or "") + ("\n[stderr]\n" + r.stderr if r.stderr else "")
            return f"exit_code={r.returncode}\n{out[:12000]}"
        if name == "read_file":
            fp = resolve_ws_path(args.get("path", ""))
            if os.path.basename(fp) in SECRET_FILES:
                return "Tool error: this file holds access secrets and is not readable."
            with open(fp, encoding="utf-8", errors="replace") as f:
                return f.read(24000)
        if name == "write_file":
            fp = resolve_ws_path(args.get("path", ""))
            os.makedirs(os.path.dirname(fp), exist_ok=True)
            content = args.get("content", "")
            with open(fp, "w", encoding="utf-8") as f:
                f.write(content)
            return f"Wrote {len(content)} chars to {fp}"
        if name == "list_files":
            dp = resolve_ws_path(args.get("path", "."))
            items = sorted(os.listdir(dp))[:200]
            return "\n".join(items) if items else "(empty)"
        return f"Unknown tool: {name}"
    except Exception as e:
        return f"Tool error: {e}"

PAGE_HEAD = r"""<!doctype html>
<html lang="bn">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover,interactive-widget=resizes-content">
<title>Adda</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Hind+Siliguri:wght@400;500;600&display=swap" rel="stylesheet">
<script src="https://cdnjs.cloudflare.com/ajax/libs/marked/12.0.2/marked.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/dompurify/3.1.6/purify.min.js"></script>
<style>
:root{
  --bg:#000000;
  --side-bg:#0a0b0c;
  --surface:#121315;
  --surface-2:#1b1d20;
  --surface-3:#26292d;
  --border:#2a2d32;
  --border-soft:#1c1f23;
  --text:#eceef1;
  --text-2:#c2c7cf;
  --muted:#8f96a0;
  --blue:#8ab4f8;
  --blue-btn:#1a73e8;
  --btn-ink:#062e6f;
  --purple:#5645ad;
  --green:#3ddc97;
  --amber:#fbbc04;
  --red:#f28b82;
  --code-bg:#111316;
  --code-text:#e6e9ef;
  --badge-bg:rgba(138,180,248,.14);
  --badge-free-bg:rgba(61,220,151,.14);
  --shadow-lg:0 18px 48px rgba(0,0,0,.62);
  --shadow-bar:0 8px 28px rgba(0,0,0,.38);
  --glow-1:rgba(26,115,232,.26);
  --glow-2:rgba(86,69,173,.16);
}
:root[data-theme="midnight"]{
  --bg:#0b0f17;
  --side-bg:#080b12;
  --surface:#111827;
  --surface-2:#1a2334;
  --surface-3:#253147;
  --border:#2b3852;
  --border-soft:#192132;
  --text:#e8eef8;
  --text-2:#b7c5dc;
  --muted:#8496b4;
  --blue:#6eb1ff;
  --blue-btn:#2563eb;
  --btn-ink:#ffffff;
  --purple:#6d5ce7;
  --green:#34d399;
  --amber:#fbbf24;
  --red:#f87171;
  --code-bg:#0f1623;
  --code-text:#e4ebf7;
  --badge-bg:rgba(110,177,255,.15);
  --badge-free-bg:rgba(52,211,153,.15);
  --glow-1:rgba(37,99,235,.24);
  --glow-2:rgba(109,92,231,.16);
}
:root[data-theme="emerald"]{
  --bg:#0c130f;
  --side-bg:#090f0b;
  --surface:#131d17;
  --surface-2:#1b2920;
  --surface-3:#25372b;
  --border:#2d4335;
  --border-soft:#19261e;
  --text:#e6f0e9;
  --text-2:#b8cbbd;
  --muted:#88a190;
  --blue:#7ed99b;
  --blue-btn:#2e7d4b;
  --btn-ink:#072413;
  --purple:#5f7f67;
  --green:#4ade80;
  --amber:#e9c46a;
  --red:#f28b82;
  --code-bg:#0f1813;
  --code-text:#e4eee7;
  --badge-bg:rgba(126,217,155,.14);
  --badge-free-bg:rgba(74,222,128,.16);
  --glow-1:rgba(46,125,75,.28);
  --glow-2:rgba(126,217,155,.10);
}
:root[data-theme="cream"]{
  --bg:#faf7f0;
  --side-bg:#f2ede2;
  --surface:#f3eee3;
  --surface-2:#e9e2d3;
  --surface-3:#ddd4c1;
  --border:#d2c7b1;
  --border-soft:#e1d9c8;
  --text:#1d1a15;
  --text-2:#443e33;
  --muted:#6d6657;
  --blue:#2c5e46;
  --blue-btn:#35694e;
  --btn-ink:#ffffff;
  --purple:#5f5073;
  --green:#237343;
  --amber:#a86f00;
  --red:#b83227;
  --code-bg:#221f1a;
  --code-text:#f3efe6;
  --badge-bg:rgba(44,94,70,.12);
  --badge-free-bg:rgba(35,115,67,.13);
  --shadow-lg:0 18px 48px rgba(29,26,21,.16);
  --shadow-bar:0 8px 26px rgba(29,26,21,.09);
  --glow-1:rgba(53,105,78,.15);
  --glow-2:rgba(168,111,0,.07);
}

*{box-sizing:border-box;margin:0;padding:0;-webkit-tap-highlight-color:transparent}
html,body{height:100%;background:var(--bg);color:var(--text);font:15px/1.6 'Inter','Hind Siliguri',system-ui,-apple-system,sans-serif;overflow:hidden;-webkit-font-smoothing:antialiased}
button,textarea,input,select{font:inherit;color:inherit;background:none;border:0;outline:0}
button{cursor:pointer;transition:background-color .15s ease,color .15s ease,border-color .15s ease,transform .12s ease}
button:active{transform:scale(.965)}
svg{display:block;flex-shrink:0}

body,#app,header,#bar,#side,#settingsModal,#filesModal,#modelDrop,.u-bubble,.tl-wrap{
  transition:background-color .22s ease,color .22s ease,border-color .22s ease;
}

#app{
  position:relative;height:100dvh;max-width:780px;margin:0 auto;
  display:flex;flex-direction:column;background:var(--bg);overflow:hidden;
}
#app.home-glow::before{
  content:"";position:absolute;left:-15%;right:-15%;bottom:-80px;height:380px;
  background:radial-gradient(ellipse at 50% 100%, var(--glow-1) 0%, var(--glow-2) 45%, transparent 72%);
  pointer-events:none;z-index:0;
}

header{
  position:relative;z-index:10;display:flex;align-items:center;gap:6px;
  padding:10px 14px 8px;min-height:58px;border-bottom:1px solid transparent;
}
.icon-btn{
  width:40px;height:40px;border-radius:50%;display:grid;place-items:center;
  color:var(--text);flex-shrink:0;
}
.icon-btn:hover,.icon-btn:active{background:var(--surface-2)}
#pick{
  display:flex;align-items:center;gap:6px;padding:7px 11px;border-radius:16px;
  font-size:17px;font-weight:600;letter-spacing:-.2px;max-width:62vw;min-width:0;
}
#pick:hover,#pick:active{background:var(--surface-2)}
#pick .brand{color:var(--text);font-weight:600;white-space:nowrap}
#pick .mname{color:var(--muted);font-weight:400;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hdr-right{margin-left:auto;display:flex;align-items:center;gap:4px;flex-shrink:0}

#modelDrop{
  position:fixed;top:60px;left:50%;transform:translateX(-50%) translateY(-8px);
  width:min(368px, calc(100vw - 24px));max-height:74dvh;overflow-y:auto;
  background:var(--surface-2);border:1px solid var(--border);border-radius:22px;
  padding:8px;z-index:45;box-shadow:var(--shadow-lg);
  opacity:0;pointer-events:none;transition:opacity .18s ease,transform .18s ease;
}
#modelDrop.open{opacity:1;pointer-events:auto;transform:translateX(-50%) translateY(0)}
.m-opt{
  width:100%;display:flex;align-items:center;gap:12px;padding:10px 12px;
  border-radius:14px;text-align:left;
}
.m-opt:hover,.m-opt:active{background:var(--surface-3)}
.m-opt .chk{width:18px;height:18px;display:grid;place-items:center;color:var(--blue);font-weight:700;flex-shrink:0}
.m-opt .info{flex:1;min-width:0}
.m-opt .title{font-size:14px;font-weight:600;color:var(--text);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.m-opt .sub{font-size:11.5px;color:var(--muted);display:flex;align-items:center;flex-wrap:wrap;gap:6px;margin-top:2px}
.m-badge{font-size:10.5px;font-weight:600;padding:1.5px 7px;border-radius:999px;background:var(--badge-bg);color:var(--blue)}
.m-badge.free{background:var(--badge-free-bg);color:var(--green)}
.m-group{font-size:10.5px;color:var(--muted);padding:10px 12px 4px;text-transform:uppercase;letter-spacing:.8px;font-weight:700}

#log{
  position:relative;z-index:1;flex:1;overflow-y:auto;padding:10px 16px 18px;
  scroll-behavior:auto;-webkit-overflow-scrolling:touch;
}
#log::-webkit-scrollbar,#chatList::-webkit-scrollbar,#filesList::-webkit-scrollbar,#modelDrop::-webkit-scrollbar{width:5px}
#log::-webkit-scrollbar-thumb,#chatList::-webkit-scrollbar-thumb,#filesList::-webkit-scrollbar-thumb,#modelDrop::-webkit-scrollbar-thumb{background:var(--border);border-radius:999px}

.home-wrap{
  height:100%;display:flex;flex-direction:column;justify-content:flex-end;
  padding-bottom:18px;gap:6px;
}
.home-greet{
  font-size:26px;font-weight:600;line-height:1.28;margin-bottom:14px;padding:0 6px;letter-spacing:-.4px;
  background:linear-gradient(100deg, var(--text) 15%, var(--blue) 90%);
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;
}
.sugg-btn{
  display:flex;align-items:center;gap:14px;width:100%;padding:12px 12px;
  border-radius:16px;text-align:left;color:var(--text-2);font-size:14.5px;
  border:1px solid transparent;
}
.sugg-btn:hover,.sugg-btn:active{background:var(--surface-2);color:var(--text);border-color:var(--border-soft)}
.sugg-ico{width:30px;height:30px;border-radius:10px;display:grid;place-items:center;color:var(--blue);background:var(--surface-2);flex-shrink:0}

.u-row{display:flex;flex-direction:column;align-items:flex-end;gap:4px;margin:14px 0}
.u-bubble{
  max-width:84%;padding:11px 16px;background:var(--surface-2);color:var(--text);
  border:1px solid var(--border-soft);border-radius:20px 20px 6px 20px;
  white-space:pre-wrap;overflow-wrap:anywhere;font-size:15px;line-height:1.5;
}
.u-img{max-width:220px;border-radius:12px;margin-bottom:6px;display:block}

.a-block{margin:10px 0 24px}
.think-box,.work-box{margin-bottom:10px}
.think-toggle{
  display:inline-flex;align-items:center;gap:7px;color:var(--muted);font-size:13px;font-weight:500;padding:4px 0;
}
.think-toggle:hover{color:var(--text)}
.think-toggle svg{transition:transform .2s ease}
.think-toggle.open svg{transform:rotate(90deg)}
.think-body{
  display:none;margin-top:6px;padding:10px 12px;border-left:2px solid var(--border);
  background:var(--surface);border-radius:0 12px 12px 0;
  color:var(--muted);font-size:13px;white-space:pre-wrap;overflow-wrap:anywhere;max-height:240px;overflow-y:auto;
}
.think-body.open{display:block}

.work-files{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0 10px}
.file-chip{
  display:inline-flex;align-items:center;gap:8px;padding:7px 12px;
  background:var(--surface);border:1px solid var(--border);border-radius:12px;font-size:12.5px;color:var(--text);
}
.file-chip a{color:var(--blue);text-decoration:none;font-weight:600}
.file-chip a:hover{text-decoration:underline}

.pulse{display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--blue);animation:blink .95s ease-in-out infinite alternate;flex-shrink:0}
@keyframes blink{to{opacity:.25}}

.a-content{font-size:15px;line-height:1.68;color:var(--text);overflow-wrap:anywhere}
.a-content a{color:var(--blue);text-decoration:underline}
.a-content p,.a-content ul,.a-content ol,.a-content table,.a-content blockquote{margin:0 0 11px}
.a-content ul,.a-content ol{padding-left:22px}
.a-content h1,.a-content h2,.a-content h3{margin:16px 0 8px;font-weight:600;line-height:1.35;color:var(--text)}
.a-content h1{font-size:19.5px}.a-content h2{font-size:17.5px}.a-content h3{font-size:15.5px}
.a-content code{background:var(--surface-2);color:var(--text);padding:2px 6px;border-radius:6px;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:13px;border:1px solid var(--border-soft)}
.a-content pre{
  position:relative;background:var(--code-bg);color:var(--code-text);border:1px solid var(--border);
  border-radius:14px;padding:36px 14px 14px;margin:0 0 12px;overflow-x:auto;
}
.a-content pre code{background:none;border:0;color:inherit;padding:0;font-size:12.8px;line-height:1.55}
.code-copy{
  position:absolute;top:7px;right:8px;font-size:11px;font-weight:600;color:var(--code-text);opacity:.85;
  background:rgba(255,255,255,.12);padding:3px 9px;border-radius:8px;
}
.code-copy:hover{opacity:1;background:rgba(255,255,255,.2)}
.a-content table{display:block;overflow-x:auto;border-collapse:collapse}
.a-content th,.a-content td{border:1px solid var(--border);padding:7px 10px;text-align:left;font-size:13.5px}
.a-content th{background:var(--surface-2);font-weight:600}
.a-content blockquote{border-left:3px solid var(--blue);padding:4px 0 4px 12px;color:var(--muted)}

.a-actions{display:flex;align-items:center;gap:4px;margin-top:8px;color:var(--muted)}
.act-btn{width:34px;height:34px;border-radius:50%;display:grid;place-items:center;color:var(--muted)}
.act-btn:hover,.act-btn:active,.act-btn.liked{background:var(--surface-2);color:var(--blue)}
.act-speak{margin-left:auto}

.confirm-card{margin:10px 0;padding:13px 14px;background:var(--surface);border:1px solid var(--amber);border-radius:16px;font-size:13.5px;color:var(--text)}
.confirm-btns{display:flex;gap:8px;margin-top:10px;flex-wrap:wrap}
.confirm-yes{padding:7px 14px;border-radius:12px;background:var(--blue);color:var(--btn-ink);font-weight:600;font-size:13px}
.confirm-no{padding:7px 14px;border-radius:12px;background:var(--surface-3);color:var(--text);font-size:13px}
.cont-btn{
  margin-top:8px;padding:7px 14px;border-radius:14px;background:var(--surface-2);border:1px solid var(--border);
  color:var(--blue);font-size:13px;font-weight:600;display:inline-flex;align-items:center;gap:6px;
}
.disclaimer{font-size:11.5px;color:var(--muted);margin-top:6px;opacity:.85}

/* --- Bottom Dock & Aligned Pills --- */
.bottom-dock{position:relative;z-index:5;padding:6px 12px calc(12px + env(safe-area-inset-bottom))}
.dock-row{
  display:flex;align-items:center;justify-content:center;gap:8px;flex-wrap:wrap;
  margin-bottom:8px;
}
.mode-pills{display:inline-flex;align-items:center;gap:4px;padding:3px;border-radius:999px;background:var(--surface);border:1px solid var(--border-soft)}
.mode-pill{
  padding:5px 15px;border-radius:999px;font-size:12.5px;font-weight:600;color:var(--muted);
  display:inline-flex;align-items:center;gap:6px;line-height:1.2;
}
.mode-pill.active{background:var(--surface-2);color:var(--text);box-shadow:0 1px 4px rgba(0,0,0,.22)}
.mode-pill.hidden{display:none!important}
.mode-pill.locked{color:var(--blue)}

.eff-pill{
  display:inline-flex;align-items:center;gap:6px;
  padding:7px 13px;border-radius:999px;font-size:12.5px;font-weight:600;line-height:1.2;
  background:var(--surface);color:var(--muted);border:1px solid var(--border);
}
.eff-pill:hover{color:var(--text);border-color:var(--blue)}
.eff-dot{width:7px;height:7px;border-radius:50%;background:var(--muted);flex-shrink:0}
.eff-pill[data-eff="low"] .eff-dot{background:var(--green)}
.eff-pill[data-eff="medium"] .eff-dot{background:var(--blue)}
.eff-pill[data-eff="high"] .eff-dot{background:var(--amber);box-shadow:0 0 6px var(--amber)}
.eff-pill[data-eff="max"] .eff-dot{background:var(--red);box-shadow:0 0 7px var(--red)}
.eff-pill[data-eff="low"]{color:var(--green);border-color:var(--green)}
.eff-pill[data-eff="medium"]{color:var(--blue);border-color:var(--blue)}
.eff-pill[data-eff="high"]{color:var(--amber);border-color:var(--amber)}
.eff-pill[data-eff="max"]{color:var(--red);border-color:var(--red)}

.engine-pills{display:none;align-items:center;justify-content:safe center;gap:6px;margin-bottom:9px;flex-wrap:nowrap;overflow-x:auto}
.engine-pills.on{display:flex}
.eng-pill{
  padding:5px 12px;border-radius:999px;font-size:12px;font-weight:600;color:var(--muted);
  background:var(--surface);border:1px solid var(--border);line-height:1.2;white-space:nowrap;flex-shrink:0;
}
.eng-pill:hover{color:var(--text)}
.eng-pill.active{background:var(--badge-bg);color:var(--blue);border-color:var(--blue)}
.eng-pill.hidden{display:none!important}

.live-time{font-size:11.5px;color:var(--blue);margin-left:4px;font-variant-numeric:tabular-nums;font-weight:600}

#attachPreview{
  display:none;flex-wrap:wrap;align-items:center;gap:6px;margin:0 4px 8px;padding:7px 11px;
  background:var(--surface-2);border:1px solid var(--border);border-radius:14px;font-size:12.5px;color:var(--text);
}
#attachPreview.on{display:flex}
.att-chip{display:inline-flex;align-items:center;gap:6px;padding:4px 9px;background:var(--surface-3);border-radius:10px;font-size:12px}
.att-chip img{width:24px;height:24px;border-radius:6px;object-fit:cover}
.att-chip button{color:var(--muted);padding:0 2px;font-size:13px}

#bar{
  display:flex;align-items:flex-end;gap:4px;padding:6px 7px;
  background:var(--surface-2);border-radius:30px;border:1px solid var(--border);
  box-shadow:var(--shadow-bar);
}
#bar:focus-within{border-color:var(--blue);box-shadow:0 0 0 2px var(--badge-bg), var(--shadow-bar)}
.bar-btn{
  width:42px;height:42px;border-radius:50%;display:grid;place-items:center;
  color:var(--text);flex:none;
}
.bar-btn:hover,.bar-btn:active{background:var(--surface-3)}
#t{
  flex:1;resize:none;max-height:140px;min-height:42px;height:42px;
  padding:9px 8px;line-height:24px;font-size:15.5px;color:var(--text);background:transparent;
}
#t::placeholder{color:var(--muted)}
#go{
  width:42px;height:42px;border-radius:50%;display:grid;place-items:center;flex:none;
  background:var(--purple);color:#fff;
}
#go.ready{background:var(--blue-btn)}
#go.stop{background:#c53929}
#micBtn.rec{background:#c53929;color:#fff;animation:blink .8s infinite alternate}

/* --- Gemini-style Vertical Live Timeline --- */
.tl-wrap{margin:6px 0 12px}
.tl-hdr{
  display:inline-flex;align-items:center;gap:7px;color:var(--muted);font-size:13px;
  font-weight:500;padding:4px 0;text-align:left;max-width:100%;
}
.tl-hdr:hover{color:var(--text)}
.tl-hdr svg.chev{transition:transform .2s ease;flex-shrink:0}
.tl-hdr.open svg.chev{transform:rotate(180deg)}
.tl-body{
  display:none;margin:8px 0 4px 8px;padding:2px 0 2px 18px;
  border-left:1.5px solid var(--border);position:relative;
}
.tl-body.open{display:block}
.tl-item{position:relative;padding:6px 0 8px;font-size:13px;line-height:1.45;color:var(--text-2)}
.tl-item-hdr{display:flex;align-items:flex-start;gap:10px;cursor:pointer}
.tl-item-hdr:hover{color:var(--text)}
.tl-ico{
  position:absolute;left:-27px;top:6px;width:18px;height:18px;border-radius:50%;
  background:var(--bg);display:grid;place-items:center;color:var(--muted);
}
.tl-item.active .tl-ico{color:var(--blue)}
.tl-dot{width:6px;height:6px;border-radius:50%;background:var(--muted)}
.tl-item.active .tl-dot{background:var(--blue);animation:blink .95s infinite alternate}
.tl-out{
  display:none;margin:6px 0 0 0;padding:8px 10px;background:var(--code-bg);color:var(--code-text);
  border:1px solid var(--border);border-radius:10px;
  font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:11.5px;
  white-space:pre-wrap;max-height:180px;overflow:auto;
}
.tl-item.open .tl-out{display:block}

/* --- Sidebar --- */
.shade{
  position:fixed;inset:0;background:rgba(0,0,0,.58);opacity:0;pointer-events:none;
  transition:opacity .22s ease;z-index:30;backdrop-filter:blur(2px);
}
.shade.on{opacity:1;pointer-events:auto}
#side{
  position:fixed;top:0;bottom:0;left:0;width:85%;max-width:320px;
  background:var(--side-bg);z-index:35;transform:translateX(-100%);
  transition:transform .24s cubic-bezier(.2,.8,.2,1);
  display:flex;flex-direction:column;border-right:1px solid var(--border-soft);
}
#side.open{transform:translateX(0)}
.side-top{display:flex;align-items:center;padding:14px 16px 8px;gap:8px}
.side-top .brand{font-size:19px;font-weight:700;flex:1;color:var(--text)}
.side-search-wrap{display:none;padding:0 14px 8px}
.side-search-wrap.on{display:block}
.side-search{width:100%;padding:9px 14px;background:var(--surface-2);border:1px solid var(--border);border-radius:18px;font-size:14px;color:var(--text)}
.side-nav{padding:4px 10px}
.nav-item{
  width:100%;display:flex;align-items:center;gap:12px;padding:10px 12px;
  border-radius:18px;font-size:14.5px;color:var(--text-2);text-align:left;
}
.nav-item:hover,.nav-item:active{background:var(--surface-2);color:var(--text)}
.side-sec-hdr{
  display:flex;align-items:center;justify-content:space-between;
  padding:14px 18px 6px;font-size:12px;font-weight:600;color:var(--muted);text-transform:uppercase;letter-spacing:.6px;
}
#chatList{flex:1;overflow-y:auto;padding:4px 10px}
.chat-row{display:flex;align-items:center;gap:7px;padding:9px 12px;border-radius:16px;margin-bottom:2px;cursor:pointer}
.chat-row:hover{background:var(--surface)}
.chat-row.sel{background:var(--surface-2)}
.chat-run-dot{width:7px;height:7px;border-radius:50%;background:var(--blue);flex-shrink:0;animation:blink .9s infinite alternate}
.chat-row .ctitle{flex:1;font-size:14px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:var(--text)}
.chat-row .cact{opacity:.55;padding:3px 4px;border-radius:8px;color:var(--muted);font-size:12.5px}
.chat-row .cact:hover{opacity:1;background:var(--surface-3)}
.chat-row .cact.pinned{opacity:1;color:var(--blue)}
.side-foot{
  display:flex;align-items:center;gap:8px;padding:12px 14px calc(14px + env(safe-area-inset-bottom));
  border-top:1px solid var(--border-soft);
}
.pill-blue{
  padding:9px 15px;border-radius:999px;background:var(--blue);color:var(--btn-ink);
  font-weight:600;font-size:13.5px;display:inline-flex;align-items:center;gap:6px;white-space:nowrap;
}
.pill-dark{
  width:40px;height:40px;border-radius:50%;background:var(--surface-2);border:1px solid var(--border-soft);
  display:grid;place-items:center;color:var(--text);flex-shrink:0;
}

/* --- Modals --- */
#settingsModal,#filesModal{
  position:fixed;left:50%;top:50%;transform:translate(-50%,-50%) scale(.96);
  width:min(460px, calc(100vw - 24px));max-height:86dvh;
  background:var(--surface-2);border:1px solid var(--border);border-radius:24px;
  padding:20px;z-index:50;box-shadow:var(--shadow-lg);
  opacity:0;pointer-events:none;transition:opacity .18s ease,transform .18s ease;
}
#settingsModal{overflow-y:auto}
#filesModal{display:flex;flex-direction:column;overflow:hidden;padding:18px}
#settingsModal.open,#filesModal.open{opacity:1;pointer-events:auto;transform:translate(-50%,-50%) scale(1)}
#filesModal .set-h,#filesModal .tab-row,#filesActions{flex-shrink:0}
#filesList{flex:1;overflow-y:auto;min-height:0;padding-right:2px;-webkit-overflow-scrolling:touch}

.set-h{font-size:17.5px;font-weight:700;margin-bottom:12px;display:flex;justify-content:space-between;align-items:center;color:var(--text)}
.quota-card{background:var(--bg);border:1px solid var(--border);border-radius:16px;padding:14px;margin-bottom:12px}
.q-row{display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px;gap:8px}
.q-bar{height:7px;background:var(--surface-3);border-radius:999px;overflow:hidden;margin:8px 0}
.q-fill{height:100%;background:var(--green);transition:width .3s ease}
.q-tbl{width:100%;border-collapse:collapse;font-size:12px;margin-top:8px}
.q-tbl th,.q-tbl td{border-bottom:1px solid var(--border-soft);padding:5px 2px;text-align:left}
.q-tbl th{color:var(--muted);font-weight:600}
.prof-pill{font-size:12px;color:var(--blue);background:var(--badge-bg);padding:7px 11px;border-radius:10px;margin-bottom:10px;font-weight:500}
.set-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.set-lbl{display:block;font-size:12px;font-weight:600;color:var(--muted);margin:10px 0 4px}
.set-inp{
  width:100%;padding:9px 12px;background:var(--bg);border:1px solid var(--border);
  border-radius:12px;font-size:13.5px;color:var(--text);
}
.set-inp:focus{border-color:var(--blue)}
.set-save{
  width:100%;margin-top:16px;padding:11px;border-radius:18px;
  background:var(--blue);color:var(--btn-ink);font-weight:700;font-size:14.5px;
}

.theme-row{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:4px 0 8px}
.theme-btn{
  display:flex;flex-direction:column;align-items:center;gap:5px;
  padding:8px 6px;border-radius:12px;border:1.5px solid var(--border);
  background:var(--bg);color:var(--text);font-size:11.5px;font-weight:600;
}
.theme-btn:hover{border-color:var(--blue)}
.theme-btn.active{border-color:var(--blue);box-shadow:0 0 0 2px var(--badge-bg)}
.th-sw{width:22px;height:22px;border-radius:50%;border:1px solid var(--border)}
.th-oled{background:linear-gradient(135deg,#000 50%,#1a73e8 50%)}
.th-midnight{background:linear-gradient(135deg,#0b0f17 50%,#6eb1ff 50%)}
.th-emerald{background:linear-gradient(135deg,#0c130f 50%,#7ed99b 50%)}
.th-cream{background:linear-gradient(135deg,#faf7f0 50%,#35694e 50%)}

.tab-row{display:flex;gap:8px;margin-bottom:12px}
.tab-btn{flex:1;padding:8px;border-radius:14px;background:var(--bg);color:var(--muted);font-size:13px;font-weight:600;border:1px solid var(--border-soft)}
.tab-btn.active{background:var(--blue);color:var(--btn-ink);border-color:transparent}
.f-row{display:flex;align-items:center;gap:8px;padding:9px 10px;background:var(--bg);border:1px solid var(--border);border-radius:14px;margin-bottom:7px;font-size:13px}
.f-name{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.f-meta{font-size:11px;color:var(--muted)}
.f-act{padding:5px 10px;border-radius:10px;background:var(--surface-3);color:var(--blue);font-size:12px;font-weight:600;text-decoration:none}
.f-del{padding:5px 9px;border-radius:10px;background:rgba(242,139,130,.15);color:var(--red);font-size:12px;font-weight:600}

/* --- Desktop / PC Layout (>= 900px) --- */
@media (min-width: 900px) {
  body{display:flex;flex-direction:row}
  #side{
    position:relative;transform:none!important;width:276px;min-width:276px;max-width:276px;
    height:100dvh;z-index:2;
  }
  #sideCloseBtn,#menuBtn{display:none!important}
  .shade{display:none!important}
  #app{flex:1;max-width:none;height:100dvh;margin:0}
  header{padding:12px 28px 10px;border-bottom:1px solid var(--border-soft)}
  #log{padding:18px max(24px, calc((100% - 880px) / 2)) 22px}
  .bottom-dock{padding:8px max(24px, calc((100% - 880px) / 2)) 18px}
  .u-bubble{max-width:72%}
  .home-greet{font-size:32px}
  #modelDrop{left:304px;transform:translateY(-8px)}
  #modelDrop.open{transform:translateY(0)}
  #settingsModal,#filesModal{width:min(540px, 85vw)}
}

/* --- User Prompt Actions (1-click Copy & Edit) --- */
.u-actions{display:flex;align-items:center;gap:4px;opacity:1;transition:opacity .15s ease;padding-right:4px}
.u-act-btn{
  display:inline-flex;align-items:center;gap:4px;min-height:30px;padding:4px 12px;border-radius:999px;
  font-size:11.5px;font-weight:500;color:var(--muted);background:var(--surface);border:1px solid var(--border);
}
.u-act-btn:hover,.u-act-btn:active{background:var(--surface-2);color:var(--text);border-color:var(--blue)}
.u-act-btn.ok{color:var(--green)}
#editBanner{
  display:none;align-items:center;justify-content:space-between;gap:8px;
  margin:0 4px 8px;padding:6px 12px;border-radius:12px;
  background:var(--badge-bg);border:1px solid var(--blue);color:var(--blue);font-size:12px;font-weight:600;
}
#editBanner.on{display:flex}
#editCancelBtn{color:var(--text);font-size:12px;font-weight:600;padding:2px 8px;border-radius:8px;background:var(--surface-2)}
.m-opt.disabled{opacity:.42;cursor:not-allowed}
.m-opt.disabled:hover{background:transparent}

/* --- Extra Features: Model Search, Drag-Drop, Toast, Live Tok Counter, Export Menu --- */
.m-search-wrap{position:sticky;top:-8px;z-index:2;background:var(--surface-2);padding:2px 2px 8px;margin-bottom:2px}
.m-search{
  width:100%;padding:8px 12px;background:var(--bg);border:1px solid var(--border);
  border-radius:12px;font-size:13px;color:var(--text);
}
.m-search:focus{border-color:var(--blue)}
#dropOverlay{
  position:fixed;inset:0;z-index:90;display:none;place-items:center;
  background:rgba(10,12,18,.76);backdrop-filter:blur(4px);
  border:2px dashed var(--blue);pointer-events:none;
}
#dropOverlay.on{display:grid}
.drop-card{
  background:var(--surface-2);border:1px solid var(--blue);border-radius:20px;
  padding:24px 32px;text-align:center;color:var(--text);box-shadow:var(--shadow-lg);
}
.drop-card .drop-ico{font-size:32px;margin-bottom:8px}
.drop-card .drop-txt{font-size:16px;font-weight:600}
.drop-card .drop-sub{font-size:12.5px;color:var(--muted);margin-top:4px}
#toast{
  position:fixed;left:50%;bottom:calc(88px + env(safe-area-inset-bottom));
  transform:translateX(-50%) translateY(12px);z-index:95;
  padding:8px 16px;border-radius:999px;background:var(--surface-3);color:var(--text);
  border:1px solid var(--border);font-size:12.5px;font-weight:600;
  box-shadow:var(--shadow-lg);opacity:0;pointer-events:none;
  transition:opacity .18s ease,transform .18s ease;
}
#toast.on{opacity:1;transform:translateX(-50%) translateY(0)}
#tokCounter{
  display:none;text-align:right;font-size:11px;color:var(--muted);
  padding:2px 10px 0;font-variant-numeric:tabular-nums;
}
#tokCounter.on{display:block}
.set-row-btns{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:10px}
.set-sec-btn{
  padding:9px 10px;border-radius:12px;background:var(--bg);border:1px solid var(--border);
  color:var(--text-2);font-size:12.5px;font-weight:600;text-align:center;
}
.set-sec-btn:hover{border-color:var(--blue);color:var(--text)}
.set-sec-btn.danger{color:var(--red);border-color:rgba(242,139,130,.35)}
.set-sec-btn.danger:hover{background:rgba(242,139,130,.12)}
.scroll-fab{
  position:fixed;right:18px;bottom:calc(126px + env(safe-area-inset-bottom));z-index:12;
  width:36px;height:36px;border-radius:50%;background:var(--surface-2);border:1px solid var(--border);
  color:var(--text);display:none;place-items:center;box-shadow:var(--shadow-bar);
}
.scroll-fab.on{display:grid}
@media (min-width:900px){.scroll-fab{right:28px}}

/* --- Classic Human-Crafted UI: Skill Chip, Skill Modal, Tabbed Settings, Upgraded Storage, Preview --- */
#activeSkillBar{
  display:none;align-items:center;justify-content:space-between;gap:8px;
  margin:0 4px 7px;padding:5px 11px;border-radius:10px;
  background:var(--surface);border:1px solid var(--border);font-size:12px;color:var(--text-2);
}

/* === V8 STRUCTURED INPUTS & OUTPUTS CARDS === */
.f-cats{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}
.f-cat{border:1px solid var(--border);background:transparent;color:var(--text-2);font-size:11.5px;font-weight:500;padding:4px 10px;border-radius:999px;cursor:pointer;transition:.15s}
.f-cat:hover{border-color:#4b5563;color:var(--text)}
.f-cat.active{background:var(--accent);border-color:var(--accent);color:#fff}
.f-summary{font-size:11.5px;color:var(--muted);margin-bottom:8px;display:flex;align-items:center;justify-content:space-between;gap:8px}
.f-card{background:var(--surface-2,#1a1d24);border:1px solid var(--border);border-radius:12px;padding:10px 12px;margin-bottom:8px;display:flex;flex-direction:column;gap:8px;transition:border-color .15s}
.f-card:hover{border-color:#3f4756}
.f-card-top{display:flex;align-items:center;gap:10px;min-width:0}
.f-thumb{width:40px;height:40px;border-radius:8px;object-fit:cover;border:1px solid var(--border);flex-shrink:0;background:#101216}
.f-badge-lg{width:40px;height:40px;border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:10px;font-weight:700;letter-spacing:.3px;flex-shrink:0;border:1px solid var(--border);background:#12151b;color:var(--text-2)}
.f-badge-lg.img{background:rgba(59,130,246,.14);border-color:rgba(59,130,246,.35);color:#93c5fd}
.f-badge-lg.vid{background:rgba(168,85,247,.14);border-color:rgba(168,85,247,.35);color:#d8b4fe}
.f-badge-lg.aud{background:rgba(236,72,153,.14);border-color:rgba(236,72,153,.35);color:#f9a8d4}
.f-badge-lg.m3d{background:rgba(245,158,11,.14);border-color:rgba(245,158,11,.35);color:#fcd34d}
.f-badge-lg.code{background:rgba(34,197,94,.12);border-color:rgba(34,197,94,.32);color:#86efac}
.f-badge-lg.doc{background:rgba(14,165,233,.12);border-color:rgba(14,165,233,.32);color:#7dd3fc}
.f-card-info{min-width:0;flex:1}
.f-card-name{font-size:13.5px;font-weight:600;color:var(--text);word-break:break-word;line-height:1.25}
.f-card-meta{font-size:11.5px;color:var(--muted);margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.f-card-actions{display:flex;align-items:center;gap:6px;flex-wrap:wrap;border-top:1px solid rgba(255,255,255,.05);padding-top:7px}
.f-card-actions .f-act,.f-card-actions .f-del{padding:5px 10px;font-size:11.5px;border-radius:8px;text-decoration:none}
.f-card-actions .f-del{margin-left:auto}
#previewBody video,#previewBody audio{width:100%;max-height:65vh;border-radius:10px;background:#000}

#activeSkillBar.on{display:flex}
.sk-chip{display:inline-flex;align-items:center;gap:6px;padding:3px 9px;border-radius:999px;background:rgba(139,92,246,.16);border:1px solid rgba(139,92,246,.38);color:#e9d5ff;font-size:11.5px;font-weight:500;max-width:210px}
.sk-chip-n{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.sk-chip-x{border:none;background:none;color:inherit;opacity:.75;cursor:pointer;padding:0;font-size:12px;line-height:1}
.sk-chip-x:hover{opacity:1}
.sk-row{display:flex;align-items:flex-start;justify-content:space-between;gap:10px}
.sk-check{width:18px;height:18px;border-radius:5px;border:1px solid var(--border);display:inline-flex;align-items:center;justify-content:center;font-size:11px;flex-shrink:0;margin-top:2px;color:transparent}
.sk-row.active .sk-check{background:var(--accent);border-color:var(--accent);color:#fff}
.sk-foot{display:flex;align-items:center;justify-content:space-between;gap:8px;padding-top:10px;margin-top:8px;border-top:1px solid var(--border)}
#activeSkillBar{flex-wrap:wrap;gap:6px;align-items:center}

.sk-active-left{display:flex;align-items:center;gap:6px;min-width:0}
.sk-active-name{font-weight:600;color:var(--blue);white-space:nowrap}
.sk-active-desc{color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sk-clear{color:var(--muted);font-size:13px;padding:2px 6px;border-radius:6px;flex-shrink:0}
.sk-clear:hover{color:var(--text);background:var(--surface-3)}

.dock-util-pill{
  display:inline-flex;align-items:center;gap:5px;
  padding:6px 12px;border-radius:999px;font-size:12.5px;font-weight:500;line-height:1.2;
  background:var(--surface);color:var(--text-2);border:1px solid var(--border);
}
.dock-util-pill:hover{color:var(--text);border-color:var(--blue)}
.dock-util-pill.on{color:var(--blue);border-color:var(--blue);background:var(--badge-bg)}

#skillModal,#previewModal{
  position:fixed;left:50%;top:50%;transform:translate(-50%,-50%) scale(.97);
  width:min(520px, calc(100vw - 24px));max-height:82dvh;
  background:var(--surface);border:1px solid var(--border);border-radius:18px;
  padding:18px;z-index:55;box-shadow:var(--shadow-lg);
  display:flex;flex-direction:column;overflow:hidden;
  opacity:0;pointer-events:none;transition:opacity .16s ease,transform .16s ease;
}
#skillModal.open,#previewModal.open{opacity:1;pointer-events:auto;transform:translate(-50%,-50%) scale(1)}
#previewModal{width:min(760px, calc(100vw - 24px));max-height:86dvh}
#skillList{flex:1;overflow-y:auto;min-height:0;margin-top:8px;display:flex;flex-direction:column;gap:4px}
.sk-row{
  width:100%;text-align:left;padding:10px 12px;border-radius:10px;
  border:1px solid transparent;background:transparent;
  display:flex;flex-direction:column;gap:2px;
}
.sk-row:hover{background:var(--surface-2);border-color:var(--border)}
.sk-row.active{background:var(--badge-bg);border-color:var(--blue)}
.sk-row-name{font-size:13.5px;font-weight:600;color:var(--text)}
.sk-row-desc{font-size:12px;color:var(--muted);line-height:1.4;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}

/* Classic Settings Panel Redesign */
#settingsModal{
  background:var(--surface);border:1px solid var(--border);border-radius:18px;
  padding:0;display:flex;flex-direction:column;overflow:hidden;
  width:min(520px, calc(100vw - 24px));max-height:84dvh;
}
.set-top{
  display:flex;align-items:center;justify-content:space-between;
  padding:15px 20px 12px;border-bottom:1px solid var(--border-soft);flex-shrink:0;
}
.set-title{font-size:16px;font-weight:600;letter-spacing:-.2px;color:var(--text)}
.set-tabs{
  display:flex;gap:4px;padding:8px 16px;border-bottom:1px solid var(--border-soft);
  background:var(--bg);flex-shrink:0;overflow-x:auto;
}
.set-tab{
  padding:6px 13px;border-radius:8px;font-size:12.5px;font-weight:500;color:var(--muted);
  white-space:nowrap;border:1px solid transparent;
}
.set-tab:hover{color:var(--text);background:var(--surface)}
.set-tab.active{color:var(--text);background:var(--surface-2);border-color:var(--border);font-weight:600}
.set-body{flex:1;overflow-y:auto;padding:16px 20px 18px;min-height:0}
.set-pane{display:none}
.set-pane.active{display:block}
.set-section{padding-bottom:14px;margin-bottom:14px;border-bottom:1px solid var(--border-soft)}
.set-section:last-child{border-bottom:0;margin-bottom:0;padding-bottom:0}
.set-sec-title{font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.7px;color:var(--muted);margin-bottom:8px}
.set-foot{
  display:flex;align-items:center;justify-content:space-between;gap:10px;
  padding:12px 20px;border-top:1px solid var(--border-soft);background:var(--bg);flex-shrink:0;
}
.set-save{margin-top:0;width:auto;padding:9px 20px;border-radius:10px;font-size:13.5px;font-weight:600}
.set-uid{font-size:11.5px;color:var(--muted);font-family:ui-monospace,SFMono-Regular,Menlo,monospace;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}

/* Memory items */
.mem-add-row{display:flex;gap:8px;margin-bottom:10px}
.mem-list{display:flex;flex-direction:column;gap:6px}
.mem-item{
  display:flex;align-items:flex-start;gap:8px;padding:9px 10px;
  background:var(--bg);border:1px solid var(--border);border-radius:10px;font-size:13px;
}
.mem-item.off{opacity:.52}
.mem-txt{flex:1;color:var(--text);line-height:1.4;overflow-wrap:anywhere}
.mem-chk{margin-top:3px;accent-color:var(--blue);cursor:pointer}
.mem-del{color:var(--muted);font-size:12.5px;padding:2px 6px;border-radius:6px}
.mem-del:hover{color:var(--red);background:rgba(242,139,130,.12)}

/* Tools status grid */
.tool-grid{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.tool-card{
  display:flex;align-items:center;justify-content:space-between;gap:8px;
  padding:9px 12px;background:var(--bg);border:1px solid var(--border);border-radius:10px;font-size:12.5px;
}
.tool-name{color:var(--text-2);font-weight:500}
.tool-badge{font-size:11px;font-weight:600;padding:2px 7px;border-radius:999px}
.tool-badge.ok{background:var(--badge-free-bg);color:var(--green)}
.tool-badge.no{background:rgba(242,139,130,.14);color:var(--red)}

/* Classic Storage Manager */
#filesModal{
  background:var(--surface);border:1px solid var(--border);border-radius:18px;
  padding:0;width:min(680px, calc(100vw - 24px));max-height:86dvh;
}
.files-top{padding:15px 20px 10px;border-bottom:1px solid var(--border-soft);flex-shrink:0}
.files-toolbar{display:flex;align-items:center;gap:8px;margin-top:10px;flex-wrap:wrap}
.files-search{flex:1;min-width:140px;padding:7px 11px;background:var(--bg);border:1px solid var(--border);border-radius:9px;font-size:13px;color:var(--text)}
.files-search:focus{border-color:var(--blue)}
.files-sort{padding:7px 10px;background:var(--bg);border:1px solid var(--border);border-radius:9px;font-size:12.5px;color:var(--text)}
.files-body{flex:1;overflow-y:auto;padding:12px 20px 16px;min-height:0}
.dropzone-in{
  border:1.5px dashed var(--border);border-radius:12px;padding:14px;text-align:center;
  background:var(--bg);color:var(--muted);font-size:12.5px;margin-bottom:12px;cursor:pointer;
}
.dropzone-in:hover{border-color:var(--blue);color:var(--text)}
.f-row{border-radius:10px;padding:9px 12px;gap:10px}
.f-type{
  font-size:10px;font-weight:700;letter-spacing:.4px;padding:3px 6px;border-radius:6px;
  background:var(--surface-2);color:var(--muted);flex-shrink:0;min-width:38px;text-align:center;border:1px solid var(--border-soft);
}
.f-type.img{color:var(--blue)}.f-type.vid{color:var(--amber)}.f-type.code{color:var(--green)}
.f-act{border-radius:7px;padding:5px 9px;font-size:11.5px;background:var(--surface-2);border:1px solid var(--border-soft);color:var(--text-2)}
.f-act:hover{border-color:var(--blue);color:var(--blue)}
.f-del{border-radius:7px;padding:5px 8px;font-size:11.5px}

#previewBody{
  flex:1;overflow:auto;min-height:0;margin-top:10px;
  background:var(--bg);border:1px solid var(--border);border-radius:12px;padding:12px;
}
#previewBody img{max-width:100%;max-height:66dvh;display:block;margin:0 auto;border-radius:8px}
#previewBody pre{margin:0;white-space:pre-wrap;overflow-wrap:anywhere;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12.5px;color:var(--text);line-height:1.5}
.sync-dot{display:inline-block;width:7px;height:7px;border-radius:50%;background:var(--green);margin-right:4px;vertical-align:middle}
#freebuffModal{
  position:fixed;left:50%;top:50%;transform:translate(-50%,-50%) scale(.97);
  width:min(760px, calc(100vw - 24px));max-height:86dvh;
  background:var(--surface);border:1px solid var(--border);border-radius:18px;
  padding:18px;z-index:56;box-shadow:var(--shadow-lg);
  display:flex;flex-direction:column;overflow:hidden;gap:10px;
  opacity:0;pointer-events:none;transition:opacity .16s ease,transform .16s ease;
}
#freebuffModal.open{opacity:1;pointer-events:auto;transform:translate(-50%,-50%) scale(1)}
.fb-login-card{
  background:var(--bg);border:1px solid var(--border);border-radius:12px;
  padding:12px 14px;display:flex;flex-direction:column;gap:8px;font-size:13px;
}
.fb-login-row{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
.fb-term-out{
  flex:1;min-height:240px;max-height:48dvh;overflow:auto;margin:0;
  background:#0a0b0d;color:#e5e7eb;border:1px solid var(--border);border-radius:10px;
  padding:12px;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12px;
  line-height:1.45;white-space:pre-wrap;overflow-wrap:anywhere;
}
.fb-term-bar{display:flex;gap:8px;align-items:center}
.fb-term-inp{
  flex:1;padding:8px 12px;background:var(--bg);border:1px solid var(--border);
  border-radius:9px;font-size:13px;color:var(--text);font-family:ui-monospace,SFMono-Regular,Menlo,monospace;
}
.fb-term-inp:focus{border-color:var(--blue)}
.fb-btn{
  padding:7px 12px;border-radius:9px;background:var(--surface-2);border:1px solid var(--border);
  color:var(--text);font-size:12.5px;font-weight:600;white-space:nowrap;text-decoration:none;
}
.fb-btn:hover{border-color:var(--blue);color:var(--blue)}
.fb-btn.primary{background:var(--blue);color:var(--btn-ink);border-color:transparent}
.fb-btn.danger{color:var(--red);border-color:rgba(242,139,130,.35)}
#slashMenu{
  display:none;position:relative;margin:0 4px 7px;padding:6px;
  background:var(--surface);border:1px solid var(--border);border-radius:12px;
  box-shadow:var(--shadow-lg);max-height:220px;overflow-y:auto;
}
#slashMenu.on{display:flex;flex-direction:column;gap:2px}
.sl-item{
  width:100%;display:flex;align-items:center;justify-content:space-between;gap:10px;
  padding:7px 10px;border-radius:8px;text-align:left;font-size:12.5px;color:var(--text);
}
.sl-item:hover{background:var(--surface-2)}
.sl-cmd{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-weight:600;color:var(--blue)}
.sl-desc{color:var(--muted);font-size:11.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
</style>
"""