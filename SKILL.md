---
name: pcb-design-engineer
description: >-
  PCB 与电子设计技能库：原理图连线与 ERC、PCB 布局审查与 DRC、BOM 物料寻源与量产切换、
  Gerber 制造文件审查，配套设计评审合同、EMC 预兼容分析与确定性齐套门禁。
  触发词："PCB"、"原理图"、"KiCad"、"布局布线"、"GERBER"、"BOM 选型"、"DRC/ERC"、"EMC 检查"、"可制造性"。
agent_created: true
metadata:
  version: 1.0.0
  category: 电子设计
  difficulty: 进阶
  architecture: superpower
---

# PCB 电子设计

> 把 AI 助手变成一名硬件设计搭档：从需求约束出发，画对原理图、审好布局、管住物料，最后用门禁与目视审查把板子送到能下单的状态。

本技能采用 **superpower 架构**：`SKILL.md` 只做路由，深层 playbook 放在 `references/` 中
**按需加载**，细粒度能力放在 `skills/` 子技能，确定性任务交给 `scripts/`，可复用模板放在 `assets/`。

## 何时使用

- 用 KiCad 设计或修改原理图：连线、电源符号、分层子图、ERC 预检
- 在 `.kicad_pcb` 上摆放/布线，并用 `kicad-cli` 跑 DRC、渲染层与检查 3D 干涉
- 需要导出/补齐 BOM，做物料寻源、数据手册核对与量产切换
- 需要生成并目视审查 Gerber 制造文件，判断是否可下单
- 需要对板子做完整设计评审、EMC 预兼容风险分析
- 需要确定性的齐套性门禁，而不是"看起来没问题"

## 能力索引（超级技能路由）

| 任务 | 读取 / 调用 | 关键词（grep 线索） |
|------|------------|---------------------|
| 全流程骨架：需求→原理图→布局→评审→制造→下单 | [references/design-to-fab-flow.md](references/design-to-fab-flow.md) | 六阶段 门禁 交接物 评审合同 误报 canonical 终止条件 |
| EMC 预兼容：18 类风险、证据分级、限值来源 | [references/emc-precompliance.md](references/emc-precompliance.md) | EMC EMI FCC CISPR 去耦 回流 地平面 限值 heuristic |
| BOM→量产：字段体系、数据手册、分销商策略 | [references/bom-to-production.md](references/bom-to-production.md) | BOM MPN LCSC datasheet 生命周期 量产 复用 DS-001 |
| 原理图连线落地：电源符号、无源图形、ERC | [skills/schematic-design/SKILL.md](skills/schematic-design/SKILL.md) | 原理图 schematic ERC 电源符号 连线 子图 power 符号 |
| 布局审查落地：canonical 板、DRC、3D 干涉 | [skills/pcb-layout-review/SKILL.md](skills/pcb-layout-review/SKILL.md) | 布局 placement kicad-cli DRC 板框 连接器 去耦 3D |
| BOM 寻源落地：缺口分析、分销商、校验 | [skills/bom-component-sourcing/SKILL.md](skills/bom-component-sourcing/SKILL.md) | BOM 寻源 DigiKey LCSC MPN 库存 封装 EOL 贴片 |
| Gerber 审查落地：导出、渲染、短路/可制造性 | [skills/gerber-fab-review/SKILL.md](skills/gerber-fab-review/SKILL.md) | Gerber kicad-cli pygerber 钻孔 阻焊 短路 过孔 下单 |
| 制造文件齐套门禁 | [scripts/fab_package_gate.py](scripts/fab_package_gate.py) | fab_package_gate --dir --strict 齐套 层 钻孔 |
| BOM 字段缺口门禁 | [scripts/bom_gap_check.py](scripts/bom_gap_check.py) | bom_gap_check --csv --required 缺口 MPN 封装 |
| 下单前交付清单 | [assets/FAB_CHECKLIST.md](assets/FAB_CHECKLIST.md) | 交付清单 签核 贴片 位号 CPL |
| 评审报告模板 | [assets/DESIGN_REVIEW_TEMPLATE.md](assets/DESIGN_REVIEW_TEMPLATE.md) | 评审报告 阻塞项 验证依据 误报 缺口 |

> 路由规则：先读 [design-to-fab-flow.md](references/design-to-fab-flow.md) 定阶段与门禁；
> 方法论问题读 `references/`，具体动作调 `skills/`，重复/确定性检查交给 `scripts/`。

## 内置脚本（确定性、可重复执行）

- `scripts/fab_package_gate.py --dir <gerber_dir> [--strict] [--json]` — 校验 Gerber/钻孔交付齐套性，
  `--strict` 有 error 退出 1。
- `scripts/bom_gap_check.py --csv <file> [--required Value,Footprint,MPN,Manufacturer] [--strict] [--json]`
  — BOM 字段缺口门禁，缺列或空值按行报告。
- 两只脚本都支持 `--selfcheck`，用内置好/坏样本验证门禁本身有效（误报和漏报都算 bug）。

运行示例：

```bash
python3 scripts/fab_package_gate.py --dir fab/gerbers --strict
python3 scripts/bom_gap_check.py --csv bom/bom.csv --strict
python3 scripts/fab_package_gate.py --selfcheck
```

## 模板资源

- [assets/FAB_CHECKLIST.md](assets/FAB_CHECKLIST.md) — 下单前逐项签核清单
- [assets/DESIGN_REVIEW_TEMPLATE.md](assets/DESIGN_REVIEW_TEMPLATE.md) — 设计评审报告模板

## 核心原则（始终遵循）

1. **单一事实源**：`.kicad_sch` / `.kicad_pcb` 是唯一活动文件；CSV 只是 BOM 的导出视图。
2. **证据分级**：每条结论标注 raw-file / datasheet / consistency / heuristic，不混用措辞。
3. **不跨阶段假完成**：入口条件未满足就说缺什么，不用下游产物倒推上游已 OK。
4. **错料比缺料更糟**：生命周期/封装/规格不符的候选一律标记，不直接写入；模糊就问用户。
5. **渐进式加载**：先读路由表与对应 `references/`，再动手；不凭记忆猜命令与 API。
6. **明确边界**：EMC 只做预兼容风险分析，不出"合规通过"结论；目视审查不替代 fab 厂 DFM 与电气测试。

## 与其他技能协作

- 需要浏览器查器件/数据手册 → 调用 `skills-repo/ai-fullstack-engineer` 的浏览器操作技能
- 需要写评审文档 → 调用 `skills-repo/docs-writer`
- 需要脚本化批量处理 BOM/Gerber → 本库 `scripts/` 优先，避免每次重写
