# AGENTS.md — PCB 电子设计技能库使用指引

## 加载顺序（superpower 渐进式）

1. 先读根目录 `SKILL.md`（L1 路由层，60–120 行），只判断任务属于哪一类，**不要**一次性把全文塞进上下文。
2. 按路由表的 grep 线索，按需读取单个 `references/*.md`（L2 深层方法论）或 `skills/<name>/SKILL.md`（L3 具体动作）。
3. 确定性重复任务交给 `scripts/`（L4），模板从 `assets/`（L5）取用。
4. 子技能可引用 `../../references/`，但不依赖"根 SKILL.md 已被读过"。

## 层级职责边界

| 层 | 放什么 | 不放什么 |
|----|--------|----------|
| `SKILL.md` | 触发条件、能力索引、脚本清单、核心原则 | 具体命令细节、长篇方法论 |
| `references/` | 决策树、阶段门禁、证据分级、坑与检查清单 | 可独立安装的能力单元 |
| `skills/` | 可被单独 `npx skills add` 的细粒度能力 | 只有本库内部才有意义的方法论 |
| `scripts/` | 确定性、可重复、带 `--help` 的脚本 | 需要人判断的流程 |
| `assets/` | 可套用的交付清单与模板 | 一次性产物 |

## 领域硬规则

- `.kicad_sch` / `.kicad_pcb` 各有唯一 canonical 活动文件；备份/staging 单独放，promote 前带备份。
- 器件选型未定不要擅自拍板料号；错料比缺料更糟，模糊就问。
- EMC 结论只到 pre-compliance screening，禁止"合规通过"字样；限值必须来自用户提供。
- 数据手册缺失时，引脚级/电气结论只能标"一致性推断"，不得用 verified/confirmed。
- 下单前必须跑 `fab_package_gate.py` 与 `bom_gap_check.py` 的 `--strict` 门禁。

## 门禁（变更本库后 push 前必跑）

```bash
S=../skills-repo-admin/skills/transform-superpower/scripts
python3 $S/audit_architecture.py --repo pcb-design-engineer --strict
python3 $S/audit_readme_gates.py --repo pcb-design-engineer --strict
python3 $S/audit_link_integrity.py --repo pcb-design-engineer --strict
```

## 不做

- 不把设计评审简化为"跑一个分析器 + 总结 finding"。
- 不为凑脚本硬造无人运行的工具；本库脚本都是真实确定性任务。
- 不删除/重命名已发布子技能目录（下游 `skills-lock.json` 依赖路径稳定）。
