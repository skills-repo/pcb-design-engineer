---
name: pcb-layout-review
description: 审查 KiCad PCB 布局：canonical 板文件约束、布局优先级、DRC、层渲染与 3D 干涉检查，改编自 KiStack 的 PCB 与 placement 技能
source:
  type: derived
  repo: skills-repo/pcb-design-engineer
  path: skills/pcb-layout-review/SKILL.md
  version: 1.0.0
  updated: 2026-12-03
  url: https://github.com/BackplaneWorks/kistack/tree/main/skills/pcb
metadata:
  category: 电子设计
  platform: KiCad 8/9/10 + kicad-cli
  difficulty: 进阶
---

# PCB 布局与审查

> 好的布局带来好的布线：先守住 canonical 板文件，再用 DRC、层渲染与 3D 干涉把"看起来对"变成"可制造"。

改编自 [BackplaneWorks/kistack · skills/pcb](https://github.com/BackplaneWorks/kistack/tree/main/skills/pcb)
与 [skills/layout-placement](https://github.com/BackplaneWorks/kistack/tree/main/skills/layout-placement)。

## 何时使用

- 需要在 `.kicad_pcb` 上摆放器件、布线或整理板框
- 需要用 `kicad-cli` 跑 DRC 并把层渲染成 SVG/PNG 目视核查
- 需要检查 3D 模型干涉、连接器是否贴边、去耦电容是否贴近电源脚
- 需要在双面板/特殊工艺前先与工程师确认

## canonical 板文件纪律

1. 先确定项目正在使用的 canonical `.kicad_pcb` 路径（被项目/查看器打开的那一份），始终只改这一份。
2. 每次有意义的里程碑都保存到该路径；备份与中间产物放独立 backup/build 目录。
3. 工具若写出 staging 文件，验证后带备份 promote 回 canonical 路径，不静默切换活动文件。
4. 同一时刻只允许一个 agent/进程写 canonical 板文件；其他人只读或准备集成。
5. 只有用户明确要求实验/备选设计时，才用另一块板，并清晰标注。

## 布局优先级（决策树）

```
先做什么？
├─ 板框 → 圆角或倒角，需与工程师确认
├─ 连接器 → 水平连接器靠板边；竖置按需求放置
├─ 电源/去耦 → 去耦电容贴近电源脚，最小化地回路面积与走线电感
├─ 主芯片 → 按信号流向摆，缩短关键路径
└─ 封装装不下 → 先与工程师确认是否改原理图中的推荐封装

双面板？→ 未明确要求时，先与工程师确认再推进
```

布局目标是"合理且易改"，不追求一次性完美：把器件放在便于工程师调整的位置即可，不过度雕琢。

## 审查清单（每轮必做）

1. `kicad-cli` 跑 DRC，确认规则通过；记录未通过项与处置。
2. 用 `kicad-cli` 渲染关键层为 SVG，目视核对连接是否合理。
3. 渲染局部区域图像，检查 3D 模型干涉。
4. 板框四角处理、连接器位置、去耦回路面积逐项确认。
5. 需要看 Gerber 原始层时 → 调用 `gerber-fab-review`。

## 与其他技能的交接

- 图纸层问题（网络名/电源符号/ERC）→ 回 `schematic-design`。
- 出制造文件前的完整清单 → 读 `../../references/design-to-fab-flow.md`。
- EMC 相关布局风险 → 读 `../../references/emc-precompliance.md`。

## 命令约定

`kicad-cli` 一律按 PATH 上的纯 `kicad-cli` 调用，不用其他安装路径；
环境若提供 `$BACKPLANE_KICAD_CLI`，它与 PATH 上的命令是同一个程序。

## 限制

- 需要本机安装 KiCad CLI；未安装时只做规则/清单审查，不假称已跑 DRC。
- 双面板、阻抗板、HDI 等工艺决策属工程师拍板范围，本技能只给出选项与风险。
