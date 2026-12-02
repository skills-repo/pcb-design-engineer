---
name: schematic-design
description: 设计或修改 KiCad 原理图：器件选型后的连线、电源符号规范、分层子图、ERC 预检，改编自 KiStack 与 kicad-happy 的社区技能
source:
  type: derived
  repo: skills-repo/pcb-design-engineer
  path: skills/schematic-design/SKILL.md
  version: 1.0.0
  updated: 2026-12-03
  url: https://github.com/BackplaneWorks/kistack/tree/main/skills/schematic
metadata:
  category: 电子设计
  platform: KiCad 8/9/10
  difficulty: 进阶
---

# 原理图设计与连线

> 把"选好芯片后把图画对"变成一套可核查的规则：电源符号、无源器件图形、连接关系、分层与 ERC 一次到位。

改编自 [BackplaneWorks/kistack · skills/schematic](https://github.com/BackplaneWorks/kistack/tree/main/skills/schematic)
与 [aklofas/kicad-happy · skills/kicad](https://github.com/aklofas/kicad-happy/tree/main/skills/kicad)，
在中文语境下重排为"规则 → 连线 → 自检"三段式。

## 何时使用

- 已完成器件选型，需要把子电路连成完整原理图
- 修改既有原理图的某个子电路（电源树、去耦、接口电平转换）
- 拿到参考设计/评估板原理图，需要按本项目器件重新连线
- 进 PCB 布局前，需要先把 ERC 与连线重叠告警清零

## 决策树

```
任务起点？
├─ 空白图纸 + 已选器件 → 先建符号/确认封装 → 按电源树自上而下连线
├─ 修改既有子电路 → 只动目标子电路，保持其余网络名与位号不变
└─ 参考设计改写 → 先逐网络核对输入/输出/电源，再替换为本项目器件

器件选型是否已定？
├─ 已定 → 直接进入连线（本技能不替用户拍板具体料号）
└─ 未定 → 提示先做选型；无源/晶振等通用件可边连边定
```

## 强制质量规则

1. **电源必须用电源符号**：使用 `power:GND`、`power:+3V3`、`power:+5V`、`power:VDD` 等；
   禁止用普通文本标签 `GND`/`+3V0` 代替。缺失的轨名用现有 `power:` 符号改 value 得到。
2. **方向约束**：正电源符号一律朝上、置于器件上方；`GND`/`VSS` 一律朝下、置于器件下方；
   符号、引脚线与轨名不得压在器件体、导线或其他标签上。
3. **无源器件用标准图形**：`Device:R_Small`/`R_Small_US`、`C_Small`、`L_Small`、`D_Small`、`LED_Small`；
   禁止把电阻电容画成通用 IC 方框。
4. **清零所有重叠/越界告警**：进入布局前解决全部 symbol-to-symbol overlap 与 bounds warning。
5. **电源树可追溯**：每路稳压器的输入/输出/使能/反馈网络都要有明确网络名，便于后续 power tree 审查。

## 连线工作流

1. 确认目标图纸是项目的 canonical 根图；子图改动要能回溯到根图入口。
2. 逐子电路连线：电源 → 主芯片 → 外围 → 接口；每完成一个子电路就做一次局部 ERC。
3. 交叉检查网络名：同名网络在不同子图必须指向同一电气节点，避免"同名不同网"。
4. 记录假设：任何"按典型应用电路接法"的地方，在图纸备注或评审报告里写明来源与页码。
5. 交付前把 ERC 结果、未连接引脚清单、电源轨清单一起输出。

## 与下游技能的交接

- ERC/连线确认后 → 交给 `pcb-layout-review` 做布局与 DRC。
- 需要填 BOM 字段（MPN/LCSC）→ 交给 `bom-component-sourcing`。
- 需要判断电源完整性/EMC 风险 → 读 `../../references/emc-precompliance.md`。

## 限制

- 本技能不替用户做器件选型与具体料号拍板；只处理"给定器件后如何画对"。
- 符号库因项目而异，规则中的库名是 KiCad 标准库约定，项目自定义库等价处理。
