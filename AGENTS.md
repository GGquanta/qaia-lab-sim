# Agent 协作约定

本文件供人类协作者与 AI Agent 共同遵守。目标是**规范驱动开发**：先改规格，再改代码；保持可复现与脱敏。

## 必读顺序

1. [README.md](README.md) — 定位与快速开始
2. [docs/SPEC.md](docs/SPEC.md) — 边界与成功标准
3. [docs/roadmap.md](docs/roadmap.md) — 当前阶段目标
4. 相关 [docs/experiments/](docs/experiments/) 场景说明
5. [docs/architecture.md](docs/architecture.md) — 可插拔求解约束
6. [docs/ai-collaboration/](docs/ai-collaboration/) — 协作流程

## 红线

1. **脱敏**：不引入特定单位、企业、人物名称或内部项目编号；示例数据保持合成或公开来源。
2. **不锁死求解栈**：不得删除 `Solver` 注册表或把某一框架写成唯一实现；推荐路径可写在文档中。
3. **可复现**：改实验须保留 seed、配置路径、指标 CSV 字段稳定性（新增字段可以，随意改名需同步文档）。
4. **规格先行**：行为、接口、验收变更 → 先更新 `docs/SPEC.md` 与对应实验文档 → 再改代码。
5. **规模诚实**：不把文献中的大规模优势数字写成仓库承诺。

## 实现偏好

- 小步修改；优先扩展 `register_solver` 与场景文档，而非大范围重写
- 新场景：先加 `docs/experiments/`，再加 `data/` 与 `experiments/*/run.py`
- 依赖：默认保持轻量；重依赖放入 optional extras

## 验证

在仓库根目录：

```bash
pip install -e .
python experiments/traffic/run.py
python experiments/power/run.py
python experiments/energy/run.py
```

完成后回写：更新 roadmap 勾选说明或实验笔记（若本次变更影响验收）。
