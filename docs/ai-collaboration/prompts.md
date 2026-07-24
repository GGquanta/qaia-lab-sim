# 常用提示模板

可直接复制到对话中，按需替换尖括号内容。

## 1. 消歧（先不改代码）

```
先不要改代码。阅读 docs/SPEC.md 与 docs/experiments/<场景>.md。
针对 <问题> 给出 2–3 个互斥选项（A/B/C），每项注明对指标与依赖的影响。
等我选择后再更新规格。
```

## 2. 规格变更

```
请把以下决策写进文档（仍不改代码）：
- 场景：<交通|电力|能源>
- 决策：<……>
- 验收：<……>
更新 docs/experiments/<文件> 与必要时的 docs/roadmap.md。
```

## 3. 实现

```
规格已确认。请按 docs/experiments/<文件> 实现最小变更。
约束：保持 solvers 注册表可扩展；默认安装不强制 SimCIM。
完成后运行 python experiments/<场景>/run.py 并汇报结果路径。
```

## 4. 新增求解后端

```
请新增求解后端 <名称>：实现 (J,h,**params)->(spins, note)，注册到 registry，
并在 docs/architecture.md 补充依赖说明。缺少依赖时应友好失败或回退，不破坏 neal/numpy_cim。
```

## 5. 复现检查

```
以干净虚拟环境安装 pip install -e .，依次运行三场景入口，
确认 CSV 字段含 scenario,solver,metric,value,n_vars,elapsed_ms,seed。
扫描文档是否出现需脱敏的单位/企业/人物信息。
```
