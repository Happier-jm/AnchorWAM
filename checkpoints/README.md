# Checkpoints

The AnchorWAM weights are hosted on ModelScope. Each model folder contains `weights.pt` and `action_stats.json`.

| Model | Benchmark | ModelScope |
| --- | --- | --- |
| `anchorwam_libero` | LIBERO, LIBERO-Plus | [Happier2225/anchorwam_libero](https://www.modelscope.cn/models/Happier2225/anchorwam_libero) |
| `anchorwam_robocasa` | RoboCasa Kitchen24 | [Happier2225/anchorwam_robocasa](https://www.modelscope.cn/models/Happier2225/anchorwam_robocasa) |

Download them into this folder from the repository root:

```bash
pip install modelscope
modelscope download --model Happier2225/anchorwam_libero   --local_dir checkpoints/anchorwam_libero
modelscope download --model Happier2225/anchorwam_robocasa --local_dir checkpoints/anchorwam_robocasa
```

The expected layout is:

```text
checkpoints/
├── anchorwam_libero/    weights.pt, action_stats.json
└── anchorwam_robocasa/  weights.pt, action_stats.json
```

To keep the weights elsewhere, set `ANCHORWAM_CKPT_DIR` to the folder that contains `anchorwam_libero/` and
`anchorwam_robocasa/`, and pass the matching `ckpt=` / `CKPT=` path to the evaluation commands.

The Wan2.2 VAE and the T5 text encoder are downloaded automatically into `$DIFFSYNTH_MODEL_BASE_PATH` on first use.
