---
name: bom-component-sourcing
description: 管理电子项目 BOM：原理图属性为单一事实源、物料缺口分析、数据手册同步、分销商/集成库检索与生产就绪校验，改编自 kicad-happy 与 diodeinc 社区技能
source:
  type: derived
  repo: skills-repo/pcb-design-engineer
  path: skills/bom-component-sourcing/SKILL.md
  version: 1.0.0
  updated: 2026-12-03
  url: https://github.com/aklofas/kicad-happy/tree/main/skills/bom
metadata:
  category: 电子设计
  platform: KiCad + 分销商 API
  difficulty: 进阶
---

# BOM 与物料寻源

> 把 BOM 当成一个有生命周期的数据集：以原理图属性为单一事实源，先找缺口，再验证料号，最后才下单。

改编自 [aklofas/kicad-happy · skills/bom](https://github.com/aklofas/kicad-happy/tree/main/skills/bom)
与 [diodeinc/pcb · skills/registry-search](https://github.com/diodeinc/pcb/tree/main/skills/registry-search)。

## 何时使用

- 需要从原理图导出/更新 BOM，或补齐 MPN、厂商、LCSC 编号
- 需要比较分销商价格/库存，判断原型阶段与量产阶段用哪家
- 需要同步数据手册链接并做引脚级/电气参数核对
- 需要生成 JLCPCB/PCBA 上传用的 BOM 与 CPL

## 核心原则

- **单一事实源**：BOM 数据存放在 KiCad 原理图符号属性里，CSV 只是导出视图；不要反过来以 CSV 为准改图。
- **先复用后新建**：写新模块前先检索已有可复用模块/封装，读其源码确认公共 API，不从搜索结果猜 IO 与配置名。
- **一个 MPN 一个搜索**：注意逗号分隔的复合 MPN（如电池座+弹片），拆分后逐个搜索，否则匹配错料。
- **错料比缺料更糟**：生命周期 EOL、封装不符、规格不符、描述不符的候选一律标记而非直接写入。

## 工作流

1. **分析项目**：跑 BOM 分析得到字段命名约定、已填分销商、缺字段清单与首选分销商；检查项目里是否已有 BOM 跟踪 CSV。
2. **同步数据手册**：优先分销商对应脚本把 PDF 落到项目级 `datasheets/`（跨版本共用同一目录），并把 URL 回填到空的 `Datasheet` 属性；已有不同 URL 时告警而非覆盖。
3. **补齐信息**：有 MPN → 按 MPN 搜；只有分销商 PN → 反查 MPN；只有值+封装 → 按描述搜（如"100nF 0402 X7R 16V"）。
4. **校验匹配**：逐项核对封装、规格、描述、生命周期，且数据手册链接必须是直链 PDF 而非产品页。
5. **写回原理图**：先 dry-run 预览属性变更再 apply。
6. **生产就绪**：量产前确认每个料都有 LCSC 编号与库存，Chosen_Distributor=LCSC；再导出下单文件。

## 分销商选择（决策树）

```
阶段？
├─ 原型 → DigiKey 主 / Mouser 备
└─ 量产 → LCSC / JLCPCB

国际/无 bot 阻挡需求？→ element14（Newark/Farnell）
LCSC 独有料 → 用 LCSC 同步脚本；Mouser 下载常被拦，作最后手段
```

## 与确定性脚本的交接

- 导出 BOM 后，用 `scripts/bom_gap_check.py --csv <file> --strict` 做字段缺口门禁（MPN/厂商/封装/LCSC）。
- 制造文件齐套性 → 用 [scripts/fab_package_gate.py](../../scripts/fab_package_gate.py) 与 `gerber-fab-review`。

## 限制

- 分销商 API 需要凭据；无凭据时只做静态缺口分析，不谎称完成价格/库存查询。
- 本技能不替用户拍板具体选型，只做寻源、校验与状态跟踪。
