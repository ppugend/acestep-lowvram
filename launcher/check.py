"""Quick check on the CPU with a tiny stand-in model; no ACE-Step model is loaded."""
import sys, types, torch
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fp16_fix
class Mlp(torch.nn.Module):
    def __init__(s): super().__init__(); s.down_proj = torch.nn.Linear(4, 4, bias=False)
class Layer(torch.nn.Module):
    def __init__(s): super().__init__(); s.mlp = Mlp()
    def forward(s, x): return x + s.mlp.down_proj(x)
class Enc(torch.nn.Module):
    def __init__(s): super().__init__(); s.layers = torch.nn.ModuleList([Layer()]); s.norm = torch.nn.LayerNorm(4); s.config = types.SimpleNamespace(num_hidden_layers=1)
    def forward(s, x): 
        for l in s.layers: x = l(x)
        return s.norm(x.to(torch.float32) if x.dtype == torch.float32 and s.norm.weight.dtype == torch.float32 else x)
m = torch.nn.Module(); m.encoder = torch.nn.Module(); m.encoder.lyric_encoder = Enc()
torch.nn.init.constant_(m.encoder.lyric_encoder.layers[0].mlp.down_proj.weight, 20.0); m.half()
x = torch.tensor([[1000., 2000., 3000., 4000.]], dtype=torch.float16); d = m.encoder.lyric_encoder.layers[0].mlp.down_proj
before = bool(torch.isfinite(d(x)).all()); s1 = fp16_fix.fix_model(m); after = bool(torch.isfinite(d(x)).all()); s2 = fp16_fix.fix_model(m); m.to(dtype=torch.float16)
import launch; from acestep import acestep_v15_pipeline as app; from acestep.gpu_config import get_global_gpu_config
args = launch.build_args(launch.read_settings(), get_global_gpu_config())
ok = callable(app.create_demo) and callable(app.main) and not before and after and s1 == "applied" and s2 == "already" and bool(torch.isfinite(d(x)).all()) and fp16_fix.fix_model(torch.nn.Module()) == "not-found"
print(f"CHECK {'OK' if ok else 'FAILED'} overflow before={not before} finite after={after} {s1}/{s2} args={args}")
sys.exit(0 if ok else 1)
