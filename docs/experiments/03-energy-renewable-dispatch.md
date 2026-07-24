# 实验 03：能源 · 风光预测驱动微网调度

## 1. 业务抽象

在风光功率预测及不确定带下，联合决策少量常规机组启停与储能充/放电离散动作，使成本可控并维持功率平衡。与电力场景（纯 UC）的差异在于：**显式建模预测保守折减与储能二进制动作**。

## 2. 数学形式

变量布局：

1. 热机启停：\(n_{\mathrm{units}}\times T\)
2. 储能充电：\(T\)
3. 储能放电：\(T\)

可再生侧默认使用 \(\hat{P}(1-\delta)\) 作为保守可用出力（\(\delta\) 为不确定比例）。充放电互斥以惩罚项软约束。

主指标：

- 总成本（含储能动作代价）
- 功率平衡间隙
- 所用保守可再生均值（留痕）

## 3. 数据

- 入库场景：`data/energy/scenario_default.json`
- 曲线为合成「风光状」预测与负荷，便于开放协作
- 公开采样头：`data/energy/public_samples/rts_gmlc_load_renewable_dayahead_24h.csv`（RTS-GMLC 日前负荷/风/光 24 时段聚合；另见 NSRDB / OPSD 线索于 [datasets/README.md](../datasets/README.md)）

## 4. 对照设计

| 方法 | 角色 |
|------|------|
| Neal / numpy_cim / simcim | 启发式求解 |
| \(\delta=0\) 确定性重跑 | 不确定性敏感性对照（P3 深化） |

## 5. 阶段目标（对应 roadmap P3）

- 默认 \(\delta=0.15\) 下完成多求解器跑通
- 记录 provenance 与配置，支持第三方复现

## 6. 入口

```bash
python experiments/energy/run.py
```
