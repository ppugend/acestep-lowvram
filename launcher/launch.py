"""Start the ACE-Step GUI with the float16 fix and the defaults from settings.ini.

Extra command line arguments are passed on to ACE-Step and win over settings.ini.
"""
import configparser
import os
import socket
import sys
import threading
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fp16_fix


def read_settings():
    ini = configparser.ConfigParser()
    ini.read(ROOT / "settings.ini", encoding="utf-8-sig")
    get = lambda s, k, d: ini.get(s, k, fallback=d).strip()
    return {
        "vocal_language": get("gui", "vocal_language", "auto"), "duration": get("gui", "duration", "auto"),
        "batch_size": get("gui", "batch_size", "1"), "audio_format": get("gui", "audio_format", "mp3"),
        "ui_language": get("gui", "ui_language", "en"), "load": get("service", "load_models_at_start", "yes"),
        "planner": get("service", "lyric_planner", "auto"), "compile": get("service", "compile", "auto"),
        "open_browser": get("service", "open_browser", "yes"), "port": get("service", "port", "7860"),
    }


def yes(value):
    return value.lower() in ("yes", "true", "1", "on")


def build_args(cfg, gpu):
    """ACE-Step command line for these settings on this graphics card."""
    args = ["--port", cfg["port"], "--language", cfg["ui_language"], "--batch_size", cfg["batch_size"]]
    if yes(cfg["load"]):
        args += ["--init_service", "true", "--config_path", "acestep-v15-turbo"]
        planner = cfg["planner"].lower()
        use = gpu.init_lm_default if planner == "auto" else planner != "off"
        args += ["--init_llm", "true" if use else "false"]
        if use:
            model = gpu.recommended_lm_model if planner == "auto" else f"acestep-5Hz-lm-{cfg['planner'].upper()}"
            if model:
                args += ["--lm_model_path", model]
        compile_model = gpu.compile_model_default if cfg["compile"].lower() == "auto" else yes(cfg["compile"])
        os.environ["ACESTEP_COMPILE_MODEL"] = "1" if compile_model else "0"
    return args


def apply_gui_defaults(demo, cfg):
    """Preset the fields that ACE-Step has no command line option for. Returns the fields that were set."""
    from acestep.ui.gradio.i18n import t
    wanted = {"generation.audio_format_label": cfg["audio_format"].lower()}
    if cfg["vocal_language"].lower() != "auto":
        wanted["generation.vocal_language_label"] = wanted["generation.simple_vocal_language_label"] = cfg["vocal_language"].lower()
        wanted["generation.vocal_lang_auto_label"] = False
    if cfg["duration"].lower() != "auto":
        wanted["generation.duration_label"] = float(cfg["duration"])
        wanted["generation.duration_auto_label"] = False
    kinds = {"vocal_lang_auto_label": "checkbox", "duration_auto_label": "checkbox", "duration_label": "number"}
    done = []
    for key, value in wanted.items():
        kind = kinds.get(key.split(".")[1], "dropdown")
        found = [b for b in demo.blocks.values() if b.get_block_name() == kind and getattr(b, "label", None) == t(key)]
        for block in found:
            block.value = value
            if kind != "checkbox":
                block.interactive = True
        if found:
            done.append(key)
        else:
            print(f"[settings] WARNING: could not preset {key}; set it in the GUI.", flush=True)
    return done


def open_browser_when_ready(port):
    def wait():
        while True:
            with socket.socket() as s:
                s.settimeout(1)
                if s.connect_ex(("127.0.0.1", port)) == 0:
                    break
            time.sleep(1)
        webbrowser.open(f"http://127.0.0.1:{port}")
    threading.Thread(target=wait, daemon=True).start()


def main():
    cfg = read_settings()
    with socket.socket() as s:
        s.settimeout(1)
        if s.connect_ex(("127.0.0.1", int(cfg["port"]))) == 0:
            print(f"Port {cfg['port']} is in use: is the GUI already running? Close it, or change port in settings.ini.")
            return 1
    os.chdir(ROOT / "ACE-Step-1.5")  # ACE-Step looks for its models from the current folder
    fp16_fix.install()
    from acestep import acestep_v15_pipeline as app
    from acestep.gpu_config import get_global_gpu_config
    create = app.create_demo

    def create_demo(*args, **kwargs):
        demo = create(*args, **kwargs)
        print("[settings] preset:", ", ".join(apply_gui_defaults(demo, cfg)), flush=True)
        return demo

    app.create_demo = create_demo
    sys.argv = ["acestep", *build_args(cfg, get_global_gpu_config()), *sys.argv[1:]]
    print("[settings] starting:", " ".join(sys.argv), flush=True)
    if yes(cfg["open_browser"]):
        open_browser_when_ready(int(cfg["port"]))
    return app.main()


if __name__ == "__main__":
    sys.exit(main())
