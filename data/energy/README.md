# 能源数据

## 已入库

| 文件 | 说明 |
|------|------|
| `scenario_default.json` | 风光预测驱动微网调度场景（合成） |
| `public_samples/rts_gmlc_load_renewable_dayahead_24h.csv` | **公开** RTS-GMLC 日前负荷/风/光聚合 24 时段 |

字段（默认场景）：`load`、`renewable_forecast`、`uncertainty_scale`、热机参数、`storage_power`、`storage_cost`。

默认曲线为合成「风光状」预测，便于开放协作。公开采样头展示真实测试系统日前曲线形态，默认实验入口仍读 `scenario_default.json`。

## 公开数据集线索

1. **RTS-GMLC 日前时序**（本仓库已截取小头）  
   - Load：`RTS_Data/timeseries_data_files/Load/DAY_AHEAD_regional_Load.csv`  
   - Wind：`.../WIND/DAY_AHEAD_wind.csv`  
   - PV：`.../PV/DAY_AHEAD_pv.csv`  
   - 门户：https://github.com/GridMod/RTS-GMLC  
   - 许可：同电力场景（NREL/DOE 数据使用声明）

2. **NREL NSRDB / Wind Toolkit** — 更高分辨率气象与可再生资源  
   - https://nsrdb.nrel.gov/  
   - https://www.nrel.gov/grid/wind-toolkit.html

3. **Open Power System Data — time_series**  
   - https://data.open-power-system-data.org/time_series/  
   - 引入完整文件前须在本目录补充许可、引用与校验说明

```bash
python scripts/fetch_datasets.py --dataset rts-gmlc-load-renewable-24h --out data/energy/raw
```
