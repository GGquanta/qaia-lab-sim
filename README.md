# qaia-lab-sim

面向交通、电力、能源领域的**量子退火启发式算法（Quantum Annealing Inspired Algorithms，QAIA）经典仿真**协作研究仓库。目标是在家用计算机的 GPU / CPU 环境上，建立可复现的场景建模、求解对照与实验记录流程，支撑对外交流与共同研究。

本仓库强调：

- **场景与任务目标优先**：先把问题、指标与阶段验收写清楚
- **求解栈可替换**：推荐路径可记录为 SimCIM，但不在架构上强制绑定任一框架
- **公开数据与可复现实验**：小体积数据入库；三场景均在 `data/*/public_samples/` 提供公开采样头，大体量语料见 [docs/datasets/README.md](docs/datasets/README.md)

## 快速开始

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .

python experiments/traffic/run.py
python experiments/power/run.py
python experiments/energy/run.py
```

指标 CSV 输出至 `results/`。

### 可选：SimCIM（推荐研究路径）

在 Linux / Windows + NVIDIA CUDA 环境可尝试安装 MindSpore Quantum 等依赖后，将 `configs/default.yaml` 中各场景 `solvers` 改为包含 `simcim`。若不可用，注册表会回退到 `numpy_cim` 并在结果中留下说明。

```bash
pip install -e ".[simcim]"
# 另按所选发行版文档安装 MindSpore Quantum（可选，非硬依赖）
```

macOS / 无 CUDA 环境可用 `neal` 与 `numpy_cim` 完成功能验证与对照。

## 场景一览

| 场景 | 问题抽象 | 入口 | 规格 |
|------|----------|------|------|
| 交通 | 多车相似度图 → 模块度社区发现 | `experiments/traffic/run.py` | [docs/experiments/01-traffic-modularity.md](docs/experiments/01-traffic-modularity.md) |
| 电力 | 微型机组组合（Unit Commitment） | `experiments/power/run.py` | [docs/experiments/02-power-unit-commitment.md](docs/experiments/02-power-unit-commitment.md) |
| 能源 | 风光预测驱动的微网离散调度 | `experiments/energy/run.py` | [docs/experiments/03-energy-renewable-dispatch.md](docs/experiments/03-energy-renewable-dispatch.md) |

## 文档导航

| 文档 | 说明 |
|------|------|
| [docs/SPEC.md](docs/SPEC.md) | 研究规格、边界与成功标准 |
| [docs/architecture.md](docs/architecture.md) | 流水线与可插拔求解架构 |
| [docs/roadmap.md](docs/roadmap.md) | 阶段性目标与验收 |
| [docs/datasets/README.md](docs/datasets/README.md) | 数据集策略与公开数据来源 |
| [docs/references.md](docs/references.md) | 公开文献与资料 |
| [docs/ai-collaboration/](docs/ai-collaboration/) | 规范驱动的 AI 协同开发 |
| [AGENTS.md](AGENTS.md) | Agent 必读约定 |
| [CONTRIBUTING.md](CONTRIBUTING.md) | 贡献指南 |

## 非目标

- 不承诺相对商用混合整数规划（Mixed Integer Programming，MIP）或退火真机的「量子优势」
- 不覆盖生产级千机机组组合或全城实时交通管制
- 不绑定单一 GPU 型号或单一求解框架

## 许可证

Apache License 2.0，见 [LICENSE](LICENSE)。
