# 电力数据

## 已入库

| 文件 | 说明 |
|------|------|
| `scenario_default.json` | 4 机 × 8 时段微型机组组合场景（合成，RTS 风格缩放） |
| `public_samples/rts_gmlc_gen_sample_head.csv` | **公开** RTS-GMLC `gen.csv` 前 8 台常规机组关键列 |

字段（默认场景）：`load`、`renewable`、`unit_pmax`、`unit_cost_on`、`unit_cost_mw`、`lambda_balance`、`seed`。

默认场景来源说明见 JSON 内 `provenance`。不含真实调度机构 SCADA。公开采样头用于对照真实测试系统字段与量级。

## 公开数据集线索

1. **RTS-GMLC**（推荐）  
   - 仓库：https://github.com/GridMod/RTS-GMLC  
   - 机组表：`RTS_Data/SourceData/gen.csv`  
   - 许可：上游 README「DATA USE DISCLAIMER AGREEMENT」（NREL/DOE；保留声明、出版物致谢）  
   - 本仓库样本：`public_samples/rts_gmlc_gen_sample_head.csv`

2. IEEE Reliability Test System（RTS）系列文献与经典参数表 — 见 [docs/references.md](../../docs/references.md)

```bash
python scripts/fetch_datasets.py --dataset rts-gmlc-gen-sample-head --out data/power/raw
```
