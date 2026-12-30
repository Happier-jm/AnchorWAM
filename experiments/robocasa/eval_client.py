"""RoboCasa Kitchen-24 evaluation client (robocasa environment), following the Cosmos Policy evaluation protocol.

Usage: python experiments/robocasa/eval_client.py --tasks OpenDrawer,TurnOnSinkFaucet --trials 50 --port 21000 --out <dir>
Writes one JSON line per trial to <out>/results.jsonl.
"""
import argparse
import ast
import copy
import json
import os
import sys
import time
from multiprocessing.connection import Client

import numpy as np
import robocasa  # noqa: F401  (registers the kitchen tasks)
import robosuite
from robocasa.utils.dataset_registry import SINGLE_STAGE_TASK_DATASETS

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from protocol import AUTHKEY, CAMS, pack, unpack  # noqa: E402

# Arm controller of the Cosmos Policy RoboCasa evaluation (OSC_POSE, delta input).
CONTROLLER = {"type": "OSC_POSE", "input_max": 1, "input_min": -1,
              "output_max": [0.05, 0.05, 0.05, 0.5, 0.5, 0.5], "output_min": [-0.05, -0.05, -0.05, -0.5, -0.5, -0.5],
              "kp": 150, "damping_ratio": 1, "impedance_mode": "fixed", "kp_limits": [0, 300],
              "damping_ratio_limits": [0, 10], "position_limits": None, "orientation_limits": None,
              "uncouple_pos_ori": True, "control_delta": True, "interpolation": None, "ramp_ratio": 0.2}
SCENES = ast.literal_eval("((1,1),(2,2),(4,4),(6,9),(7,10))")
WAIT = 10


def make_env(task, i, seed_base, res=256):
    scene = SCENES[(i // 10) % len(SCENES)]
    env = robosuite.make(env_name=task, robots="PandaMobile", controller_configs=copy.deepcopy(CONTROLLER),
                         camera_names=list(CAMS), camera_widths=res, camera_heights=res,
                         has_renderer=False, has_offscreen_renderer=True, ignore_done=True, use_object_obs=True,
                         use_camera_obs=True, camera_depths=False, seed=seed_base * i * 256, obj_instance_split="B",
                         generative_textures=None, randomize_cameras=False, layout_and_style_ids=(scene,),
                         translucent_robot=False)
    return env, scene


def obs_payload(obs):
    imgs = {c: np.flipud(obs[c + "_image"]) for c in CAMS}
    st = dict(eef_pos=obs["robot0_base_to_eef_pos"], eef_quat=obs["robot0_base_to_eef_quat"],
              gripper_qpos=obs["robot0_gripper_qpos"], base_pos=obs["robot0_base_pos"], base_quat=obs["robot0_base_quat"])
    return ({k: pack(np.ascontiguousarray(v)) for k, v in imgs.items()},
            {k: pack(np.asarray(v, np.float64)) for k, v in st.items()})


def to_env(a7):
    """arm 6 + gripper, base 4 (zero), mode -1 (arm)."""
    return np.r_[a7[:6], a7[6], 0, 0, 0, 0, -1.0]


def run_episode(conn, task, i, args):
    t0 = time.time()
    env, scene = make_env(task, i, args.seed)
    obs = env.reset()
    lang = env.get_ep_meta()["lang"]
    for _ in range(WAIT):
        obs, *_ = env.step(np.r_[np.zeros(6), -1.0, 0, 0, 0, 0, -1.0])
    env.robots[0].composite_controller.part_controllers["right"].input_type = "absolute"
    conn.send({"type": "reset", "task": task, "instruction": lang})
    conn.recv()
    max_steps = SINGLE_STAGE_TASK_DATASETS[task]["horizon"] if args.max_steps <= 0 else args.max_steps
    steps, n_inf, succ, t_inf = 0, 0, False, 0.0
    while steps < max_steps and not succ:
        imgs, st = obs_payload(obs)
        conn.send({"type": "act", "images": imgs, "state": st, "instruction": lang})
        rep = conn.recv()
        n_inf += 1
        t_inf += rep.get("elapsed", 0.0)
        for a in unpack(rep["action"])[:args.replan]:
            obs, *_ = env.step(to_env(a))
            steps += 1
            if env._check_success():
                succ = True
                break
            if steps >= max_steps:
                break
    env.close()
    return dict(task=task, trial=i, scene=list(scene), lang=lang, success=succ, steps=steps, n_infer=n_inf,
                infer_s=round(t_inf, 3), wall_s=round(time.time() - t0, 1), max_steps=max_steps)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", required=True, help="comma-separated task names")
    ap.add_argument("--trials", type=int, default=50)
    ap.add_argument("--start", type=int, default=0, help="first trial index")
    ap.add_argument("--seed", type=int, default=195)
    ap.add_argument("--replan", type=int, default=16)
    ap.add_argument("--max_steps", type=int, default=0, help="0 = the task's official horizon")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=21000)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    conn = Client((args.host, args.port), family="AF_INET", authkey=AUTHKEY)
    conn.send({"type": "ping"})
    assert conn.recv()["type"] == "pong"
    with open(f"{args.out}/results.jsonl", "a") as f:
        for task in args.tasks.split(","):
            for i in range(args.start, args.start + args.trials):
                r = run_episode(conn, task, i, args)
                f.write(json.dumps(r) + "\n")
                f.flush()
                print(json.dumps(r), flush=True)
    conn.send({"type": "close"})
    conn.recv()
    conn.close()


if __name__ == "__main__":
    main()
