# ==============================================================================
# C3_Blender_Render.py — Standalone Google Colab T4 GPU Blender -> MP4 Render GUI
# ==============================================================================
# Purpose:
#   5th companion file for Adda (kaggleXcollab-free-models).
#   Generate your Blender project (.blend / .py / .zip) using K1+K2 or C1+C2,
#   then open a Google Colab notebook with T4 GPU enabled and run:
#       !python C3_Blender_Render.py    (or `%run C3_Blender_Render.py` for auto Drive mount)
#   Opens a public web GUI to upload your project, configure Cycles GPU / EEVEE
#   render settings, monitor live frame progress & logs, preview the MP4, and
#   download (or auto-save to Google Drive).
# ==============================================================================

import os
import sys
import re
import json
import time
import glob
import shutil
import zipfile
import secrets
import threading
import subprocess
import urllib.parse
import urllib.request
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# --- Bootstrap gradio tunnel ---
print("Starting Adda Blender T4 Render Studio...", flush=True)
try:
    from gradio.networking import setup_tunnel
except ImportError:
    print("Installing gradio (first run only)...", flush=True)
    subprocess.run(
        [sys.executable, "-m", "pip", "install", "-q", "--disable-pip-version-check", "gradio>=5.49.1"],
        check=False,
    )
    from gradio.networking import setup_tunnel

# --- Paths & Environment ---
IS_COLAB = os.path.isdir("/content")
BASE_DIR = "/content/adda_render_studio" if IS_COLAB else os.path.join(os.getcwd(), "adda_render_studio")
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
WORK_DIR = os.path.join(BASE_DIR, "work")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
BLENDER_ROOT = "/opt/blender-4.2.3"
BLENDER_VER = "4.2.3"
BLENDER_URL = f"https://download.blender.org/release/Blender4.2/blender-{BLENDER_VER}-linux-x64.tar.xz"
DRIVE_OUT_DIR = "/content/drive/MyDrive/Adda_Renders"

for _d in (BASE_DIR, UPLOAD_DIR, WORK_DIR, OUTPUT_DIR):
    os.makedirs(_d, exist_ok=True)

ACCESS_TOKEN = secrets.token_urlsafe(18)

def _ts() -> str:
    return datetime.now().strftime("%H:%M:%S")

def _log_rt(msg: str):
    print(f"[{_ts()}] {msg}", flush=True)

# --- GPU Detection ---
def detect_gpu() -> dict:
    info = {"available": False, "name": "CPU Only (No GPU detected)", "vram_mb": 0, "driver": ""}
    if shutil.which("nvidia-smi"):
        try:
            r = subprocess.run(
                ["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader,nounits"],
                capture_output=True, text=True, timeout=10,
            )
            if r.returncode == 0 and r.stdout.strip():
                parts = [p.strip() for p in r.stdout.strip().splitlines()[0].split(",")]
                if len(parts) >= 2:
                    info["available"] = True
                    info["name"] = parts[0]
                    info["vram_mb"] = int(float(parts[1]))
                    info["driver"] = parts[2] if len(parts) >= 3 else ""
        except Exception:
            pass
    return info

GPU_INFO = detect_gpu()
_log_rt(
    f"GPU: {GPU_INFO['name']} ({GPU_INFO['vram_mb']/1024:.1f} GB VRAM)"
    if GPU_INFO["available"]
    else "⚠ No GPU detected! In Colab go to Runtime → Change runtime type → T4 GPU for fast rendering."
)

# --- Install System Deps (ffmpeg, xvfb, GL libs) & Blender 4.2.3 ---
def _find_blender() -> str:
    for cand in (
        os.path.join(BLENDER_ROOT, "blender"),
        shutil.which("blender") or "",
    ):
        if cand and os.path.isfile(cand) and os.access(cand, os.X_OK):
            return cand
    return ""

def ensure_dependencies():
    if IS_COLAB or shutil.which("apt-get"):
        pkgs = []
        if not shutil.which("ffmpeg"):
            pkgs.append("ffmpeg")
        if not shutil.which("xvfb-run"):
            pkgs.append("xvfb")
        if not _find_blender():
            pkgs += [
                "xz-utils", "libxi6", "libxxf86vm1", "libxfixes3", "libxrender1",
                "libgl1", "libegl1", "libxkbcommon0", "libsm6", "libice6",
                "libfontconfig1", "libglib2.0-0", "curl",
            ]
        if pkgs:
            _log_rt(f"⏳ Installing system packages: {', '.join(pkgs)}...")
            subprocess.run(["apt-get", "update", "-qq"], check=False)
            subprocess.run(["apt-get", "install", "-y", "-qq"] + pkgs, check=False)
            _log_rt("✓ System packages ready.")

    bl = _find_blender()
    if not bl:
        _log_rt(f"⏳ Downloading Blender {BLENDER_VER} (one-time ~340 MB)...")
        tar_path = os.path.join(BASE_DIR, f"blender-{BLENDER_VER}.tar.xz")
        subprocess.run(["curl", "-fsSL", "-o", tar_path, BLENDER_URL], check=True)
        _log_rt("⏳ Extracting Blender...")
        os.makedirs(BLENDER_ROOT, exist_ok=True)
        subprocess.run(["tar", "-xJf", tar_path, "-C", BLENDER_ROOT, "--strip-components=1"], check=True)
        try:
            os.remove(tar_path)
        except OSError:
            pass
        bl = _find_blender()
    if bl:
        _log_rt(f"✓ Blender ready: {bl}")
    else:
        _log_rt("⚠ Blender binary could not be verified.")
    return bl

BLENDER_BIN = ensure_dependencies()

# --- Drive status / optional auto-mount ---
def is_drive_mounted() -> bool:
    return os.path.isdir("/content/drive/MyDrive")

def try_mount_drive_interactive():
    if not IS_COLAB or is_drive_mounted():
        return
    try:
        ip = None
        try:
            ip = get_ipython()  # noqa: F821
        except NameError:
            ip = None
        if ip is not None:
            from google.colab import drive
            _log_rt("⏳ Mounting Google Drive (approve popup if shown)...")
            drive.mount("/content/drive")
            if is_drive_mounted():
                os.makedirs(DRIVE_OUT_DIR, exist_ok=True)
                _log_rt(f"✓ Google Drive connected — renders will auto-save to {DRIVE_OUT_DIR}")
    except Exception as e:
        _log_rt(f"ℹ Google Drive auto-mount skipped: {e}")

# --- Render Job State ---
JOB_LOCK = threading.Lock()
RENDER_STATE = {
    "running": False,
    "phase": "idle",       # idle | preparing | rendering | encoding | done | error | stopped
    "job_id": "",
    "project_file": "",
    "output_mp4": "",
    "cur_frame": 0,
    "start_frame": 0,
    "end_frame": 0,
    "total_frames": 0,
    "rendered_count": 0,
    "percent": 0.0,
    "started_at": 0.0,
    "elapsed_s": 0.0,
    "eta_s": 0.0,
    "logs": [],
    "error": "",
    "proc": None,
    "stop_flag": False,
}

def _append_log(line: str):
    clean = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", str(line or "")).rstrip()
    if not clean:
        return
    with JOB_LOCK:
        RENDER_STATE["logs"].append(f"[{_ts()}] {clean}")
        if len(RENDER_STATE["logs"]) > 400:
            RENDER_STATE["logs"] = RENDER_STATE["logs"][-400:]

def _safe_name(name: str) -> str:
    base = os.path.basename(name or "file")
    base = re.sub(r"[^a-zA-Z0-9._ -]+", "_", base).strip(" ._")
    return base or "file"

def list_project_files():
    items = []
    for root, _, files in os.walk(UPLOAD_DIR):
        for fn in files:
            low = fn.lower()
            if low.endswith((".blend", ".py", ".zip", ".mp3", ".wav", ".m4a", ".ogg")):
                fp = os.path.join(root, fn)
                rel = os.path.relpath(fp, UPLOAD_DIR)
                try:
                    sz = os.path.getsize(fp)
                except OSError:
                    sz = 0
                kind = "blend" if low.endswith(".blend") else (
                    "script" if low.endswith(".py") else (
                        "zip" if low.endswith(".zip") else "audio"
                    )
                )
                items.append({"name": rel, "size": sz, "kind": kind})
    items.sort(key=lambda x: (x["kind"] != "blend", x["kind"] != "script", x["name"].lower()))
    return items

def list_outputs():
    items = []
    for fn in sorted(os.listdir(OUTPUT_DIR), key=lambda f: os.path.getmtime(os.path.join(OUTPUT_DIR, f)), reverse=True):
        fp = os.path.join(OUTPUT_DIR, fn)
        if not os.path.isfile(fp) or not fn.lower().endswith((".mp4", ".mov", ".mkv", ".png")):
            continue
        items.append({
            "name": fn,
            "size": os.path.getsize(fp),
            "mtime": os.path.getmtime(fp),
            "in_drive": os.path.exists(os.path.join(DRIVE_OUT_DIR, fn)) if is_drive_mounted() else False,
        })
    return items

def _build_wrapper_script(wrapper_path: str, frames_dir: str, opts: dict, is_py_scene: bool, py_scene_path: str):
    cfg = {
        "frames_dir": frames_dir,
        "engine": opts.get("engine", "CYCLES"),
        "device": opts.get("device", "GPU"),
        "width": int(opts.get("width") or 0),
        "height": int(opts.get("height") or 0),
        "fps": int(opts.get("fps") or 0),
        "start_frame": int(opts.get("start_frame")) if str(opts.get("start_frame", "")).strip() != "" else None,
        "end_frame": int(opts.get("end_frame")) if str(opts.get("end_frame", "")).strip() != "" else None,
        "step": max(1, int(opts.get("step") or 1)),
        "samples": max(1, int(opts.get("samples") or 64)),
        "denoise": bool(opts.get("denoise", True)),
        "is_py_scene": is_py_scene,
        "py_scene_path": py_scene_path,
    }
    code = f"""
import bpy, os, json, runpy

CFG = json.loads({json.dumps(json.dumps(cfg))})

if CFG["is_py_scene"] and CFG["py_scene_path"]:
    print("ADDA_META: Executing uploaded Python scene script...", flush=True)
    runpy.run_path(CFG["py_scene_path"], run_name="__main__")

scene = bpy.context.scene
os.makedirs(CFG["frames_dir"], exist_ok=True)

# Engine
req_eng = CFG["engine"]
if req_eng in ("CYCLES", "BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        scene.render.engine = req_eng
    except Exception:
        if req_eng == "BLENDER_EEVEE_NEXT":
            scene.render.engine = "BLENDER_EEVEE"

# GPU Setup for Cycles
if scene.render.engine == "CYCLES":
    scene.cycles.samples = CFG["samples"]
    try:
        scene.cycles.use_denoising = CFG["denoise"]
        if CFG["denoise"]:
            scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    if CFG["device"] == "GPU":
        try:
            prefs = bpy.context.preferences.addons["cycles"].preferences
            chosen = None
            for backend in ("OPTIX", "CUDA"):
                try:
                    prefs.compute_device_type = backend
                    prefs.get_devices()
                    gpu_devs = [d for d in prefs.devices if d.type == backend]
                    if gpu_devs:
                        for d in prefs.devices:
                            d.use = (d.type == backend)
                        chosen = backend
                        break
                except Exception:
                    continue
            if chosen:
                scene.cycles.device = "GPU"
                print(f"ADDA_META: Cycles GPU enabled ({{chosen}})", flush=True)
            else:
                scene.cycles.device = "CPU"
                print("ADDA_META: No CUDA/OPTIX device found, using CPU", flush=True)
        except Exception as e:
            scene.cycles.device = "CPU"
            print(f"ADDA_META: GPU setup note: {{e}}", flush=True)
    else:
        scene.cycles.device = "CPU"

# Resolution & FPS
if CFG["width"] > 0 and CFG["height"] > 0:
    scene.render.resolution_x = CFG["width"]
    scene.render.resolution_y = CFG["height"]
    scene.render.resolution_percentage = 100
if CFG["fps"] > 0:
    scene.render.fps = CFG["fps"]
    scene.render.fps_base = 1.0

# Frame range
if CFG["start_frame"] is not None:
    scene.frame_start = CFG["start_frame"]
if CFG["end_frame"] is not None:
    scene.frame_end = CFG["end_frame"]
scene.frame_step = CFG["step"]

# Reliable PNG frame sequence output (crash-proof -> FFmpeg encodes H.264 MP4)
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.filepath = os.path.join(CFG["frames_dir"], "frame_")
scene.render.use_file_extension = True

print(f"ADDA_META_RANGE: {{scene.frame_start}}|{{scene.frame_end}}|{{scene.frame_step}}|{{scene.render.fps}}", flush=True)
print(f"ADDA_META: Rendering {{scene.render.resolution_x}}x{{scene.render.resolution_y}} @ {{scene.render.fps}}fps with {{scene.render.engine}}", flush=True)

bpy.ops.render.render(animation=True)
print("ADDA_META: RENDER_DONE", flush=True)
"""
    with open(wrapper_path, "w", encoding="utf-8") as f:
        f.write(code)

def _run_render_job(opts: dict):
    job_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    proj_rel = opts.get("project_file", "").strip()
    audio_rel = opts.get("audio_file", "").strip()
    crf = max(14, min(32, int(opts.get("crf") or 20)))

    with JOB_LOCK:
        RENDER_STATE.update({
            "running": True,
            "phase": "preparing",
            "job_id": job_id,
            "project_file": proj_rel,
            "output_mp4": "",
            "cur_frame": 0,
            "start_frame": 0,
            "end_frame": 0,
            "total_frames": 0,
            "rendered_count": 0,
            "percent": 0.0,
            "started_at": time.time(),
            "elapsed_s": 0.0,
            "eta_s": 0.0,
            "logs": [],
            "error": "",
            "stop_flag": False,
        })

    try:
        bl = BLENDER_BIN or _find_blender()
        if not bl:
            raise RuntimeError("Blender is not installed yet.")
        if not proj_rel:
            raise RuntimeError("Please upload and select a .blend, .py, or .zip project file.")
        proj_path = os.path.normpath(os.path.join(UPLOAD_DIR, proj_rel))
        if not proj_path.startswith(os.path.normpath(UPLOAD_DIR)) or not os.path.isfile(proj_path):
            raise RuntimeError("Selected project file not found.")

        job_dir = os.path.join(WORK_DIR, job_id)
        frames_dir = os.path.join(job_dir, "frames")
        os.makedirs(frames_dir, exist_ok=True)

        # If .zip, extract and locate .blend or .py
        is_py_scene = False
        target_blend = ""
        target_py = ""
        if proj_path.lower().endswith(".zip"):
            extract_dir = os.path.join(job_dir, "extracted")
            os.makedirs(extract_dir, exist_ok=True)
            _append_log(f"Extracting {proj_rel}...")
            with zipfile.ZipFile(proj_path, "r") as zf:
                zf.extractall(extract_dir)
            blends = sorted(glob.glob(os.path.join(extract_dir, "**", "*.blend"), recursive=True))
            pys = sorted(glob.glob(os.path.join(extract_dir, "**", "*.py"), recursive=True))
            if blends:
                target_blend = blends[0]
                _append_log(f"Found .blend inside zip: {os.path.relpath(target_blend, extract_dir)}")
            elif pys:
                is_py_scene = True
                target_py = pys[0]
                _append_log(f"Found .py script inside zip: {os.path.relpath(target_py, extract_dir)}")
            else:
                raise RuntimeError("No .blend or .py file found inside the uploaded .zip archive.")
        elif proj_path.lower().endswith(".blend"):
            target_blend = proj_path
        elif proj_path.lower().endswith(".py"):
            is_py_scene = True
            target_py = proj_path
        else:
            raise RuntimeError("Unsupported file type. Upload .blend, .py, or .zip.")

        wrapper_path = os.path.join(job_dir, "adda_render_wrapper.py")
        _build_wrapper_script(wrapper_path, frames_dir, opts, is_py_scene, target_py)

        # Build command (use xvfb-run for EEVEE headless)
        use_xvfb = (opts.get("engine") in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE")) and bool(shutil.which("xvfb-run"))
        cmd = (["xvfb-run", "-a"] if use_xvfb else []) + [bl, "--background"]
        if target_blend:
            cmd.append(target_blend)
        cmd += ["--python", wrapper_path]

        _append_log(f"Starting Blender render: {os.path.basename(target_blend or target_py)}")
        with JOB_LOCK:
            RENDER_STATE["phase"] = "rendering"

        proc = subprocess.Popen(
            cmd,
            cwd=os.path.dirname(target_blend or target_py),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
        with JOB_LOCK:
            RENDER_STATE["proc"] = proc

        fps_used = int(opts.get("fps") or 24)
        for ln in iter(proc.stdout.readline, ""):
            if RENDER_STATE["stop_flag"]:
                try:
                    proc.kill()
                except Exception:
                    pass
                break
            clean = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", ln).strip()
            if not clean:
                continue
            if clean.startswith("ADDA_META_RANGE:"):
                try:
                    fs, fe, fst, ffps = [int(float(x)) for x in clean.split(":", 1)[1].strip().split("|")]
                    total = max(1, ((fe - fs) // max(1, fst)) + 1)
                    fps_used = max(1, ffps)
                    with JOB_LOCK:
                        RENDER_STATE.update({
                            "start_frame": fs,
                            "end_frame": fe,
                            "total_frames": total,
                        })
                    _append_log(f"Frame range: {fs} → {fe} (step {fst}) · {total} frames @ {fps_used} fps")
                except Exception:
                    pass
                continue
            if clean.startswith("ADDA_META:"):
                _append_log(clean.split(":", 1)[1].strip())
                continue
            # Track frame completion
            m_saved = re.search(r"Saved:\s*'.*?frame_(\d+)\.png'", clean)
            if m_saved:
                fr_num = int(m_saved.group(1))
                with JOB_LOCK:
                    RENDER_STATE["cur_frame"] = fr_num
                    RENDER_STATE["rendered_count"] += 1
                    tot = max(1, RENDER_STATE["total_frames"])
                    pct = min(99.0, (RENDER_STATE["rendered_count"] / tot) * 100.0)
                    el = time.time() - RENDER_STATE["started_at"]
                    per_f = el / max(1, RENDER_STATE["rendered_count"])
                    eta = max(0.0, per_f * (tot - RENDER_STATE["rendered_count"]))
                    RENDER_STATE.update({
                        "percent": round(pct, 1),
                        "elapsed_s": round(el, 1),
                        "eta_s": round(eta, 1),
                    })
                _append_log(f"✓ Saved frame {fr_num} ({RENDER_STATE['rendered_count']}/{RENDER_STATE['total_frames']})")
                continue
            # Keep logs concise (skip noisy per-sample lines)
            if "Fra:" in clean and "Sample" in clean:
                if "Path Tracing Tile" in clean or "Rendering" in clean:
                    continue
                if not re.search(r"Sample\s+(\d+)/\1\b", clean):
                    continue
            _append_log(clean)

        proc.stdout.close()
        proc.wait(timeout=15)

        frames = sorted(glob.glob(os.path.join(frames_dir, "frame_*.png")))
        if not frames:
            if RENDER_STATE["stop_flag"]:
                with JOB_LOCK:
                    RENDER_STATE["phase"] = "stopped"
                _append_log("Render cancelled before any frame was saved.")
                return
            raise RuntimeError("No frames were rendered. Check the console log above for Blender errors.")

        # Encode rendered PNG sequence to universal H.264 MP4
        with JOB_LOCK:
            RENDER_STATE["phase"] = "encoding"
        _append_log(f"Encoding {len(frames)} frames into H.264 MP4 (CRF {crf})...")

        stem = _safe_name(os.path.splitext(os.path.basename(target_blend or target_py))[0])
        out_name = f"{stem}_{job_id}.mp4"
        out_path = os.path.join(OUTPUT_DIR, out_name)

        # Support arbitrary start frame numbers via concat list (100% reliable even with step > 1!)
        concat_txt = os.path.join(job_dir, "frames_list.txt")
        frame_dur = 1.0 / max(1, fps_used)
        with open(concat_txt, "w", encoding="utf-8") as cf:
            for fp in frames:
                cf.write(f"file '{fp}'\n")
                cf.write(f"duration {frame_dur:.6f}\n")
            cf.write(f"file '{frames[-1]}'\n")

        ff_cmd = [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_txt,
        ]
        if audio_rel:
            audio_path = os.path.normpath(os.path.join(UPLOAD_DIR, audio_rel))
            if audio_path.startswith(os.path.normpath(UPLOAD_DIR)) and os.path.isfile(audio_path):
                ff_cmd += ["-i", audio_path, "-c:a", "aac", "-b:a", "192k", "-shortest"]
                _append_log(f"Mixing audio track: {audio_rel}")

        ff_cmd += [
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", str(crf),
            "-pix_fmt", "yuv420p",
            "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2",
            "-movflags", "+faststart",
            out_path,
        ]
        fr = subprocess.run(ff_cmd, capture_output=True, text=True)
        if fr.returncode != 0 or not os.path.isfile(out_path):
            raise RuntimeError(f"FFmpeg encode failed: {(fr.stderr or fr.stdout)[-400:]}")

        sz_mb = os.path.getsize(out_path) / (1024 * 1024)
        _append_log(f"✓ MP4 ready: {out_name} ({sz_mb:.2f} MB)")

        # Auto-backup to Google Drive if mounted
        if is_drive_mounted():
            try:
                os.makedirs(DRIVE_OUT_DIR, exist_ok=True)
                shutil.copy2(out_path, os.path.join(DRIVE_OUT_DIR, out_name))
                _append_log(f"✓ Auto-saved to Google Drive: Adda_Renders/{out_name}")
            except Exception as de:
                _append_log(f"⚠ Drive copy note: {de}")

        with JOB_LOCK:
            RENDER_STATE.update({
                "phase": "stopped" if RENDER_STATE["stop_flag"] else "done",
                "output_mp4": out_name,
                "percent": 100.0,
                "elapsed_s": round(time.time() - RENDER_STATE["started_at"], 1),
                "eta_s": 0.0,
            })
    except Exception as e:
        _append_log(f"❌ Error: {e}")
        with JOB_LOCK:
            RENDER_STATE.update({
                "phase": "error",
                "error": str(e),
            })
    finally:
        with JOB_LOCK:
            RENDER_STATE["running"] = False
            RENDER_STATE["proc"] = None

# --- Responsive Web GUI (Cream default + OLED Dark toggle) ---
HTML_PAGE = r"""<!doctype html>
<html lang="en" data-theme="cream">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Adda Blender T4 Render Studio</title>
<style>
:root[data-theme="cream"]{
  --bg:#faf7f0;--card:#ffffff;--border:#e6dfd1;--text:#1f1d1a;--muted:#6e685c;
  --accent:#35694e;--accent-2:#28523c;--accent-bg:#e7f3ec;--warn-bg:#fff5dc;--warn-fg:#7a5400;
  --err-bg:#fdecea;--err-fg:#9c2419;--code-bg:#1a1d22;--code-fg:#dce1ea;--chip:#f2ece0;
}
:root[data-theme="dark"]{
  --bg:#0e0f12;--card:#16181e;--border:#2b2f3a;--text:#ececf1;--muted:#9aa0ad;
  --accent:#3b82f6;--accent-2:#2563eb;--accent-bg:rgba(59,130,246,.14);--warn-bg:rgba(245,158,11,.12);--warn-fg:#fcd34d;
  --err-bg:rgba(239,68,68,.14);--err-fg:#fca5a5;--code-bg:#0a0b0f;--code-fg:#d6dae3;--chip:#20242e;
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;line-height:1.45}
.wrap{max-width:960px;margin:0 auto;padding:18px 16px 60px}
header{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:16px;flex-wrap:wrap}
h1{font-size:21px;margin:0;letter-spacing:-.02em}
.sub{color:var(--muted);font-size:13px;margin-top:2px}
.card{background:var(--card);border:1px solid var(--border);border-radius:16px;padding:18px;margin-bottom:14px;box-shadow:0 2px 10px rgba(0,0,0,.03)}
.card h2{font-size:15px;margin:0 0 12px;display:flex;align-items:center;justify-content:space-between}
.badges{display:flex;flex-wrap:wrap;gap:8px}
.badge{background:var(--chip);border:1px solid var(--border);border-radius:999px;padding:5px 11px;font-size:12px;font-weight:500}
.badge.ok{background:var(--accent-bg);color:var(--accent);border-color:transparent}
.badge.warn{background:var(--warn-bg);color:var(--warn-fg);border-color:transparent}
.drop{border:2px dashed var(--border);border-radius:14px;padding:24px 16px;text-align:center;cursor:pointer;transition:.15s;background:var(--bg)}
.drop:hover,.drop.drag{border-color:var(--accent);background:var(--accent-bg)}
.drop strong{display:block;font-size:14.5px;margin-bottom:4px}
.drop span{font-size:12.5px;color:var(--muted)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(175px,1fr));gap:10px}
label{display:block;font-size:12px;color:var(--muted);font-weight:600;margin-bottom:4px}
select,input[type=number],input[type=text]{width:100%;padding:9px 10px;border-radius:10px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:13.5px}
.chk{display:flex;align-items:center;gap:8px;font-size:13px;padding-top:20px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;padding:11px 16px;border-radius:11px;border:none;background:var(--accent);color:#fff;font-weight:600;font-size:14px;cursor:pointer;text-decoration:none}
.btn:hover{background:var(--accent-2)}
.btn:disabled{opacity:.55;cursor:not-allowed}
.btn2{display:inline-flex;align-items:center;justify-content:center;gap:6px;padding:9px 13px;border-radius:10px;border:1px solid var(--border);background:var(--chip);color:var(--text);font-weight:500;font-size:13px;cursor:pointer;text-decoration:none}
.btn-danger{background:#c62828;color:#fff;border:none}
.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
.flist{margin-top:10px;display:flex;flex-direction:column;gap:6px}
.fitem{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:8px 11px;border-radius:10px;border:1px solid var(--border);background:var(--bg);font-size:13px}
.bar{height:12px;background:var(--chip);border-radius:999px;overflow:hidden;margin:10px 0 8px}
.fill{height:100%;width:0%;background:var(--accent);transition:width .35s}
pre{background:var(--code-bg);color:var(--code-fg);padding:12px;border-radius:12px;font-size:11.5px;max-height:240px;overflow:auto;white-space:pre-wrap;word-break:break-word;margin:10px 0 0}
video{width:100%;max-height:460px;border-radius:12px;background:#000;margin-top:10px}
.toast{position:fixed;bottom:18px;left:50%;transform:translateX(-50%);background:#1f1d1a;color:#fff;padding:9px 16px;border-radius:999px;font-size:13px;display:none;z-index:99}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>🎬 Adda Blender T4 Render Studio</h1>
      <div class="sub">Upload your <b>.blend</b>, <b>.py</b>, or <b>.zip</b> project &amp; render H.264 MP4 on Colab T4 GPU</div>
    </div>
    <button class="btn2" id="themeBtn" onclick="toggleTheme()">🌙 Dark</button>
  </header>

  <div class="card">
    <div class="badges" id="sysBadges">
      <span class="badge">Checking GPU &amp; Blender...</span>
    </div>
  </div>

  <div class="card">
    <h2>1. Upload Project Files</h2>
    <div class="drop" id="dropZone" onclick="document.getElementById('fileInp').click()">
      <strong>Tap to Upload or Drag &amp; Drop</strong>
      <span>Supports <b>.blend</b>, <b>.py</b> (Blender script), <b>.zip</b> (with textures), and optional <b>.mp3/.wav</b> audio</span>
      <input type="file" id="fileInp" multiple hidden accept=".blend,.py,.zip,.mp3,.wav,.m4a,.ogg">
    </div>
    <div id="uploadMsg" style="font-size:12.5px;color:var(--muted);margin-top:8px"></div>
    <div class="flist" id="fileList"></div>
  </div>

  <div class="card">
    <h2>2. Render Settings</h2>
    <div class="grid">
      <div style="grid-column:span 2">
        <label>Project File (.blend / .py / .zip)</label>
        <select id="projSel"></select>
      </div>
      <div>
        <label>Optional Audio Track</label>
        <select id="audioSel"><option value="">None</option></select>
      </div>
      <div>
        <label>Render Engine</label>
        <select id="engSel">
          <option value="CYCLES">Cycles (T4 GPU — Best Quality)</option>
          <option value="BLENDER_EEVEE_NEXT">EEVEE Next (Fastest)</option>
        </select>
      </div>
      <div>
        <label>Compute Device</label>
        <select id="devSel">
          <option value="GPU">GPU (Auto OptiX / CUDA)</option>
          <option value="CPU">CPU Fallback</option>
        </select>
      </div>
      <div>
        <label>Resolution Preset</label>
        <select id="resPreset" onchange="applyResPreset()">
          <option value="1920x1080">1080p Full HD (1920×1080)</option>
          <option value="1280x720">720p HD (1280×720)</option>
          <option value="1080x1920">Vertical 9:16 (1080×1920)</option>
          <option value="1080x1080">Square 1:1 (1080×1080)</option>
          <option value="3840x2160">4K UHD (3840×2160)</option>
          <option value="0x0">Use File Default</option>
        </select>
      </div>
      <div>
        <label>Width × Height (px)</label>
        <div class="row" style="gap:6px;flex-wrap:nowrap">
          <input type="number" id="wInp" value="1920" min="0" max="7680">
          <input type="number" id="hInp" value="1080" min="0" max="4320">
        </div>
      </div>
      <div>
        <label>FPS</label>
        <select id="fpsSel">
          <option value="24">24 fps (Cinematic)</option>
          <option value="30" selected>30 fps (Standard)</option>
          <option value="60">60 fps (Smooth)</option>
          <option value="0">Use File Default</option>
        </select>
      </div>
      <div>
        <label>Cycles Samples</label>
        <select id="sampSel">
          <option value="16">16 (Fast Preview)</option>
          <option value="32">32 (Draft)</option>
          <option value="64" selected>64 (Balanced)</option>
          <option value="128">128 (High)</option>
          <option value="256">256 (Ultra)</option>
        </select>
      </div>
      <div>
        <label>Start Frame (blank = file)</label>
        <input type="number" id="fStart" placeholder="Auto">
      </div>
      <div>
        <label>End Frame (blank = file)</label>
        <input type="number" id="fEnd" placeholder="Auto">
      </div>
      <div>
        <label>Frame Step</label>
        <input type="number" id="fStep" value="1" min="1">
      </div>
      <div>
        <label>MP4 Quality (CRF 16=Best, 28=Small)</label>
        <input type="number" id="crfInp" value="20" min="14" max="32">
      </div>
      <div class="chk">
        <input type="checkbox" id="denoiseChk" checked>
        <span>OpenImageDenoise (cleaner GPU frames)</span>
      </div>
    </div>
    <div class="row" style="margin-top:16px">
      <button class="btn" id="renderBtn" onclick="startRender()">▶ Start Render &amp; Export MP4</button>
      <button class="btn btn-danger" id="stopBtn" onclick="stopRender()" style="display:none">■ Stop Render</button>
    </div>
  </div>

  <div class="card">
    <h2>3. Live Render Progress <span id="phaseLbl" style="font-size:12px;color:var(--muted)">Idle</span></h2>
    <div class="bar"><div class="fill" id="progFill"></div></div>
    <div class="row" style="justify-content:space-between;font-size:13px">
      <span id="progStats">0% · Waiting to start</span>
      <span id="timeStats" style="color:var(--muted)">Elapsed: 0s</span>
    </div>
    <pre id="logBox">Ready. Upload a .blend, .py, or .zip project file above.</pre>
  </div>

  <div class="card">
    <h2>4. Rendered MP4 Outputs <button class="btn2" onclick="loadOutputs()">↻ Refresh</button></h2>
    <div id="outList" style="color:var(--muted);font-size:13px">No renders yet.</div>
  </div>
</div>
<div class="toast" id="toast"></div>

<script>
const K = new URLSearchParams(location.search).get('k') || '';
function qk(u){ return u + (u.includes('?') ? '&' : '?') + 'k=' + encodeURIComponent(K); }
function toast(m){ const t=document.getElementById('toast'); t.textContent=m; t.style.display='block'; setTimeout(()=>t.style.display='none',2800); }
function fmtBytes(b){
  if (b < 1024) return b + ' B';
  if (b < 1048576) return (b/1024).toFixed(1) + ' KB';
  if (b < 1073741824) return (b/1048576).toFixed(2) + ' MB';
  return (b/1073741824).toFixed(2) + ' GB';
}
function fmtSec(s){
  s = Math.max(0, Math.round(s||0));
  const m = Math.floor(s/60), r = s%60;
  return m ? `${m}m ${r}s` : `${r}s`;
}
function toggleTheme(){
  const cur = document.documentElement.dataset.theme;
  const nxt = cur === 'cream' ? 'dark' : 'cream';
  document.documentElement.dataset.theme = nxt;
  document.getElementById('themeBtn').textContent = nxt === 'cream' ? '🌙 Dark' : '☀️ Cream';
  try { localStorage.setItem('adda_r3_theme', nxt); } catch {}
}
try {
  const saved = localStorage.getItem('adda_r3_theme');
  if (saved) {
    document.documentElement.dataset.theme = saved;
    document.getElementById('themeBtn').textContent = saved === 'cream' ? '🌙 Dark' : '☀️ Cream';
  }
} catch {}

function applyResPreset(){
  const v = document.getElementById('resPreset').value;
  const [w,h] = v.split('x');
  document.getElementById('wInp').value = w;
  document.getElementById('hInp').value = h;
}

const dz = document.getElementById('dropZone');
dz.addEventListener('dragover', e => { e.preventDefault(); dz.classList.add('drag'); });
dz.addEventListener('dragleave', () => dz.classList.remove('drag'));
dz.addEventListener('drop', e => { e.preventDefault(); dz.classList.remove('drag'); uploadFiles(e.dataTransfer.files); });
document.getElementById('fileInp').addEventListener('change', e => uploadFiles(e.target.files));

async function uploadFiles(files){
  if (!files || !files.length) return;
  const msg = document.getElementById('uploadMsg');
  for (const f of files){
    msg.textContent = `Uploading ${f.name} (${fmtBytes(f.size)})...`;
    try {
      const r = await fetch(qk('/upload?name=' + encodeURIComponent(f.name)), { method:'POST', body: f });
      const d = await r.json();
      if (!d.ok) throw new Error(d.error || 'Upload failed');
      toast(`Uploaded ${d.name}`);
    } catch (e) {
      msg.textContent = `Upload failed: ${e.message}`;
      return;
    }
  }
  msg.textContent = 'Upload complete ✓';
  loadFiles();
}

async function loadInfo(){
  const r = await fetch(qk('/sys_info'));
  const d = await r.json();
  const box = document.getElementById('sysBadges');
  const gpuCls = d.gpu.available ? 'ok' : 'warn';
  const drvCls = d.drive_mounted ? 'ok' : '';
  box.innerHTML = `
    <span class="badge ${gpuCls}">${d.gpu.available ? '✓ ' : '⚠ '}${d.gpu.name}${d.gpu.vram_mb ? ' (' + (d.gpu.vram_mb/1024).toFixed(1) + ' GB)' : ''}</span>
    <span class="badge ${d.blender_ready ? 'ok' : 'warn'}">${d.blender_ready ? '✓ Blender 4.2.3' : '⚠ Blender missing'}</span>
    <span class="badge ${drvCls}">${d.drive_mounted ? '✓ Drive Auto-Save ON' : 'Drive Not Mounted'}</span>
  `;
}

async function loadFiles(){
  const r = await fetch(qk('/files'));
  const d = await r.json();
  const files = d.files || [];
  const fl = document.getElementById('fileList');
  const ps = document.getElementById('projSel');
  const as = document.getElementById('audioSel');
  const prevP = ps.value, prevA = as.value;
  fl.innerHTML = '';
  ps.innerHTML = '';
  as.innerHTML = '<option value="">None</option>';
  const projs = files.filter(x => x.kind !== 'audio');
  const auds = files.filter(x => x.kind === 'audio');
  projs.forEach(x => {
    const o = document.createElement('option'); o.value = x.name; o.textContent = `${x.name} (${fmtBytes(x.size)})`; ps.appendChild(o);
  });
  auds.forEach(x => {
    const o = document.createElement('option'); o.value = x.name; o.textContent = `${x.name} (${fmtBytes(x.size)})`; as.appendChild(o);
  });
  if (prevP && projs.some(x => x.name === prevP)) ps.value = prevP;
  if (prevA && auds.some(x => x.name === prevA)) as.value = prevA;
  if (!files.length){
    fl.innerHTML = '<div style="font-size:12.5px;color:var(--muted);padding:4px 2px">No project files uploaded yet.</div>';
    return;
  }
  files.forEach(x => {
    const row = document.createElement('div'); row.className = 'fitem';
    row.innerHTML = `<span><b>[${x.kind.toUpperCase()}]</b> ${x.name} <span style="color:var(--muted)">(${fmtBytes(x.size)})</span></span>`;
    const del = document.createElement('button'); del.className='btn2'; del.textContent='Delete';
    del.onclick = async () => {
      await fetch(qk('/delete_upload?name=' + encodeURIComponent(x.name)), {method:'POST'});
      loadFiles();
    };
    row.appendChild(del);
    fl.appendChild(row);
  });
}

async function startRender(){
  const proj = document.getElementById('projSel').value;
  if (!proj) { toast('Upload a .blend, .py, or .zip file first.'); return; }
  const payload = {
    project_file: proj,
    audio_file: document.getElementById('audioSel').value,
    engine: document.getElementById('engSel').value,
    device: document.getElementById('devSel').value,
    width: Number(document.getElementById('wInp').value || 0),
    height: Number(document.getElementById('hInp').value || 0),
    fps: Number(document.getElementById('fpsSel').value || 30),
    samples: Number(document.getElementById('sampSel').value || 64),
    start_frame: document.getElementById('fStart').value.trim(),
    end_frame: document.getElementById('fEnd').value.trim(),
    step: Number(document.getElementById('fStep').value || 1),
    crf: Number(document.getElementById('crfInp').value || 20),
    denoise: document.getElementById('denoiseChk').checked,
  };
  const r = await fetch(qk('/render_start'), {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload)});
  const d = await r.json();
  if (!d.ok) { toast(d.error || 'Could not start render'); return; }
  toast('Render started!');
  pollStatus();
}

async function stopRender(){
  await fetch(qk('/render_stop'), {method:'POST'});
  toast('Stopping render...');
}

let lastPhase = '';
async function pollStatus(){
  try {
    const r = await fetch(qk('/status'), {cache:'no-store'});
    const d = await r.json();
    document.getElementById('phaseLbl').textContent = d.phase.toUpperCase();
    document.getElementById('progFill').style.width = (d.percent || 0) + '%';
    document.getElementById('renderBtn').disabled = !!d.running;
    document.getElementById('stopBtn').style.display = d.running ? 'inline-flex' : 'none';
    if (d.total_frames > 0){
      document.getElementById('progStats').textContent = `${d.percent}% · Frame ${d.rendered_count}/${d.total_frames}`;
    } else if (d.running){
      document.getElementById('progStats').textContent = `${d.phase}...`;
    } else if (d.phase === 'done'){
      document.getElementById('progStats').textContent = `100% · Finished: ${d.output_mp4}`;
    } else if (d.phase === 'error'){
      document.getElementById('progStats').textContent = `Error: ${d.error}`;
    } else {
      document.getElementById('progStats').textContent = '0% · Waiting to start';
    }
    const eta = d.running && d.eta_s > 0 ? ` · ETA: ${fmtSec(d.eta_s)}` : '';
    document.getElementById('timeStats').textContent = `Elapsed: ${fmtSec(d.elapsed_s)}${eta}`;
    const lb = document.getElementById('logBox');
    if (d.logs && d.logs.length){
      lb.textContent = d.logs.join('\n');
      lb.scrollTop = lb.scrollHeight;
    }
    if (lastPhase !== d.phase && (d.phase === 'done' || d.phase === 'error' || d.phase === 'stopped')){
      loadOutputs();
      if (d.phase === 'done') toast('MP4 Render Complete ✓');
    }
    lastPhase = d.phase;
  } catch {}
}

async function loadOutputs(){
  const r = await fetch(qk('/outputs'));
  const d = await r.json();
  const items = d.outputs || [];
  const box = document.getElementById('outList');
  if (!items.length){
    box.innerHTML = '<div style="color:var(--muted);font-size:13px">No renders yet.</div>';
    return;
  }
  box.innerHTML = '';
  items.forEach(it => {
    const card = document.createElement('div');
    card.style.cssText = 'border:1px solid var(--border);border-radius:12px;padding:12px;margin-bottom:10px;background:var(--bg)';
    const src = qk('/download?name=' + encodeURIComponent(it.name));
    card.innerHTML = `
      <div class="row" style="justify-content:space-between">
        <div><b>${it.name}</b> <span style="color:var(--muted);font-size:12px">(${fmtBytes(it.size)})${it.in_drive ? ' · Saved in Drive ✓' : ''}</span></div>
        <div class="row" style="gap:6px">
          <a class="btn" style="padding:7px 12px;font-size:12.5px" href="${src}&dl=1" download="${it.name}">↓ Download MP4</a>
          <button class="btn2" style="padding:7px 10px;font-size:12.5px" onclick="delOut('${encodeURIComponent(it.name)}')">Delete</button>
        </div>
      </div>
      ${it.name.toLowerCase().endsWith('.mp4') ? `<video controls preload="metadata" src="${src}"></video>` : ''}
    `;
    box.appendChild(card);
  });
}

async function delOut(enc){
  await fetch(qk('/delete_output?name=' + enc), {method:'POST'});
  loadOutputs();
}

loadInfo();
loadFiles();
loadOutputs();
pollStatus();
setInterval(pollStatus, 1800);
setInterval(loadInfo, 10000);
</script>
</body></html>
"""

class RenderHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return

    def _authed(self, qs_dict):
        tok = (qs_dict.get("k") or [""])[0]
        if tok == ACCESS_TOKEN:
            return True
        cookie = self.headers.get("Cookie", "")
        return f"adda_r3={ACCESS_TOKEN}" in cookie

    def _reply(self, body, ctype="application/json; charset=utf-8", status=200, extra_headers=None):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        for hk, hv in (extra_headers or []):
            self.send_header(hk, hv)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)

        if path == "/health":
            self._reply(json.dumps({"ok": True}))
            return
        if not self._authed(qs):
            self._reply("Unauthorized — open the link printed in your Colab cell.", "text/plain; charset=utf-8", 403)
            return

        if path == "/":
            tok = (qs.get("k") or [""])[0]
            hdrs = [("Set-Cookie", f"adda_r3={ACCESS_TOKEN}; Path=/; Max-Age=2592000; SameSite=Lax")] if tok else None
            self._reply(HTML_PAGE, "text/html; charset=utf-8", 200, hdrs)
        elif path == "/sys_info":
            self._reply(json.dumps({
                "gpu": GPU_INFO,
                "blender_ready": bool(BLENDER_BIN or _find_blender()),
                "drive_mounted": is_drive_mounted(),
            }))
        elif path == "/files":
            self._reply(json.dumps({"files": list_project_files()}))
        elif path == "/outputs":
            self._reply(json.dumps({"outputs": list_outputs()}))
        elif path == "/status":
            with JOB_LOCK:
                snap = {k: v for k, v in RENDER_STATE.items() if k != "proc"}
                if snap["running"] and snap["started_at"]:
                    snap["elapsed_s"] = round(time.time() - snap["started_at"], 1)
            self._reply(json.dumps(snap))
        elif path == "/download":
            name = os.path.basename((qs.get("name") or [""])[0])
            fp = os.path.normpath(os.path.join(OUTPUT_DIR, name))
            if not fp.startswith(os.path.normpath(OUTPUT_DIR)) or not os.path.isfile(fp):
                self._reply("Not found", "text/plain", 404)
                return
            sz = os.path.getsize(fp)
            dl = (qs.get("dl") or [""])[0] == "1"
            ctype = "video/mp4" if fp.lower().endswith(".mp4") else "application/octet-stream"
            # Range support for mobile/Chrome video scrubbing
            rng = self.headers.get("Range")
            if rng and not dl and rng.startswith("bytes="):
                try:
                    s_part, e_part = rng.split("=", 1)[1].split("-", 1)
                    start = int(s_part) if s_part else 0
                    end = int(e_part) if e_part else sz - 1
                    end = min(end, sz - 1)
                    length = max(0, end - start + 1)
                    self.send_response(206)
                    self.send_header("Content-Type", ctype)
                    self.send_header("Accept-Ranges", "bytes")
                    self.send_header("Content-Range", f"bytes {start}-{end}/{sz}")
                    self.send_header("Content-Length", str(length))
                    self.end_headers()
                    with open(fp, "rb") as f:
                        f.seek(start)
                        rem = length
                        while rem > 0:
                            chunk = f.read(min(65536, rem))
                            if not chunk:
                                break
                            self.wfile.write(chunk)
                            rem -= len(chunk)
                    return
                except Exception:
                    pass
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(sz))
            if dl:
                self.send_header("Content-Disposition", f'attachment; filename="{name}"')
            self.end_headers()
            with open(fp, "rb") as f:
                while True:
                    chunk = f.read(65536)
                    if not chunk:
                        break
                    self.wfile.write(chunk)
        else:
            self._reply("Not found", "text/plain", 404)

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)
        if not self._authed(qs):
            self._reply(json.dumps({"ok": False, "error": "Unauthorized"}), status=403)
            return

        if path == "/upload":
            raw_name = (qs.get("name") or ["upload.blend"])[0]
            fname = _safe_name(raw_name)
            dest = os.path.join(UPLOAD_DIR, fname)
            cl = int(self.headers.get("Content-Length") or 0)
            try:
                rem = cl
                with open(dest, "wb") as f:
                    while rem > 0:
                        chunk = self.rfile.read(min(1024 * 1024, rem))
                        if not chunk:
                            break
                        f.write(chunk)
                        rem -= len(chunk)
                self._reply(json.dumps({"ok": True, "name": fname, "size": os.path.getsize(dest)}))
            except Exception as e:
                self._reply(json.dumps({"ok": False, "error": str(e)}), status=500)
            return

        if path == "/render_start":
            cl = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(cl) if cl > 0 else b"{}"
            try:
                opts = json.loads(raw.decode("utf-8"))
            except Exception:
                opts = {}
            with JOB_LOCK:
                if RENDER_STATE["running"]:
                    self._reply(json.dumps({"ok": False, "error": "A render is already running."}))
                    return
            threading.Thread(target=_run_render_job, args=(opts,), daemon=True).start()
            self._reply(json.dumps({"ok": True}))
            return

        if path == "/render_stop":
            with JOB_LOCK:
                RENDER_STATE["stop_flag"] = True
                p = RENDER_STATE.get("proc")
            if p is not None:
                try:
                    p.kill()
                except Exception:
                    pass
            self._reply(json.dumps({"ok": True}))
            return

        if path == "/delete_upload":
            name = os.path.basename((qs.get("name") or [""])[0])
            fp = os.path.normpath(os.path.join(UPLOAD_DIR, name))
            if fp.startswith(os.path.normpath(UPLOAD_DIR)) and os.path.isfile(fp):
                os.remove(fp)
            self._reply(json.dumps({"ok": True}))
            return

        if path == "/delete_output":
            name = os.path.basename((qs.get("name") or [""])[0])
            fp = os.path.normpath(os.path.join(OUTPUT_DIR, name))
            if fp.startswith(os.path.normpath(OUTPUT_DIR)) and os.path.isfile(fp):
                os.remove(fp)
            self._reply(json.dumps({"ok": True}))
            return

        self._reply(json.dumps({"ok": False, "error": "Unknown route"}), status=404)

# --- Start Server, Optional Drive Mount, and Tunnel ---
try_mount_drive_interactive()
server = ThreadingHTTPServer(("127.0.0.1", 0), RenderHandler)
threading.Thread(target=server.serve_forever, daemon=True).start()
_log_rt(f"✓ Local render server listening on 127.0.0.1:{server.server_port}")
_log_rt("⏳ Opening public Gradio tunnel...")
public_url = None
for _try in range(1, 4):
    try:
        public_url = setup_tunnel("127.0.0.1", server.server_port, secrets.token_urlsafe(32), None, None)
        if public_url:
            break
    except Exception as _te:
        _log_rt(f"⚠ Tunnel attempt {_try}/3 failed: {_te}")
        time.sleep(2.5)
if not public_url:
    raise RuntimeError("Failed to open Gradio tunnel after 3 attempts.")

gui_url = f"{public_url.rstrip('/')}/?k={ACCESS_TOKEN}"
print("=" * 68, flush=True)
print(f"  Adda Blender T4 Render Studio:\n     {gui_url}", flush=True)
print(f"  GPU: {GPU_INFO['name']} | Drive Auto-Save: {'ON ✓' if is_drive_mounted() else 'OFF'}", flush=True)
print("=" * 68, flush=True)

try:
    while True:
        time.sleep(60)
        try:
            urllib.request.urlopen(f"{public_url.rstrip('/')}/health", timeout=20).read()
        except Exception:
            try:
                public_url = setup_tunnel("127.0.0.1", server.server_port, secrets.token_urlsafe(32), None, None)
                print("Tunnel restarted:", f"{public_url.rstrip('/')}/?k={ACCESS_TOKEN}", flush=True)
            except Exception as _e:
                print("Tunnel retry failed:", _e, flush=True)
finally:
    server.shutdown()