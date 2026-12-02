# 从 BOM 到量产：物料与数据手册 Playbook

> L2 深层方法论：讲物料字段体系、数据手册可信度、分销商策略与量产切换门禁。

## 字段体系（单一事实源）

BOM 数据以 KiCad 原理图符号属性为准。最小可用字段集：

| 字段 | 用途 | 缺失后果 |
|------|------|---------|
| `Value` | 阻容值/器件型号 | 无法寻源 |
| `Footprint` | 封装 | 贴片数据无法生成 |
| `MPN` | 厂商料号 | 只能按描述猜料 |
| `Manufacturer` | 厂商 | 无法校验生命周期 |
| `LCSC` | 量产料号 | 无法 JLCPCB 贴片 |
| `Datasheet` | 直链 PDF | 无法做引脚级核对 |
| `Chosen_Distributor` | 下单渠道 | 无明确采购路径 |

## 数据手册（datasheets/）策略

1. **项目级共享目录**：跨版本共用同一 `datasheets/`，同一 MPN 的手册不会因改版而不同。
2. **按优先级同步**：DigiKey（直链 PDF，最佳）→ element14（可靠，无 bot 阻挡）→
   LCSC（LCSC 独有料）→ Mouser（常拦下载，最后手段）。脚本之间跳过已下载件、共享目录。
3. **回填 URL**：从 `datasheets/manifest.json` 回填空的 `Datasheet` 属性；已有不同 URL 只告警不覆盖
   （`--overwrite` 才替换）。
4. **写新 MPN 后重新同步**：脚本幂等，可重复跑。
5. **DS-001 硬门禁**：若 BOM 上无任何器件有数据手册证据，则报告不得出现
   "verified / confirmed / per datasheet" 字样；从 KiCad 文件直接读到的网络/焊盘/DRC 仍可标
   "raw-file verified"。 DS-002/DS-003 是部分覆盖的软版本，同样对待其涉及的器件。

## 寻源决策树

```
有 MPN？
├─ 是 → 按 MPN 搜各分销商，取 PN + 库存 + 生命周期
└─ 否 → 有分销商 PN？
    ├─ 是 → 反查 MPN 再搜其他家
    └─ 否 → 按 Value + Footprint 的描述搜（例："100nF 0402 X7R 16V"）

原型 → DigiKey 主 / Mouser 备
量产 → LCSC + JLCPCB（需 LCSC 编号 + 库存 + Chosen_Distributor=LCSC）
```

## 校验清单（每个候选料逐项）

1. 封装与原理图 footprint 一致
2. 规格（容值/阻值/耐压/精度/温度系数）一致
3. 描述语义正确（电阻位号不能配到电阻以外的料）
4. 生命周期非 EOL / NRND
5. 数据手册 URL 是直链 PDF，不是产品页

模糊时问用户——错料比缺料更糟。

## 复用优先原则

写新模块前先查可复用模块/封装：读候选源码确认公共 API，不从搜索结果猜 IO 与配置名。
优先级：匹配的现成模块 > 带支撑电路的器件 > 原语自己搭。
发现或克隆其他板只在用户明确要求时，且克隆到当前 checkout 之外。

## 量产切换门禁

```
量产前必须全为真：
□ 每个料都有 LCSC 编号
□ 每个料库存满足批量 + 损耗
□ Chosen_Distributor 全部 = LCSC
□ CPL 与 BOM 位号集合一致（无 orphan designator）
□ CPL 单位（in/mm）与 fab 要求一致
□ 数据手册证据覆盖关键器件（否则下游结论降级）
```

## 与确定性脚本的交接

导出 BOM 后跑 `scripts/bom_gap_check.py --csv <file> --strict` 做字段门禁；
报告里的 missing 列逐项对照上面的最小字段集处理。
