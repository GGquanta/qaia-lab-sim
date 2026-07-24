# 交通数据

## 已入库

| 文件 | 说明 |
|------|------|
| `sample_snapshot.json` | 合成编队快照的字段样例头（12 车示意） |
| `spmd_sample_head.csv` | 合成 BSM 风格字段头（非实测） |
| `public_samples/cvpilot_wydot_bsm_sample.json` | **公开** CV Pilot Sandbox 单条 BSM |
| `public_samples/cvpilot_wydot_bsm_sample_head.csv` | 由上导出的 lat/lon/speed/heading 等 |

实验默认通过 `qaia_lab_sim.data_io.generate_traffic_snapshot` 在内存生成可复现快照；公开样本用于字段对齐，不替代编队标注主实验。

## 公开数据集线索

1. **Connected Vehicle Pilot Sandbox**（小样本友好）  
   - 仓库：https://github.com/usdot-its-jpo-data-portal/sandbox  
   - 样例路径：`sample/wydot-filtered-bsm-schemaVersion6.json` 等  
   - 本仓库已 vendoring 上述单条样例至 `public_samples/`

2. **Safety Pilot Model Deployment (SPMD)**  
   - 门户：https://data.transportation.gov/（检索 Safety Pilot Model Deployment）  
   - 目录页：https://catalog.data.gov/dataset/safety-pilot-model-deployment-data  
   - 用途：大规模历史 BSM；完整库体积大，落盘至 `data/traffic/raw/`（不提交 git）

```bash
python scripts/fetch_datasets.py --dataset cvpilot-wydot-bsm-sample --out data/traffic/raw
```
