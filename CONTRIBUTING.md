# 贡献指南

欢迎以共同研究方式改进场景规格、数据集说明、求解后端与对照实验。请先阅读 [docs/SPEC.md](docs/SPEC.md) 与 [docs/ai-collaboration/README.md](docs/ai-collaboration/README.md)。

## 流程（规范驱动）

1. **对齐问题**：确认改的是哪个场景 / 阶段（见 `docs/roadmap.md`）
2. **更新规格**：修改 `docs/SPEC.md` 或 `docs/experiments/*.md`
3. **实现**：编码、求解器或脚本的最小变更
4. **验证**：跑通相关 `experiments/*/run.py`，检查 `results/` 输出
5. **回写**：补充实验说明、数据集 provenance 或参考文献

使用 AI 辅助时，请遵循 [docs/ai-collaboration/workflow.md](docs/ai-collaboration/workflow.md)。

## 提交建议

- 提交信息使用简明动宾结构（中文或英文均可，保持仓库内一致）
- 勿提交 `.env`、大体量 `data/*/raw/`、本地 `results/*.csv`（样例除外）
- 勿加入含真实业务隐私的轨迹或调度日志

## 新增求解后端

1. 实现 `(J, h, **params) -> (spins: np.ndarray, note: str)`
2. 通过 `qaia_lab_sim.solvers.registry.register_solver` 注册，或加入注册表
3. 在架构文档与相关实验文档中说明依赖与适用范围
4. 保证在缺少可选依赖时，默认安装仍可运行其他后端

## 行为准则

- 讨论聚焦问题定义、指标与可复现证据
- 对框架偏好保持开放：场景目标优先于工具品牌
