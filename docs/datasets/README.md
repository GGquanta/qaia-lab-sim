# 数据集管理

## 策略

| 类型 | 处理方式 |
|------|----------|
| 小体积合成 / 缩放参数（通常 < 1 MB） | 直接纳入 `data/` 并版本管理 |
| 公开集**采样头**（本仓库 `public_samples/`） | 入库；附 `.provenance.json`（来源 URL、变换说明、sha256） |
| 大体量公开集完整库 | 仅保留线索与下载指引；用 `scripts/fetch_datasets.py` 落盘至 `data/*/raw/`（gitignore） |
| 私有业务数据 | **禁止入库** |

## 目录

| 路径 | 内容 |
|------|------|
| `data/traffic/` | 合成快照样例 + `public_samples/`（CV Pilot BSM 公开样本） |
| `data/power/` | 微型 UC 默认 JSON + `public_samples/`（RTS-GMLC 机组参数头） |
| `data/energy/` | 风光调度默认 JSON + `public_samples/`（RTS-GMLC 日前负荷/风光 24h） |
| `data/*/raw/` | 可选完整/较大下载落盘（不提交） |

主实验默认仍使用合成场景与内存生成器；公开样本用于字段对齐、许可演练与协作演示，**不构成**默认求解输入。

## 公开数据集线索（三场景）

### 交通

| 线索 | 门户 / 仓库 | 用途 | 本仓库样本 |
|------|-------------|------|------------|
| **Connected Vehicle Pilot Sandbox**（推荐小样本） | [usdot-its-jpo-data-portal/sandbox](https://github.com/usdot-its-jpo-data-portal/sandbox)（`sample/` 含 BSM JSON） | 真实 BSM 字段结构校验 | `data/traffic/public_samples/cvpilot_wydot_bsm_sample.*` |
| **Safety Pilot Model Deployment (SPMD)** | [data.transportation.gov](https://data.transportation.gov/)（检索 Safety Pilot Model Deployment）；[catalog.data.gov 条目](https://catalog.data.gov/dataset/safety-pilot-model-deployment-data) | 大规模历史 BSM / 轨迹 | 完整库需人工下载；体积可能很大，勿提交 |
| 合成编队快照 | 本仓库生成器 | 带 `convoy_ids` 标注的主实验数据 | `sample_snapshot.json`、`spmd_sample_head.csv`（合成字段头） |

说明：SPMD 部分历史 S3 直链可能失效，以门户当前页面为准；CV Pilot Sandbox 提供稳定的单条公开样例，适合入库。

### 电力（机组组合参数）

| 线索 | 门户 / 仓库 | 用途 | 本仓库样本 |
|------|-------------|------|------------|
| **RTS-GMLC**（IEEE RTS-96 现代化公开测试系统） | [GridMod/RTS-GMLC](https://github.com/GridMod/RTS-GMLC) | 机组 `PMax`/`PMin`、启停相关参数等 | `data/power/public_samples/rts_gmlc_gen_sample_head.csv`（8 机列子集） |
| IEEE RTS 系列文献 | 见 [references.md](../references.md) | 经典测试系统参照 | 默认实验仍用缩放合成 `scenario_default.json` |

许可要点（RTS-GMLC）：NREL/DOE 数据使用声明允许免费使用、复制与分发，**须保留声明全文**，并在由此产生的出版物中致谢 DOE/NREL/ALLIANCE。完整声明见上游 README「DATA USE DISCLAIMER AGREEMENT」。

### 能源（负荷 / 风光时序）

| 线索 | 门户 / 仓库 | 用途 | 本仓库样本 |
|------|-------------|------|------------|
| **RTS-GMLC 日前时序** | 同上仓库 `RTS_Data/timeseries_data_files/{Load,WIND,PV}/` | 区域负荷与风光日前曲线 | `data/energy/public_samples/rts_gmlc_load_renewable_dayahead_24h.csv`（2020-01-01 共 24 时段聚合） |
| NREL NSRDB / Wind Toolkit | [NSRDB](https://nsrdb.nrel.gov/)、[Wind Toolkit](https://www.nrel.gov/grid/wind-toolkit.html) | 更高分辨率气象驱动可再生出力 | 未默认捆绑；引入时须写 provenance |
| Open Power System Data | [time_series](https://data.open-power-system-data.org/time_series/) | 欧洲等公开电力时序 | 未默认捆绑；引入时须写 provenance |

## 已入库公开采样头一览

| 文件 | 场景 | 约体积 | 说明 |
|------|------|--------|------|
| `data/traffic/public_samples/cvpilot_wydot_bsm_sample.json` | 交通 | ~4 KB | 单条公开 BSM JSON |
| `data/traffic/public_samples/cvpilot_wydot_bsm_sample_head.csv` | 交通 | <1 KB | 由上扁平化的轨迹点（含 pathHistory） |
| `data/power/public_samples/rts_gmlc_gen_sample_head.csv` | 电力 | <1 KB | 8 台常规机组关键列 |
| `data/energy/public_samples/rts_gmlc_load_renewable_dayahead_24h.csv` | 能源 | ~1 KB | 负荷合计 + 风/光合计，24 时段 |

每个样本旁有同名 `*.provenance.json`。

## 下载 / 暂存脚本

```bash
python scripts/fetch_datasets.py --list
# 将已入库样本复制到 raw/ 并写 provenance（演示工作流）
python scripts/fetch_datasets.py --dataset cvpilot-wydot-bsm-sample --out data/traffic/raw
python scripts/fetch_datasets.py --dataset rts-gmlc-gen-sample-head --out data/power/raw
python scripts/fetch_datasets.py --dataset rts-gmlc-load-renewable-24h --out data/energy/raw
# 可选：从上游重新拉取并截断（需网络）
python scripts/fetch_datasets.py --dataset rts-gmlc-gen-sample-head --refresh --out data/power/raw
```

完整 SPMD / 全年 RTS 时序请按各门户条款自行获取，**不要**提交多 GB 原始文件。
