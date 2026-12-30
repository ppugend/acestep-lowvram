# ACE-Step 1.5 for low-end GPUs

Runs [ACE-Step 1.5](https://github.com/ACE-Music/ACE-Step-1.5) on **NVIDIA cards without bf16** (GTX 10xx, RTX 20xx and similar), where songs with lyrics otherwise fail with:

```
Generation produced NaN or Inf latents
Float16 overflow on pre-Ampere GPU
```

## Purpose
This repository exists to make songs with lyrics work on these cards. The problem has been reported to ACE-Step several times:

| Issue | Reported on | Problem |
|---|---|---|
| [#1055](https://github.com/ACE-Music/ACE-Step-1.5/issues/1055) | Tesla P40 | Songs with lyrics give NaN; instrumentals work |
| [#1243](https://github.com/ACE-Music/ACE-Step-1.5/issues/1243) | Tesla T4 | Songs with lyrics give NaN; instrumentals work |
| [#948](https://github.com/ACE-Music/ACE-Step-1.5/issues/948) | Tesla T4 (Colab) | Songs with lyrics give NaN; instrumentals and short lyrics work |
| [#1274](https://github.com/ACE-Music/ACE-Step-1.5/issues/1274) | Quadro RTX 6000 | Every generation gives NaN in fp16 |

All four were closed for inactivity, and the version used here (December 2026) still fails without the fix. The fix was tested on a GTX 1070 Ti, not on the cards in the table.

It downloads a known ACE-Step version, applies the fix, and opens the GUI with the models loaded and the settings filled in.

## You need
- An NVIDIA card with a current driver
- About 20 GB of free disk space (about 7 GB of libraries, 10 GB of models)
- [Git](https://git-scm.com) and [uv](https://docs.astral.sh/uv/) (Windows: run `winget install Git.Git astral-sh.uv`, then open a new terminal window)

## Download
```
git clone https://github.com/ppugend/acestep-lowvram.git
cd acestep-lowvram
```

## Use
| | Windows | Linux |
|---|---|---|
| 1. Once | `setup.bat` | `./setup.sh` |
| 2. Every time | `start.bat` | `./start.sh` |

When the browser opens, enter a music caption and lyrics and press **Generate Music**. The first start takes long because it downloads the models. Songs are saved in `ACE-Step-1.5/gradio_outputs`.

To stop, close the terminal window. Closing only the browser leaves it running.

## Settings
Edit `settings.ini` for the lyrics language (**the default is Korean, `ko`**), song length, songs per click, file format and more. Save the file and start again to apply it.

## Troubleshooting
| Problem | What to do |
|---|---|
| `uv is missing` or `Git is missing` | Install it, open a new terminal window and run setup again |
| `Port 7860 is in use` | Close the window that is already running, or change `port` in `settings.ini` |
| Out of GPU memory | Set `batch_size = 1` in `settings.ini`; if that is not enough, `lyric_planner = off` |
| `[fp16-fix] WARNING` | The fix was not applied. Restore the original `ACESTEP_VERSION` and run setup again |

## How it works
In fp16, one calculation at the end of the lyric encoder goes past fp16's maximum (65504) and turns the whole song into NaN. Only that calculation is done in fp32. ACE-Step's files are not changed; the fix is applied in memory at start (`launcher/fp16_fix.py`).

The cause and the fix come from ACE-Step [PR #1352](https://github.com/ACE-Music/ACE-Step-1.5/pull/1352). Once ACE-Step includes it, you no longer need this repository.

## Another ACE-Step version
Change the text in `ACESTEP_VERSION` and run setup again. It can be one of these:

| Value | Example | Meaning |
|---|---|---|
| Commit hash, all 40 characters | `2e59c9d00d62c86ddb3d3b779203a20663f001f7` | Always the same version (safest) |
| Tag | `v0.1.8` | A released version |
| Branch | `main` | The newest version at the time you run setup |

Downloaded models and your songs are kept. Setup ends with a quick check of the fix; if it says `SETUP FAILED`, put the original value back and run setup again.

Only the version listed there by default has been tested.

## Tested on
- Windows, GTX 1070 Ti 8 GB: songs of about 1 minute with Korean lyrics, one per click, default settings
- Windows: a fresh install, including the model download
- Linux: scripts are included but **have not been run yet**
- Songs over 3 minutes and more than one song per click have not been tested

## License
The scripts here are MIT. ACE-Step and its models are not included and have their own licenses. This is not an official ACE-Step project.
