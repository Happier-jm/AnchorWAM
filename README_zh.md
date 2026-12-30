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

![AnchorWAM 示意图：锚点 token 想象下一个关键事件；远离关键事件时步长更大，抓取和释放附近保持原始节奏。](assets/figures/teaser.webp)

*讲解视频和真机结果见[项目主页](https://happier-jm.github.io/AnchorWAM-page/)。*

<a name="overview"></a>

## 🌟 概览

**找到关键事件，想象下一个关键事件；在关键事件之间走得快，在关键事件附近走得稳。**

世界动作模型（WAM）按演示数据的固定节奏想象和执行，接近抓取或释放时也没有明确的目标。AnchorWAM 围绕关键事件（抓取、释放、接触起点）同时组织动作的**节奏**和**目标**：*锚点感知的渐进加速*在远离关键事件处采用更大的步长，在关键事件附近保持原始节奏；*锚点 token* 预测下一个关键帧，引导动作专家朝它运动。推理时 AnchorWAM 不生成未来帧，也不运行教师编码器。

论文报告：LIBERO 成功率 **97.80%**；LIBERO-Plus 和 RoboCasa 分别提升 **10.37 和 8.25 个百分点**；每个成功回合的模型调用次数减少 **23.7%–35.3%**；真机上完成时间从 **40.1 秒缩短到 26.3 秒**，成功率从 **75% 提高到 90%**。

<a name="abstract"></a>

## 📝 摘要

世界动作模型（WAM）联合学习未来帧和动作，但它们按演示数据的固定节奏想象和执行，接近抓取或释放时缺少明确的目标。我们发现，任务成功率对这类关键事件附近的动作最敏感：对一次执行进行加速，如果这次执行包含关键事件，失败率上升 9.4 个百分点，否则只上升 1.7 个百分点。基于这一发现，我们提出 AnchorWAM，用关键事件同时决定执行的节奏和动作的目标。第一，锚点感知的渐进加速在远离关键事件处以更大间隔采样训练目标，在关键事件附近保持原始节奏，使动作所需的控制步数更少。第二，锚点 token 预测下一个关键帧的视觉特征，并同时作为未来帧预测和动作专家的条件，引导动作朝它接近。两者结合使执行更快、更可靠，且推理时不需要生成未来帧，也不需要教师编码器。在 LIBERO、LIBERO-Plus 和 RoboCasa 上，AnchorWAM 将每个成功回合的模型调用次数减少 23.7%–35.3%；LIBERO 成功率达到 97.80%，LIBERO-Plus 和 RoboCasa 分别提升 10.37 和 8.25 个百分点。在真机上，完成时间从 40.1 秒降到 26.3 秒（缩短 34.4%），成功率从 75% 提高到 90%。

<a name="method"></a>

## 🧠 方法

![AnchorWAM 方法概览：(a) 一个回合中的锚点感知渐进加速；(b) 位于视频专家和动作专家之间的锚点 token。](assets/figures/overview.webp)

*AnchorWAM 方法概览。(a) 步长随与下一个关键帧的距离增大，接近关键帧时回到原始节奏。(b) 锚点 token 预测下一个关键帧的特征，动作专家通过注意力读取它们。*

<a name="1-anchor-aware-progressive-acceleration"></a>

### ⏩ 1. 锚点感知的渐进加速

训练目标在**远离关键事件处以更大间隔采样**，在**关键事件附近保持原始节奏**。未来帧和动作沿同一条重采样后的时间线，因此自由运动所需的控制步数更少，抓取和释放仍保持精度。

<a name="2-anchor-tokens"></a>

### 🎯 2. 锚点 token

可学习的 token 与当前帧和指令一起编码，**预测下一个关键帧的视觉特征**。未来帧预测和动作专家通过注意力读取这些 token，从而引导动作朝下一次抓取或释放接近。

<a name="3-inference"></a>

### ⚡ 3. 推理

推理时 AnchorWAM **不生成未来帧，也不运行教师编码器**。它的重规划间隔与 Fast-WAM 相同，因此回合变短会直接带来更少的模型调用。

<a name="result"></a>

## 📊 结果

<a name="overall-performance"></a>

### 🏆 总体性能

以下结果来自**论文表 1**。Fast-WAM 和 AnchorWAM 在同一流程下评测；其他方法仅供参考，其结果来自已发表的工作，训练数据和设置不同。

| 成功率 (%) | LIBERO 平均 | LIBERO Long | LIBERO-Plus 平均 | LIBERO-Plus Long | RoboCasa Kitchen24 |
| --- | --- | --- | --- | --- | --- |
| OpenVLA-OFT | 97.1 | 94.5 | 69.6 | – | 33.1\* |
| π₀ | 94.2 | 85.2 | 53.6 | – | 62.5 |
| GR00T-N1 | 94.3 | 89.6 | – | – | 49.6 |
| GR00T-N1.5 | 86.5 | 76.0 | 66.3 | – | 64.1 |
| LingBot-VA | 98.5 | 96.4† | 69.5‡ | – | – |
| Fast-WAM† | 97.20 | 95.20 | 70.04 | 59.83 | 71.50 |
| **AnchorWAM（本文）** | **97.80** | **96.60** | **80.41** | **76.18** | **79.75** |

*\* 由 Pri4R 复现；† 由我们评测；‡ 由 ZimaBlue 报告。*

<a name="efficiency"></a>

### ⏱️ 效率

每个回合的控制步数和模型调用次数，对全部回合取平均（论文表 2）。两种方法在 LIBERO-Plus 上每次调用执行 10 步，在 RoboCasa 上执行 16 步。

| 每回合 | LIBERO-Plus 步数 | LIBERO-Plus 调用次数 | RoboCasa 步数 | RoboCasa 调用次数 |
| --- | --- | --- | --- | --- |
| Fast-WAM | 262.1 | 26.51 | 355.3 | 22.73 |
| **AnchorWAM** | **191.1** | **19.47** | **252.9** | **16.31** |
| 变化 | −27.1% | −26.5% | −28.8% | −28.2% |

---

<a name="installation"></a>

## 🛠️ 安装

<a name="clone"></a>

### 📥 克隆仓库

```bash
git clone https://github.com/ZJU-OmniAI/AnchorWAM.git
cd AnchorWAM
```

<a name="install-the-environment"></a>

### ⚙️ 安装环境

```bash
conda create -n fastwam python=3.10 -y
conda activate fastwam
pip install -U pip
pip install torch==2.7.1+cu128 torchvision==0.22.1+cu128 --extra-index-url https://download.pytorch.org/whl/cu128
pip install -e .
pip install scipy
```

仿真器使用各自的环境：

- **LIBERO**：安装 [LIBERO](https://github.com/Lifelong-Robot-Learning/LIBERO) 和 `mujoco==3.3.2`。
- **LIBERO-Plus**：单独的环境，安装 [LIBERO-Plus](https://github.com/sylvestf/LIBERO-plus) 并打上 `patches/libero_plus.patch`（见 [LIBERO-Plus](#libero-plus)）。
- **RoboCasa**：单独的环境，按 [RoboCasa](https://github.com/robocasa/robocasa) 的说明安装 robosuite 1.5 和 RoboCasa（含厨房资源）。

<a name="prepare-checkpoints"></a>

### 📦 准备权重

按 [checkpoints/README.md](checkpoints/README.md) 下载 AnchorWAM 权重：

```text
checkpoints/
├── anchorwam_libero/    weights.pt, action_stats.json
└── anchorwam_robocasa/  weights.pt, action_stats.json
```

`action_stats.json` 是策略输入输出的归一化统计量，配置从 `$ANCHORWAM_CKPT_DIR/anchorwam_*/`（默认 `./checkpoints`）读取。Wan2.2 的 VAE 和文本编码器在第一次使用时自动下载：

```bash
export DIFFSYNTH_MODEL_BASE_PATH=$(pwd)/checkpoints
export PYTHONPATH=$(pwd)/src:$(pwd)
```

第一次运行时会从 ModelScope 下载 Wan2.2-TI2V-5B 的 VAE 和 T5 编码器，放到 `checkpoints/Wan-AI/` 和 `checkpoints/DiffSynth-Studio/`（设置 `DIFFSYNTH_DOWNLOAD_SOURCE=huggingface` 可改为从 Hugging Face 下载）。视频专家和动作专家的参数全部来自 `weights.pt`。

<a name="training"></a>

## 🚀 训练

训练和数据处理代码将在之后发布。

<a name="evaluation-and-inference"></a>

## 🤖 评测与推理

<a name="libero"></a>

### 🎮 LIBERO

在 LIBERO 环境中设置 `MUJOCO_GL=egl PYOPENGL_PLATFORM=egl` 后运行：

```bash
python experiments/libero/run_libero_manager.py \
  task=libero_anchorwam ckpt=checkpoints/anchorwam_libero/weights.pt \
  EVALUATION.compile_action_infer=true EVALUATION.num_trials=50 \
  MULTIRUN.num_gpus=8 +MULTIRUN.workers_per_gpu=2 +MULTIRUN.trials_per_unit=10 \
  EVALUATION.output_dir=evaluate_results/libero/anchorwam
```

每个回合开头有 30 步等待；策略每次预测 32 步、执行前 10 步；步数上限为 400（Spatial、Object、Goal）或 700（Long）。LIBERO 成功率取四个套件的平均。`+MULTIRUN.workers_per_gpu` 让每张卡运行多个模型进程，`+MULTIRUN.trials_per_unit` 把每个任务按该数量的回合切分成单元。评测结果可续跑，中断后会从停下的地方继续。

每个进程都会加载 T5 文本编码器。如果想在每张卡上跑更多进程，可以先把指令嵌入算好（`prompts.txt` 每行一条指令），进程就不再加载文本编码器：

```bash
python scripts/precompute_prompts.py --prompts prompts.txt --out data/text_embeds_cache/libero
# 然后在评测命令中加上：model.load_text_encoder=false +EVALUATION.text_cache_dir=data/text_embeds_cache/libero
```

<a name="libero-plus"></a>

### 🎮 LIBERO-Plus

1. 在单独的环境中安装 [LIBERO-Plus](https://github.com/sylvestf/LIBERO-plus)。
2. 打上补丁：

   ```bash
   cd <LIBERO-plus> && git apply <AnchorWAM>/patches/libero_plus.patch
   ```

   补丁做了以下修改：
   - 设置 `LIBERO_PLUS_FIX_LANG=1` 时，去掉部分任务名混入语言指令的扰动后缀。
   - 用 `weights_only=False` 加载初始状态。
   - 配置目录改为 `~/.libero_plus`，避免与 LIBERO 冲突。
   - 替换 NumPy 2 中已移除的 `np.float_`。
3. 运行评测：

   ```bash
   export LIBERO_CONFIG_PATH=$HOME/.libero_plus LIBERO_PLUS_FIX_LANG=1 MUJOCO_GL=egl PYOPENGL_PLATFORM=egl
   python experiments/libero/run_libero_manager.py \
     task=libero_anchorwam ckpt=checkpoints/anchorwam_libero/weights.pt seed=1 \
     EVALUATION.compile_action_infer=true EVALUATION.num_trials=1 +EVALUATION.libero_plus=true +EVALUATION.save_video=false \
     MULTIRUN.num_gpus=8 +MULTIRUN.workers_per_gpu=2 \
     EVALUATION.output_dir=evaluate_results/libero_plus/anchorwam
   ```

LIBERO-Plus 的每个任务是一种扰动后的初始配置，只评测一次；成功率按全部 10,030 个任务汇总（汇总输出中的 `Pooled success rate`），不是四个套件的平均。如果只评测一部分任务，可以传 `MULTIRUN.task_file=<文件>`，文件每行一个 `suite,task_id`。

<a name="robocasa"></a>

### 🎮 RoboCasa

评测分为两部分：

- 策略服务端运行在 `fastwam` 环境中，使用 GPU。
- 仿真客户端运行在 RoboCasa 环境中。

评测协议沿用 Cosmos Policy：

- 24 个任务，每个任务 50 个回合。
- 5 个固定的厨房布局，物体划分为 `B`。
- 先等待 10 步，之后使用各任务的官方步数上限。
- 每次推理预测 32 步，执行前 16 步。
- 成功率按全部回合汇总。

```bash
FASTWAM_PY=<fastwam env>/bin/python ROBOCASA_PY=<robocasa env>/bin/python \
CKPT=checkpoints/anchorwam_robocasa/weights.pt OUT=evaluate_results/robocasa/anchorwam \
bash experiments/robocasa/launch_eval.sh
python experiments/robocasa/summarize.py evaluate_results/robocasa/anchorwam
```

<a name="repository-structure"></a>

## 🗂️ 目录结构

```text
AnchorWAM/
├── assets/        # 图片
├── checkpoints/   # 权重下载说明和本地下载的权重
├── configs/       # Hydra 配置：base、data（策略输入输出）、model、task
├── experiments/   # LIBERO / LIBERO-Plus 和 RoboCasa 评测
├── patches/       # LIBERO-Plus 的修复补丁
├── scripts/       # 可选：评测指令的 T5 缓存
└── src/fastwam/   # 模型
```

<a name="citation"></a>

## 📚 引用

如果 AnchorWAM 对你的研究有帮助，请引用我们的论文：

```bibtex
@article{huang2026anchorwam,
  title   = {AnchorWAM: Imagining Key Events for Faster and Reliable Robotic Manipulation},
  author  = {Huang, Jiaming and He, Sicheng and Chen, Sunlai and Jiang, Haoyi and Lu, Qi and Pan, Yi and Zou, Zhewen and Yu, Qiuting and Zhang, Jun and Zhang, Wenqi and Zhang, Xuhong and Zhang, Jie and Wang, Zeke},
  journal = {arXiv preprint arXiv:2612.42918},
  year    = {2026}
}
```

## 🙏 致谢与许可

本仓库基于 [Fast-WAM](https://github.com/yuantianyuan01/FastWAM)（MIT 许可证），并使用了 [LIBERO](https://github.com/Lifelong-Robot-Learning/LIBERO)、[LIBERO-Plus](https://github.com/sylvestf/LIBERO-plus)、[RoboCasa](https://github.com/robocasa/robocasa) 以及 [Cosmos Policy](https://github.com/NVlabs/cosmos-policy) 的评测协议。许可见 [LICENSE](./LICENSE)；第三方代码和文件保留其原有的许可声明。
