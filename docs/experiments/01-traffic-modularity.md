# 实验 01：交通 · 多车编队社区发现

## 1. 业务抽象

同一时空快照下的多辆网联车，依据位置、速度、航向构建相似度图。协同行驶（编队）在图上表现为高模块度子图。任务是识别可能的编队簇，并与合成标注对照。

## 2. 数学形式

将二社区模块度最大化转化为 Ising 能量最小化（常见模块度 → 自旋编码）。惩罚项 λ 用于调节划分平衡。

主指标：

- 模块度 Q
- 编队检测 F1（以合成 `convoy_ids` 为参考）
- 单快照求解时延（毫秒）

## 3. 数据

- **默认**：进程内合成快照（`generate_traffic_snapshot`），seed 可复现
- **样例头**：`data/traffic/sample_snapshot.json`
- **可选公开集**：CV Pilot Sandbox 单条 BSM 已入库 `data/traffic/public_samples/`；完整 SPMD 见 [datasets/README.md](../datasets/README.md) 与 `scripts/fetch_datasets.py`

## 4. 对照设计

| 方法 | 角色 |
|------|------|
| Louvain | 经典社区发现基线 |
| Neal | 模拟退火对照 |
| numpy_cim / simcim | QAIA 风格路径（后者可选） |

## 5. 阶段目标（对应 roadmap P1）

- N ≤ 60 的合成图上完成多求解器对照
- 输出 `results/traffic_*.csv`
- 记录配置与 seed，使第三方可复现

## 6. 入口

```bash
python experiments/traffic/run.py
```
