# 实验 02：电力 · 微型机组组合

## 1. 业务抽象

给定负荷与可再生出力，决定少量火电/常规机组在各时段的启停，使运行成本较低并满足功率平衡。连续出力细节可在后续用经典线性规划细化；本期聚焦**二进制承诺**子问题的 QUBO 编码与启发式求解。

## 2. 数学形式

变量 \(x_{i,t}\in\{0,1\}\) 表示机组 \(i\) 在时段 \(t\) 是否开机。目标含启动/运行成本；功率平衡以惩罚项软约束编码（unbalanced penalization 思路）。

主指标：

- 总成本
- 相对 PuLP（CBC）最优成本的相对误差
- 功率平衡间隙 \(\max_t |S_t - L_t| / L_t\)

## 3. 数据

- 入库场景：`data/power/scenario_default.json`（4 机 × 8 时段，RTS 风格缩放合成参数）
- 公开采样头：`data/power/public_samples/rts_gmlc_gen_sample_head.csv`（RTS-GMLC `gen.csv` 子集；见 [datasets/README.md](../datasets/README.md)）
- 不含真实电网 SCADA 或场站私有曲线

## 4. 对照设计

| 方法 | 角色 |
|------|------|
| PuLP + CBC | 小规模最优参照 |
| Neal / numpy_cim / simcim | 启发式路径 |

公开文献中千机规模间隙（例如约 1.63%）仅为**文献参照，非本仓库承诺**。

## 5. 阶段目标（对应 roadmap P2）

- 固定场景上产出对照表
- 文档固化规模护栏与惩罚系数默认值

## 6. 入口

```bash
python experiments/power/run.py
```
