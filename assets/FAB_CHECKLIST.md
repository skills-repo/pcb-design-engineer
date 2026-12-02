# 制造文件交付清单（下单前逐项确认）

> 复制本文件到项目 `fab/` 目录，随 Gerber 包一起归档。勾选项必须为真才允许下单。

## 文件齐套（先用 `fab_package_gate.py --dir <dir> --strict`）

- [ ] 板框 / Edge.Cuts
- [ ] 顶层铜 F.Cu
- [ ] 底层铜 B.Cu（双面板）
- [ ] 顶层阻焊 F.Mask
- [ ] 底层阻焊 B.Mask
- [ ] 顶层丝印 F.SilkS
- [ ] 钻孔文件 .drl / .xln
- [ ] Gerber job .gbrjob（若 fab 厂要求）

## 目视审查（Gerber 渲染成 PNG 后）

- [ ] 无意外短路
- [ ] 过孔未异常相交
- [ ] 板框闭合、圆角/倒角符合约定
- [ ] 丝印未压焊盘、字符可读

## 贴片数据（若需 PCBA）

- [ ] CPL 与 BOM 位号集合一致（无 orphan designator）
- [ ] CPL 单位（in/mm）与 fab 厂要求一致
- [ ] BOM 全部料有 LCSC 编号与库存
- [ ] `bom_gap_check.py --csv bom.csv --strict` 通过

## 签核

- [ ] 设计评审报告中的阻塞项已清零
- [ ] 评审缺口已人工确认可接受
- [ ] 电源/尺寸/工艺约束经用户确认

下单日期：__________  确认人：__________
