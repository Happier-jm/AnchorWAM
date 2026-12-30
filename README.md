<div align="center">

<h1>AnchorWAM: Imagining Key Events for Faster and<br>Reliable Robotic Manipulation</h1>

<p>Jiaming Huang, Sicheng He, Sunlai Chen, Haoyi Jiang, Qi Lu, Yi Pan, Zhewen Zou,<br>
Qiuting Yu, Jun Zhang, Wenqi Zhang, Xuhong Zhang, Jie Zhang, Zeke Wang</p>

<p><strong>Zhejiang University</strong><br>OmniAI Group of ZJU ACES Lab</p>

</div>

<p align="center">
  <a href="https://arxiv.org/abs/2612.42918"><img src="https://img.shields.io/badge/arXiv-2612.42918-B31B1B?style=for-the-badge&amp;logo=arxiv&amp;logoColor=white" alt="arXiv"></a>
  <a href="https://happier-jm.github.io/AnchorWAM-page/"><img src="https://img.shields.io/badge/Project_Page-1A73E8?style=for-the-badge&amp;logo=googlechrome&amp;logoColor=white" alt="Project Page"></a>
  <a href="checkpoints/README.md"><img src="https://img.shields.io/badge/Model-624AFF?style=for-the-badge&amp;logoColor=white" alt="Model"></a>
  <a href="#citation"><img src="https://img.shields.io/badge/Cite-BibTeX-4C8C4A?style=for-the-badge&amp;logo=googlescholar&amp;logoColor=white" alt="Cite"></a>
</p>

<p align="center">
  <a href="./README.md">English</a> | <a href="./README_zh.md">中文</a>
</p>

![AnchorWAM teaser: anchor tokens imagine the next key event, and execution takes longer strides far from key events while keeping the original pace around grasp and release.](assets/figures/teaser.webp)

*The explainer video and real-robot results are on the [project page](https://happier-jm.github.io/AnchorWAM-page/).*

<a name="overview"></a>

## 🌟 Overview

**Find the key events. Imagine the next one. Move fast between them and carefully around them.**

World action models (WAMs) imagine and act at the fixed pace of the demonstrations, and the approach to a grasp or release has no explicit goal. AnchorWAM organizes both the **pace** and the **goal** of its actions around key events (grasps, releases, contact onsets): *anchor-aware progressive acceleration* takes longer strides far from key events while keeping the original pace around them, and *anchor tokens* predict the next key frame and guide the action expert toward it. At inference AnchorWAM generates no future frames and runs no teacher encoder.

The paper reports **97.80% success on LIBERO**, gains of **+10.37 and +8.25 percentage points** on LIBERO-Plus and RoboCasa, **23.7–35.3% fewer model calls per successful episode**, and on a real robot a completion time of **26.3 s instead of 40.1 s** with success rising from **75% to 90%**.

<a name="abstract"></a>

## 📝 Abstract

World action models (WAMs) jointly learn future frames and actions, but they imagine and act at the fixed pace of the demonstrations, leaving the approach to a grasp or release without an explicit goal. We find that task success is most sensitive to the actions around such key events: accelerating one execution raises the failure rate by 9.4 percentage points when it contains a key event, but only by 1.7 points otherwise. Building on this finding, we introduce AnchorWAM, which uses key events both to set the pace of execution and to provide the goal of the actions. First, anchor-aware progressive acceleration samples training targets farther apart away from key events while preserving the original pace around them, so that motions take fewer control steps. Second, anchor tokens predict the visual features of the next key frame and condition both future-frame prediction and the action expert, guiding the approach toward it. Together, they make execution faster and more reliable, with no future-frame generation or teacher encoder at inference. Across LIBERO, LIBERO-Plus, and RoboCasa, AnchorWAM reduces model calls per successful episode by 23.7%–35.3%. Success reaches 97.80% on LIBERO and improves by 10.37 and 8.25 percentage points on LIBERO-Plus and RoboCasa, respectively. On a real robot, completion time falls from 40.1 s to 26.3 s (34.4% shorter), while success rises from 75% to 90%.

<a name="method"></a>

## 🧠 Method

![AnchorWAM overview: (a) anchor-aware progressive acceleration along an episode; (b) anchor tokens between the video expert and the action expert.](assets/figures/overview.webp)

*Overview of AnchorWAM. (a) The stride grows with the distance to the next key frame and returns to the original pace near it. (b) Anchor tokens predict the next key frame's features; the action expert attends to them.*

<a name="1-anchor-aware-progressive-acceleration"></a>

### ⏩ 1. Anchor-Aware Progressive Acceleration

Training targets are sampled **farther apart away from key events** and **at the original pace around them**. Future frames and actions follow the same resampled timeline, so free motions take fewer control steps while grasps and releases keep their precision.

<a name="2-anchor-tokens"></a>

### 🎯 2. Anchor Tokens

Learnable tokens, encoded with the current frame and the instruction, **predict the visual features of the next key frame**. Future-frame prediction and the action expert read them through attention, which guides the approach toward the next grasp or release.

<a name="3-inference"></a>

### ⚡ 3. Inference

At inference AnchorWAM **generates no future frames and runs no teacher encoder**. It uses the same replanning interval as Fast-WAM, so the shorter episodes translate directly into fewer model calls.

<a name="result"></a>

## 📊 Result

<a name="overall-performance"></a>

### 🏆 Overall Performance

The following results are from **Table 1 of the paper**. Fast-WAM and AnchorWAM are evaluated under the same pipeline; other methods are listed for reference, and their results come from published sources with different training data and settings.

| Success rate (%) | LIBERO Avg. | LIBERO Long | LIBERO-Plus Avg. | LIBERO-Plus Long | RoboCasa Kitchen24 |
| --- | --- | --- | --- | --- | --- |
| OpenVLA-OFT | 97.1 | 94.5 | 69.6 | – | 33.1\* |
| π₀ | 94.2 | 85.2 | 53.6 | – | 62.5 |
| GR00T-N1 | 94.3 | 89.6 | – | – | 49.6 |
| GR00T-N1.5 | 86.5 | 76.0 | 66.3 | – | 64.1 |
| LingBot-VA | 98.5 | 96.4† | 69.5‡ | – | – |
| Fast-WAM† | 97.20 | 95.20 | 70.04 | 59.83 | 71.50 |
| **AnchorWAM (ours)** | **97.80** | **96.60** | **80.41** | **76.18** | **79.75** |

*\* reproduced by Pri4R; † evaluated by us; ‡ reported by ZimaBlue.*

<a name="efficiency"></a>

### ⏱️ Efficiency

Control steps and model calls per episode, averaged over all episodes (Table 2 of the paper). Both methods execute 10 steps per call on LIBERO-Plus and 16 on RoboCasa.

| Per episode | LIBERO-Plus steps | LIBERO-Plus calls | RoboCasa steps | RoboCasa calls |
| --- | --- | --- | --- | --- |
| Fast-WAM | 262.1 | 26.51 | 355.3 | 22.73 |
| **AnchorWAM** | **191.1** | **19.47** | **252.9** | **16.31** |
| Change | −27.1% | −26.5% | −28.8% | −28.2% |

---

<a name="installation"></a>

## 🛠️ Installation

<a name="clone"></a>

### 📥 Clone

```bash
git clone https://github.com/ZJU-OmniAI/AnchorWAM.git
cd AnchorWAM
```

<a name="install-the-environment"></a>

### ⚙️ Install the environment

```bash
conda create -n fastwam python=3.10 -y
conda activate fastwam
pip install -U pip
pip install torch==2.7.1+cu128 torchvision==0.22.1+cu128 --extra-index-url https://download.pytorch.org/whl/cu128
pip install -e .
pip install scipy
```

The simulators use their own environments:

- **LIBERO**: install [LIBERO](https://github.com/Lifelong-Robot-Learning/LIBERO) and `mujoco==3.3.2`.
- **LIBERO-Plus**: a separate environment with [LIBERO-Plus](https://github.com/sylvestf/LIBERO-plus) and
  `patches/libero_plus.patch` applied (see [LIBERO-Plus](#libero-plus)).
- **RoboCasa**: a separate environment with robosuite 1.5 and RoboCasa (kitchen assets included), following the
  [RoboCasa](https://github.com/robocasa/robocasa) instructions.

<a name="prepare-checkpoints"></a>

### 📦 Prepare checkpoints

Download the AnchorWAM weights following [checkpoints/README.md](checkpoints/README.md):

```text
checkpoints/
├── anchorwam_libero/    weights.pt, action_stats.json
└── anchorwam_robocasa/  weights.pt, action_stats.json
```

`action_stats.json` holds the normalization statistics of the policy inputs and outputs; the configs read it from
`$ANCHORWAM_CKPT_DIR/anchorwam_*/` (default `./checkpoints`). The Wan2.2 VAE and text encoder are downloaded
automatically on first use:

```bash
export DIFFSYNTH_MODEL_BASE_PATH=$(pwd)/checkpoints
export PYTHONPATH=$(pwd)/src:$(pwd)
```

The first run downloads the Wan2.2-TI2V-5B VAE and the T5 encoder from ModelScope into
`checkpoints/Wan-AI/` and `checkpoints/DiffSynth-Studio/` (set `DIFFSYNTH_DOWNLOAD_SOURCE=huggingface` to use
Hugging Face instead). The video and action experts themselves come from `weights.pt`.

<a name="training"></a>

## 🚀 Training

The training and data-processing code will be released later.

<a name="evaluation-and-inference"></a>

## 🤖 Evaluation and Inference

<a name="libero"></a>

### 🎮 LIBERO

Use the LIBERO environment with `MUJOCO_GL=egl PYOPENGL_PLATFORM=egl`:

```bash
python experiments/libero/run_libero_manager.py \
  task=libero_anchorwam ckpt=checkpoints/anchorwam_libero/weights.pt \
  EVALUATION.compile_action_infer=true EVALUATION.num_trials=50 \
  MULTIRUN.num_gpus=8 +MULTIRUN.workers_per_gpu=2 +MULTIRUN.trials_per_unit=10 \
  EVALUATION.output_dir=evaluate_results/libero/anchorwam
```

Each episode starts with 30 settling steps; the policy executes 10 of the 32 predicted steps per call, and the
step limit is 400 (Spatial, Object, Goal) or 700 (Long). The LIBERO success rate is the mean over the four suites.
`+MULTIRUN.workers_per_gpu` runs several model workers per GPU. `+MULTIRUN.trials_per_unit` splits each task into
units of that many trials. Results are resumable, so a stopped run continues where it left off.

Each worker loads the T5 text encoder. To run more workers per GPU, precompute the instruction embeddings once
(one instruction per line in `prompts.txt`) and run the workers without the text encoder:

```bash
python scripts/precompute_prompts.py --prompts prompts.txt --out data/text_embeds_cache/libero
# then add: model.load_text_encoder=false +EVALUATION.text_cache_dir=data/text_embeds_cache/libero
```

<a name="libero-plus"></a>

### 🎮 LIBERO-Plus

1. Install [LIBERO-Plus](https://github.com/sylvestf/LIBERO-plus) in its own environment.
2. Apply the patch:

   ```bash
   cd <LIBERO-plus> && git apply <AnchorWAM>/patches/libero_plus.patch
   ```

   The patch does the following:
   - With `LIBERO_PLUS_FIX_LANG=1`, it strips the perturbation suffixes that some task names leak into the
     language instruction.
   - It loads init states with `weights_only=False`.
   - It keeps its config in `~/.libero_plus`, so it does not clash with LIBERO.
   - It replaces `np.float_` for NumPy 2.
3. Run the evaluation:

   ```bash
   export LIBERO_CONFIG_PATH=$HOME/.libero_plus LIBERO_PLUS_FIX_LANG=1 MUJOCO_GL=egl PYOPENGL_PLATFORM=egl
   python experiments/libero/run_libero_manager.py \
     task=libero_anchorwam ckpt=checkpoints/anchorwam_libero/weights.pt seed=1 \
     EVALUATION.compile_action_infer=true EVALUATION.num_trials=1 +EVALUATION.libero_plus=true +EVALUATION.save_video=false \
     MULTIRUN.num_gpus=8 +MULTIRUN.workers_per_gpu=2 \
     EVALUATION.output_dir=evaluate_results/libero_plus/anchorwam
   ```

Each LIBERO-Plus task is one perturbed initial configuration, evaluated once; the success rate is aggregated over
all 10,030 tasks (`Pooled success rate` in the summary), not averaged over suites. To
evaluate a subset, pass `MULTIRUN.task_file=<file>` with one `suite,task_id` per line.

<a name="robocasa"></a>

### 🎮 RoboCasa

The evaluation runs in two parts:

- The policy server runs in the `fastwam` environment on the GPU.
- The simulator clients run in the RoboCasa environment.

The protocol follows Cosmos Policy:

- 24 tasks, 50 trials each.
- Five fixed kitchen layouts and object split `B`.
- 10 settling steps, then the task's official horizon.
- 16 of the 32 predicted steps are executed per inference.
- The success rate is aggregated over all episodes.

```bash
FASTWAM_PY=<fastwam env>/bin/python ROBOCASA_PY=<robocasa env>/bin/python \
CKPT=checkpoints/anchorwam_robocasa/weights.pt OUT=evaluate_results/robocasa/anchorwam \
bash experiments/robocasa/launch_eval.sh
python experiments/robocasa/summarize.py evaluate_results/robocasa/anchorwam
```

<a name="repository-structure"></a>

## 🗂️ Repository Structure

```text
AnchorWAM/
├── assets/        # Figures
├── checkpoints/   # Weight download guide and locally downloaded weights
├── configs/       # Hydra configs: base, data (policy inputs/outputs), model, task
├── experiments/   # LIBERO / LIBERO-Plus and RoboCasa evaluation
├── patches/       # Fixes for LIBERO-Plus
├── scripts/       # Optional T5 cache of evaluation instructions
└── src/fastwam/   # Model
```

<a name="citation"></a>

## 📚 Citation

If you use AnchorWAM in your research, please cite our paper:

```bibtex
@article{huang2026anchorwam,
  title   = {AnchorWAM: Imagining Key Events for Faster and Reliable Robotic Manipulation},
  author  = {Huang, Jiaming and He, Sicheng and Chen, Sunlai and Jiang, Haoyi and Lu, Qi and Pan, Yi and Zou, Zhewen and Yu, Qiuting and Zhang, Jun and Zhang, Wenqi and Zhang, Xuhong and Zhang, Jie and Wang, Zeke},
  journal = {arXiv preprint arXiv:2612.42918},
  year    = {2026}
}
```

## 🙏 Acknowledgements and License

This repository is derived from [Fast-WAM](https://github.com/yuantianyuan01/FastWAM) (MIT License). It also uses
[LIBERO](https://github.com/Lifelong-Robot-Learning/LIBERO), [LIBERO-Plus](https://github.com/sylvestf/LIBERO-plus),
[RoboCasa](https://github.com/robocasa/robocasa), and the evaluation protocol of
[Cosmos Policy](https://github.com/NVlabs/cosmos-policy).
See [LICENSE](./LICENSE); third-party code and files keep their original license headers.
