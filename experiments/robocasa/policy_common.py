"""Model loading shared by the RoboCasa policies (fastwam environment, GPU)."""
import os

import numpy as np
import torch
import torch.nn.functional as F

DEFAULT_PROMPT = "A video recorded from a robot's point of view executing the following instruction: {task}"
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _resize(x, hw):
    """uint8 [T, H, W, 3] -> float [T, 3, h, w] (bilinear, antialiased)."""
    t = torch.from_numpy(np.ascontiguousarray(x)).permute(0, 3, 1, 2).float()
    if tuple(t.shape[-2:]) == tuple(hw):
        return t
    return F.interpolate(t, size=hw, mode="bilinear", align_corners=False, antialias=True)


def compose_frames(frames):
    """uint8 [T, 3, 256, 256, 3] (left, right, wrist) -> float [3, T, 224, 672] in [-1, 1]."""
    left, right, wrist = frames[:, 0], frames[:, 1], frames[:, 2]
    v = torch.cat([_resize(left, (224, 224)), _resize(right, (224, 224)), _resize(wrist, (224, 224))], dim=-1)
    return v.clamp_(0, 255).permute(1, 0, 2, 3).div_(127.5).sub_(1.0)


def load_model(task_cfg, ckpt, device):
    from hydra import compose, initialize_config_dir
    from hydra.utils import instantiate
    with initialize_config_dir(config_dir=os.path.join(REPO, "configs"), version_base="1.3"):
        cfg = compose(config_name="base", overrides=[f"task={task_cfg}", "model.load_text_encoder=true"])
    model = instantiate(cfg.model, model_dtype=torch.bfloat16, device=device)
    if ckpt:
        model.load_checkpoint(ckpt)
    return cfg, model.to(device).eval()


class PolicyBase:
    chunk = 32

    def __init__(self, task_cfg, ckpt, replan, device, compile_action_infer=False):
        self.cfg, self.model = load_model(task_cfg, ckpt, device)
        self.replan, self.device = int(replan), device
        self.num_steps = int(self.cfg.get("eval_num_inference_steps", 10))
        self.compile = compile_action_infer
        self._ctx = {}

    def infer(self, frames, proprio, instruction):
        """frames uint8 [3 cams, 256, 256, 3]; proprio float [D]. Returns the normalised action chunk [32, D_a]."""
        x = compose_frames(frames[None])[:, 0][None].to(self.device, torch.bfloat16)          # [1, 3, 224, 672]
        p = torch.from_numpy(proprio.astype("float32")[None]).to(self.device, torch.bfloat16)
        prompt = DEFAULT_PROMPT.format(task=instruction)
        with torch.no_grad():
            if prompt not in self._ctx:                                                 # encode each instruction once
                self._ctx[prompt] = self.model.encode_prompt(prompt)
            ctx, ctx_mask = self._ctx[prompt]
            out = self.model.infer_action(prompt=None, context=ctx, context_mask=ctx_mask, input_image=x,
                                          action_horizon=self.chunk, num_inference_steps=self.num_steps, proprio=p,
                                          text_cfg_scale=1.0, sigma_shift=None, seed=0, rand_device="cpu", tiled=False,
                                          compile_action_infer=self.compile)
        return out["action"].float().numpy().astype("float64")
