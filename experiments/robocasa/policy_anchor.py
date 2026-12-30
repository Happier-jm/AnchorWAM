"""AnchorWAM policy for RoboCasa evaluation."""
import json

import numpy as np

from policy_common import PolicyBase
from protocol import CAMS, RZ_M90, mat_to_rotvec, quat_to_mat


def six(R):
    return np.concatenate([R[:, 0], R[:, 1]])


def from6(s):
    a = s[:3] / max(np.linalg.norm(s[:3]), 1e-8)
    b = s[3:6] - (a * s[3:6]).sum() * a
    b = b / max(np.linalg.norm(b), 1e-8)
    return np.stack([a, b, np.cross(a, b)], 1)


def mm(x, lo, hi):
    lo, hi = np.asarray(lo), np.asarray(hi)
    return 2.0 * (x - lo) / np.maximum(hi - lo, 1e-6) - 1.0


def unmm(y, lo, hi):
    lo, hi = np.asarray(lo), np.asarray(hi)
    return (np.clip(y, -1, 1) + 1.0) / 2.0 * (hi - lo) + lo


class AnchorPolicy(PolicyBase):
    session_keys = ("B0", "ref")          # per-episode state, kept per connection by the server

    def __init__(self, task_cfg="robocasa_anchorwam", ckpt=None, replan=16, device="cuda:0", **kw):
        super().__init__(task_cfg, ckpt, replan, device, **kw)
        self.stats = json.load(open(self.cfg.data.train.stats_path))
        self.B0 = self.ref = None

    def reset(self, task, instruction):
        self.B0 = self.ref = None

    def _base(self, st):
        return np.asarray(st["base_pos"], np.float64), quat_to_mat(np.asarray(st["base_quat"], np.float64))

    def _to_b0(self, p, R, st):
        bp, bR = self._base(st)
        b0p, b0R = self.B0
        return b0R.T @ (bp + bR @ p - b0p), b0R.T @ bR @ R

    def _from_b0(self, p, R, st):
        bp, bR = self._base(st)
        b0p, b0R = self.B0
        return bR.T @ (b0p + b0R @ p - bp), bR.T @ b0R @ R

    def act(self, images, state, instruction):
        if self.B0 is None:
            self.B0 = self._base(state)
        p_b = np.asarray(state["eef_pos"], np.float64)
        R_b = quat_to_mat(np.asarray(state["eef_quat"], np.float64)) @ RZ_M90
        p, R = self._to_b0(p_b, R_b, state)
        if self.ref is None:
            self.ref = (p.copy(), R.copy())
        rp, rR = self.ref
        s = self.stats
        eef = np.r_[p, six(R), np.asarray(state["gripper_qpos"], np.float64)].astype(np.float32)
        eef[[0, 1, 2, 9, 10]] = mm(eef[[0, 1, 2, 9, 10]], s["proprio_min"], s["proprio_max"])
        lag = np.r_[mm(rp - p, s["lag_xyz_min"], s["lag_xyz_max"]), six(R.T @ rR)]
        a = self.infer(np.stack([images[c] for c in CAMS]), np.r_[eef, lag], instruction)     # [32, 10]
        out = []
        for k in range(self.chunk):
            gp = rp + unmm(a[k, :3], s["action_xyz_min"], s["action_xyz_max"])
            gR = rR @ from6(a[k, 3:9])
            if k == self.replan - 1:
                self.ref = (gp.copy(), gR.copy())
            bp, bR = self._from_b0(gp, gR, state)
            out.append(np.r_[bp, mat_to_rotvec(bR), -1.0 if a[k, 9] > 0 else 1.0])
        return np.asarray(out, np.float32)
