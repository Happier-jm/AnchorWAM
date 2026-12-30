"""Policy server for RoboCasa evaluation (fastwam environment).

One server holds one model and can serve several simulator clients (--threaded); inference is serialised with a lock.
Per-episode policy state (`session_keys`) is stored per connection and swapped in around each call.

Usage: python experiments/robocasa/policy_server.py --policy anchor --ckpt <weights.pt> --port 21000 [--threaded]
       --policy hold sends the current pose every step (no GPU; for checking the simulator side).
"""
import argparse
import logging
import os
import sys
import threading
import time
from multiprocessing.connection import Listener

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "src"))
from protocol import AUTHKEY, CAMS, RZ_M90, mat_to_rotvec, pack, quat_to_mat, unpack  # noqa: E402


class HoldPolicy:
    chunk = 32

    def reset(self, task, instruction):
        pass

    def act(self, images, state, instruction):
        rv = mat_to_rotvec(quat_to_mat(state["eef_quat"]) @ RZ_M90)
        return np.tile(np.r_[state["eef_pos"], rv, -1.0], (self.chunk, 1)).astype(np.float32)


def handle(conn, policy, lock):
    keys = getattr(policy, "session_keys", ())
    sess = None

    def swap_in():
        if keys and sess is not None:
            for k, v in sess.items():
                setattr(policy, k, v)

    def swap_out():
        return {k: getattr(policy, k) for k in keys} if keys else None

    try:
        while True:
            msg = conn.recv()
            kind = msg.get("type")
            if kind == "ping":
                conn.send({"type": "pong", "chunk": policy.chunk, "cams": list(CAMS)})
            elif kind == "reset":
                with lock:
                    policy.reset(msg.get("task"), msg.get("instruction"))
                    sess = swap_out()
                conn.send({"type": "ok"})
            elif kind == "act":
                obs = ({k: unpack(v) for k, v in msg["images"].items()}, {k: unpack(v) for k, v in msg["state"].items()},
                       msg.get("instruction", ""))
                with lock:
                    swap_in()
                    t0 = time.perf_counter()
                    a = policy.act(*obs)
                    el = time.perf_counter() - t0
                    sess = swap_out()
                conn.send({"type": "action", "action": pack(a), "elapsed": el})
            elif kind == "close":
                conn.send({"type": "bye"})
                break
            else:
                conn.send({"type": "error", "message": f"unknown request {kind}"})
    except EOFError:
        pass
    finally:
        conn.close()


def serve(policy, host, port, threaded=False):
    lis = Listener((host, port), family="AF_INET", authkey=AUTHKEY)
    logging.info("server listening on %s:%d", host, port)
    lock = threading.Lock()
    while True:
        conn = lis.accept()
        if threaded:
            threading.Thread(target=handle, args=(conn, policy, lock), daemon=True).start()
        else:
            handle(conn, policy, lock)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--policy", default="anchor", choices=["anchor", "hold"])
    ap.add_argument("--task_cfg", default=None, help="default: robocasa_anchorwam")
    ap.add_argument("--ckpt", default=None)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=21000)
    ap.add_argument("--replan", type=int, default=16)
    ap.add_argument("--device", default="cuda:0")
    ap.add_argument("--compile", action="store_true", help="torch.compile the action expert (faster after warm-up)")
    ap.add_argument("--threaded", action="store_true", help="serve several clients at once")
    a = ap.parse_args()
    logging.basicConfig(level=logging.INFO)
    kw = dict(ckpt=a.ckpt, replan=a.replan, device=a.device, compile_action_infer=a.compile)
    if a.task_cfg:
        kw["task_cfg"] = a.task_cfg
    if a.policy == "anchor":
        from policy_anchor import AnchorPolicy
        policy = AnchorPolicy(**kw)
    else:
        policy = HoldPolicy()
    serve(policy, a.host, a.port, threaded=a.threaded)


if __name__ == "__main__":
    main()
