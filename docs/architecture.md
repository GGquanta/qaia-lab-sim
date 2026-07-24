# 架构说明

## 1. 流水线

```
场景数据（公开 / 合成）
    → QUBO / Ising 编码
    → Solver 协议（可插拔）
    → 指标与 CSV
    → 阶段验收（roadmap）
```

场景规格文档描述「求解什么、如何验收」；编码与求解实现允许后续替换，只要保持接口与指标可比。

## 2. 模块划分

| 模块 | 路径 | 职责 |
|------|------|------|
| 场景编码 | `src/qaia_lab_sim/qubo/` | 模块度、机组组合、风光调度 QUBO |
| 求解注册表 | `src/qaia_lab_sim/solvers/registry.py` | 按名称调度后端；支持 `register_solver` |
| 推荐后端 | `solvers/simcim.py` | 可选 SimCIM；失败时回退并记录说明 |
| 基线 | `solvers/neal_solver.py`、`numpy_cim.py`、`baselines.py` | Neal、NumPy CIM-like、Louvain、PuLP |
| 数据 I/O | `src/qaia_lab_sim/data_io/` | JSON 场景与合成交通快照 |
| 实验入口 | `experiments/*/run.py` | 读配置 → 编码 → 求解 → 写结果 |

## 3. Solver 协议

统一结果类型 `SolveResult`：`spins`、`binary`、`energy`、`elapsed_ms`、`solver`、`backend_note`。

注册名称（可扩展）：

- `simcim`：文档中的**推荐研究路径**（可选依赖）
- `neal`：模拟退火对照
- `numpy_cim`：无额外重依赖的 CIM-like 回退

**架构约束**：业务代码应依赖 `solve_ising` / `solve_qubo` 或 `get_solver`，不得写死某一商业框架 API。新增后端时：

1. 实现 `(J, h, **params) -> (spins, note)`
2. 调用 `register_solver(name, fn)` 或加入注册表
3. 在对应实验文档中补充对照说明

## 4. 规模护栏

- 单块耦合矩阵建议 N ≤ 100
- SimCIM `batch_size` 建议 ≤ 16（显存紧张时降至 8）
- 默认迭代：`n_iter = 1000`（轻量回退可更小）

## 5. 配置

`configs/default.yaml` 控制场景规模、惩罚系数与求解器列表。推荐在具备 CUDA 的环境将 `simcim` 加入 `solvers`；默认骨架使用 `neal` + `numpy_cim`，保证家用 CPU 亦可复现。
