# PCB 电子设计（pcb-design-engineer）

PCB 与电子设计技能库，采用 **superpower 架构**：路由层 + 深层 playbook + 细粒度子技能 + 确定性脚本 + 模板。
覆盖从需求约束、原理图、布局、设计评审、制造文件到下单的完整链路。

## 安装

```bash
# 整库安装（推荐）—— 拿到路由层 + 全部 references/scripts/assets
npx skills add skills-repo/pcb-design-engineer -g -y

# 单技能安装 —— 子路径 URL（实测可用；根技能遮蔽下 @ 语法不可用）
npx skills add "https://github.com/skills-repo/pcb-design-engineer/tree/main/skills/schematic-design" -g -y
npx skills add "https://github.com/skills-repo/pcb-design-engineer/tree/main/skills/pcb-layout-review" -g -y
npx skills add "https://github.com/skills-repo/pcb-design-engineer/tree/main/skills/bom-component-sourcing" -g -y
npx skills add "https://github.com/skills-repo/pcb-design-engineer/tree/main/skills/gerber-fab-review" -g -y
```

## 子技能清单

| 子技能 | 来源 | 用途 |
|--------|------|------|
| `schematic-design` | derived ← BackplaneWorks/kistack + aklofas/kicad-happy | 原理图连线、电源符号、ERC 预检 |
| `pcb-layout-review` | derived ← BackplaneWorks/kistack | canonical 板纪律、布局优先级、DRC/3D 干涉 |
| `bom-component-sourcing` | derived ← aklofas/kicad-happy + diodeinc/pcb | BOM 缺口、数据手册、分销商寻源、量产切换 |
| `gerber-fab-review` | derived ← BackplaneWorks/kistack + aklofas/kicad-happy | Gerber 导出/渲染、短路与可制造性审查 |

## 目录结构

```
SKILL.md                  L1 路由层（唯一入口）
references/               L2 深层 playbook（design-to-fab / emc / bom-to-production）
skills/                   L3 四个细粒度子技能
scripts/                  L4 确定性门禁（fab_package_gate / bom_gap_check）
assets/                   L5 交付清单与评审模板
```

## 确定性脚本

```bash
python3 scripts/fab_package_gate.py --dir fab/gerbers --strict   # Gerber/钻孔齐套门禁
python3 scripts/bom_gap_check.py --csv bom/bom.csv --strict       # BOM 字段缺口门禁
python3 scripts/fab_package_gate.py --selfcheck                  # 门禁自证
python3 scripts/bom_gap_check.py --selfcheck
```

## 适用边界

面向个人与小团队的 KiCad 硬件设计流程。EMC 部分只做预兼容风险分析，不出合规结论；
Gerber 目视审查不替代 fab 厂 DFM 与电气测试。需要外部 API 的分销商寻源在无凭据时只做静态缺口分析。

## 来源与许可

四个子技能均为 derived，改编自社区公开技能（见各子技能 `source` 字段），本库内容 MIT 许可。
