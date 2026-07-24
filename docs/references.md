# 参考文献与公开资料

下列条目用于支撑场景建模与算法选型讨论。数值结果均为**公开文献参照**，不构成本仓库验收承诺。

## 算法与 QAIA

1. Zeng et al., Communications Physics, 2024 — QAIA 族（含 SimCIM 等）在中等规模组合优化基准上的表现。
2. MindSpore Quantum 文档 — QAIA / SimCIM 接口说明（可选软件栈）。
3. Negre et al., 相关模块度 / 社区发现量子退火编码工作（图划分经典路径）。

## 电力系统与机组组合

1. IEEE Reliability Test System（RTS）系列公开测试系统 — 机组参数与负荷研究常用参照。
2. **RTS-GMLC**（Grid Modernization Lab Consortium）— https://github.com/GridMod/RTS-GMLC ；本仓库电力/能源 `public_samples/` 截取自其 `SourceData` 与日前时序（须遵守上游 NREL/DOE 数据使用声明并致谢）。
3. Maastricht University 等相关工作中关于 UC 约束的 unbalanced penalization 思路（2025 前后电力优化文献）。
4. 混合 Benders / 分解类量子—经典机组组合预印本（例如 arXiv 上 2025 年前后 UC + 退火主问题讨论）— 千机间隙数字仅作远期参照。

## 交通与数据

1. U.S. DOT ITS DataHub — Safety Pilot Model Deployment（SPMD）Basic Safety Message 公开数据门户（https://data.transportation.gov/ ；[catalog 条目](https://catalog.data.gov/dataset/safety-pilot-model-deployment-data)）。
2. **Connected Vehicle Pilot Sandbox** — https://github.com/usdot-its-jpo-data-portal/sandbox ；`sample/` 含公开 BSM JSON；本仓库交通 `public_samples/` 取自 WYDOT filtered BSM 单条样例。
3. 图社区发现经典算法：Louvain 方法及其 NetworkX / python-louvain 实现。

## 能源时序（可选扩展）

1. NREL NSRDB — https://nsrdb.nrel.gov/
2. NREL Wind Toolkit — https://www.nrel.gov/grid/wind-toolkit.html
3. Open Power System Data time_series — https://data.open-power-system-data.org/time_series/

## 工具

1. D-Wave Ocean `neal` — 模拟退火采样器（经典对照）。
2. PuLP + CBC — 小规模混合整数规划参照。

## 使用说明

- 引用时请核对最新版本与 DOI / 门户页面。
- 将外部数据引入本仓库前，确认许可允许科研再分发；大文件不要直接提交，改用 `scripts/fetch_datasets.py`。
