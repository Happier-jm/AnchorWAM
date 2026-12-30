"""Client / server message protocol for RoboCasa evaluation (the simulator and the policy run in separate processes)."""
import numpy as np

AUTHKEY = b"anchorwam-robocasa"
CAMS = ("robot0_agentview_left", "robot0_agentview_right", "robot0_eye_in_hand")   # same order as the training frames


def pack(arr):
    arr = np.ascontiguousarray(arr)
    return arr.tobytes(), tuple(arr.shape), arr.dtype.str


def unpack(item):
    buf, shape, dtype = item
    return np.frombuffer(buf, dtype=np.dtype(dtype)).reshape(shape)


# ---- numpy-only rotation helpers (the policy environment does not need scipy)
def quat_to_mat(q):
    x, y, z, w = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def rotvec_to_mat(v):
    th = np.linalg.norm(v)
    if th < 1e-12:
        return np.eye(3)
    k = v / th
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * K @ K


def mat_to_rotvec(M):
    c = np.clip((np.trace(M) - 1) / 2, -1.0, 1.0)
    th = np.arccos(c)
    if th < 1e-9:
        return np.zeros(3)
    if np.pi - th < 1e-6:                                   # close to 180 degrees
        w, V = np.linalg.eigh((M + np.eye(3)) / 2)
        return V[:, np.argmax(w)] * th
    v = np.array([M[2, 1] - M[1, 2], M[0, 2] - M[2, 0], M[1, 0] - M[0, 1]]) / (2 * np.sin(th))
    return v * th


RZ_M90 = rotvec_to_mat(np.array([0, 0, -np.pi / 2]))      # observation quaternion -> controller frame
