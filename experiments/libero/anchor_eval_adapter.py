"""LIBERO evaluation adapter for AnchorWAM: converts observations to model inputs and model outputs to env actions."""
import json

import numpy as np
import torch
from scipy.spatial.transform import Rotation as R

R_OBS_TO_CTRL = R.from_euler("z", -90, degrees=True)


def _axisangle(rot: R) -> np.ndarray:
    import robosuite.utils.transform_utils as T
    return T.quat2axisangle(T.mat2quat(rot.as_matrix()))


class AnchorEvalProcessor:
    num_output_cameras = 2
    shape_meta = {"images": [{"key": "image", "shape": [3, 224, 224]}, {"key": "wrist_image", "shape": [3, 224, 224]}],
                  "state": [{"key": "default"}], "action": [{"key": "default", "shape": 10}]}

    def __init__(self, stats_path: str):
        with open(stats_path) as f:
            s = json.load(f)
        self.a_min, self.a_max = np.array(s["action_xyz_min"]), np.array(s["action_xyz_max"])
        self.p_min, self.p_max = np.array(s["proprio_min"]), np.array(s["proprio_max"])
        self.lag_min, self.lag_max = np.array(s["lag_xyz_min"]), np.array(s["lag_xyz_max"])
        self.replan_steps, self.last_cmd = 10, None

    def reset(self):
        self.last_cmd = None

    def reference(self, obs):
        """Reference pose for decoding."""
        if self.last_cmd is None:
            return np.asarray(obs["robot0_eef_pos"], np.float64), self.controller_rotation(obs)
        return self.last_cmd

    # ---------------------------------------------------------------- observation -> model inputs
    @staticmethod
    def controller_rotation(obs) -> R:
        return R.from_quat(obs["robot0_eef_quat"]) * R_OBS_TO_CTRL

    def proprio_from_obs(self, obs) -> torch.Tensor:
        m = self.controller_rotation(obs).as_matrix()
        p = np.concatenate([obs["robot0_eef_pos"], m[:, 0], m[:, 1], obs["robot0_gripper_qpos"]]).astype(np.float32)
        idx = [0, 1, 2, 9, 10]
        p[idx] = 2.0 * (p[idx] - self.p_min) / np.maximum(self.p_max - self.p_min, 1e-6) - 1.0
        ref_pos, ref_rot = self.reference(obs)
        lag_xyz = 2.0 * (ref_pos - obs["robot0_eef_pos"] - self.lag_min) / np.maximum(self.lag_max - self.lag_min, 1e-6) - 1.0
        lm = (self.controller_rotation(obs).inv() * ref_rot).as_matrix()
        p = np.concatenate([p, lag_xyz, lm[:, 0], lm[:, 1]]).astype(np.float32)
        return torch.from_numpy(p).unsqueeze(0)                                    # [1, 20]

    # ---------------------------------------------------------------- model outputs -> env actions
    def decode_actions(self, action, obs) -> np.ndarray:
        """Model output -> env actions."""
        a = action.detach().float().cpu().numpy() if torch.is_tensor(action) else np.asarray(action, np.float32)
        if a.ndim == 3:
            a = a[0]
        xyz = (np.clip(a[:, :3], -1.0, 1.0) + 1.0) / 2.0 * (self.a_max - self.a_min) + self.a_min
        c1, c2 = a[:, 3:6], a[:, 6:9]
        x = c1 / np.linalg.norm(c1, axis=1, keepdims=True).clip(1e-8)
        c2 = c2 - (x * c2).sum(1, keepdims=True) * x
        y = c2 / np.linalg.norm(c2, axis=1, keepdims=True).clip(1e-8)
        rot = R.from_matrix(np.stack([x, y, np.cross(x, y)], axis=2))
        ref_pos, ref_rot = self.reference(obs)
        xyz, rot = xyz + ref_pos, ref_rot * rot
        k = min(self.replan_steps, len(xyz)) - 1                                   # last goal executed from this chunk
        self.last_cmd = (xyz[k].copy(), rot[k])
        aa = np.stack([_axisangle(r) for r in rot])
        g = np.clip((a[:, 9:10] + 1.0) / 2.0, 0.0, 1.0)
        return np.concatenate([xyz, aa, g], 1).astype(np.float64)

    # ---------------------------------------------------------------- env helpers
    @staticmethod
    def use_absolute_control(env):
        env.env.robots[0].controller.use_delta = False

    def hold_action(self, obs, gripper_env: float = -1.0) -> list:
        """Action that keeps the current pose."""
        return np.r_[obs["robot0_eef_pos"], _axisangle(self.controller_rotation(obs)), gripper_env].tolist()
