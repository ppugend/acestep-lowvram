"""Keeps ACE-Step 1.5 working on GPUs without bfloat16 (GTX 10xx, RTX 20xx).

In float16 the lyric encoder's last MLP projection goes past float16's maximum (65504), so every song
with lyrics fails with "NaN or Inf latents". This computes only that projection in float32.
Nothing in the ACE-Step folder is changed: the fix is applied in memory each time a model is loaded,
so ACE-Step can be updated freely. Same idea as ACE-Step PR #1352 (MIT).
"""
import torch


def fix_model(model):
    """Patch a loaded ACE-Step model. Returns "applied", "already" or "not-found"."""
    enc = getattr(getattr(model, "encoder", None), "lyric_encoder", None)
    layers, norm = getattr(enc, "layers", None), getattr(enc, "norm", None)
    if layers is None or norm is None or len(layers) == 0:
        return "not-found"
    used = getattr(getattr(enc, "config", None), "num_hidden_layers", None)
    last = list(layers)[: used if isinstance(used, int) else None][-1]
    down = getattr(getattr(last, "mlp", None), "down_proj", None)
    if not isinstance(down, torch.nn.Linear):
        return "not-found"
    if getattr(down, "_fp16_fix", False):
        return "already"
    original = down.forward

    def forward(x):
        if down.weight.dtype != torch.float16:
            return original(x)
        with torch.autocast(device_type=x.device.type, enabled=False):
            bias = None if down.bias is None else down.bias.float()
            return torch.nn.functional.linear(x.float(), down.weight.float(), bias)

    down.forward = forward
    down._fp16_fix = True
    norm.register_forward_hook(lambda m, args, out: out.to(m.weight.dtype))
    return "applied"


def install():
    """Apply the fix to every ACE-Step model that transformers loads from now on."""
    from transformers import AutoModel
    if getattr(AutoModel, "_fp16_fix", False):
        return
    load = AutoModel.from_pretrained

    def from_pretrained(*args, **kwargs):
        model = load(*args, **kwargs)
        if hasattr(model, "decoder") and hasattr(model, "encoder"):
            state = fix_model(model)
            if state == "not-found":
                print("[fp16-fix] WARNING: this ACE-Step version has a different model layout; the fix was NOT "
                      "applied. Write a tested version (see README.md) in ACESTEP_VERSION and run setup again.", flush=True)
            else:
                print(f"[fp16-fix] lyric encoder fix: {state}", flush=True)
        return model

    AutoModel.from_pretrained = from_pretrained
    AutoModel._fp16_fix = True
