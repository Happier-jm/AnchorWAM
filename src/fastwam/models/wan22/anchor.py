"""Anchor tokens for AnchorWAM (inference only; training heads and losses are not included)."""
import torch
import torch.nn as nn


class AnchorTokens(nn.Module):
    def __init__(self, hidden_dim=3072, n_cams=2, grid=4, latent_h=7, latent_w_per_cam=7, temporal_pos=3,
                 cam_regions=None, **unused):
        """See the model config for the default values."""
        super().__init__()
        if cam_regions is not None:
            n_cams = len(cam_regions)
        self.n_cams = int(n_cams)
        self.n_tokens = self.n_cams * grid * grid
        self.embed = nn.Parameter(torch.randn(self.n_tokens, hidden_dim) * 0.02)
        if cam_regions is None:
            cam_regions = [[0, cam * latent_w_per_cam, latent_h, latent_w_per_cam] for cam in range(self.n_cams)]
        pos = []
        for r0, c0, h, w in cam_regions:
            rows = [r0 + min(h - 1, int((g + 0.5) * h / grid)) for g in range(grid)]
            cols = [c0 + min(w - 1, int((g + 0.5) * w / grid)) for g in range(grid)]
            pos += [(temporal_pos, r, c) for r in rows for c in cols]
        self.register_buffer("grid_pos", torch.tensor(pos, dtype=torch.long), persistent=False)

    def freqs(self, video_expert):
        """Positional frequencies of the anchor tokens."""
        f, h, w = video_expert.freqs
        p = self.grid_pos.to(f.device)
        return torch.cat([f[p[:, 0]], h[p[:, 1]], w[p[:, 2]]], dim=-1).unsqueeze(1)

    def tokens(self, batch_size, dtype):
        return self.embed.to(dtype).unsqueeze(0).expand(batch_size, -1, -1)
