---
name: gerber-fab-review
description: 生成并目视审查 KiCad Gerber 制造文件：按层导出、PNG 渲染、短路/过孔/可制造性核查与交付清单，改编自 KiStack 与 kicad-happy 社区技能
source:
  type: derived
  repo: skills-repo/pcb-design-engineer
  path: skills/gerber-fab-review/SKILL.md
  version: 1.0.0
  updated: 2026-12-03
  url: https://github.com/BackplaneWorks/kistack/tree/main/skills/gerbers
metadata:
  category: 电子设计
  platform: KiCad kicad-cli + pygerber
  difficulty: 进阶
---

# Gerber 与制造文件审查

> 在板子下单前把每层 Gerber 变成可看的图：短路、过孔相交、阻焊开窗、板框一次看清。

改编自 [BackplaneWorks/kistack · skills/gerbers](https://github.com/BackplaneWorks/kistack/tree/main/skills/gerbers)
与 [aklofas/kicad-happy · skills/kicad](https://github.com/aklofas/kicad-happy/tree/main/skills/kicad) 的 Gerber/DFM 部分。

## 何时使用

- 需要按层导出 Gerber 并渲染成图片做人工审查
- 需要在生产前核查意外短路、过孔相交、板框与阻焊
- 需要用确定性门禁校验交付文件是否齐套
- 需要判断"这块板是否可下单制造"

## 前置条件

若项目里没有生成好的 Gerber：请求用户生成，或**仅为审查目的**在独立目录自行生成，绝不覆盖 canonical 板文件输出。

## 工作流

1. **导出**：用 `kicad-cli` 按层导出 Gerber（含钻孔文件），输出到独立审查目录。
   `kicad-cli` 一律用 PATH 上的纯命令调用。
2. **渲染**：在 venv 里 `uv pip install pygerber`，逐层转 PNG：
   ```
   pygerber gerber convert png source.gbr -o output.png -d 600 -s copper_alpha
   ```
   `-d 600` 为 DPMM 分辨率，`-s copper_alpha` 为配色方案。
3. **目视核查清单**：
   - 是否有意外短路（不该连的铜皮连上）
   - 过孔是否相交、是否落在焊盘/阻焊开窗异常处
   - 板框是否闭合、圆角/倒角是否符合约定
   - 丝印是否压焊盘、字符是否可读
   - 整体是否"看起来可制造"
4. **确定性门禁**：跑 `scripts/fab_package_gate.py --dir <gerber_dir> --strict`
   校验必需层与钻孔文件齐套；缺项按报告补齐后再审查。
5. **输出**：把渲染图、门禁报告、目视结论汇总成"可下单/需修改"的判断，注明未覆盖项。

## 与其他技能的交接

- 原始 Gerber 层渲染用于布局复核 → 回 `pcb-layout-review`。
- EMC 风险（地平面、边缘辐射）→ 读 `../../references/emc-precompliance.md`。
- BOM/CPL 上传文件 → `bom-component-sourcing`。

## 限制

- 目视审查不能替代 fab 厂的 DFM 与电气测试；本技能只做下单前自检。
- pygerber 需联网安装；无网络时只做文件齐套性门禁，不谎称已渲染。
