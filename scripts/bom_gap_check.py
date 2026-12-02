#!/usr/bin/env python3
"""bom_gap_check.py — BOM 字段缺口门禁.

确定性任务：读取 BOM CSV，按行检查最小必需字段（Value/Footprint/MPN/厂商/LCSC/Datasheet），
汇总每行缺项并给出整表就绪判定。支持 --strict 作为 CI 门禁。

用法:
    python3 bom_gap_check.py --csv <file> [--required Value,Footprint,MPN] [--strict] [--json]
    python3 bom_gap_check.py --selfcheck

退出码:
    0 = 无 error；1 = 有缺口（--strict 时）；2 = 用法错误
"""
import argparse
import csv
import io
import json
import sys

DEFAULT_REQUIRED = ["value", "footprint", "mpn", "manufacturer"]
ALIASES = {
    "value": ["value", "值", "参数"],
    "footprint": ["footprint", "封装", "package"],
    "mpn": ["mpn", "厂牌料号", "manufacturer part number", "料号"],
    "manufacturer": ["manufacturer", "厂商", "mfr", "品牌"],
    "lcsc": ["lcsc", "立创编号"],
    "datasheet": ["datasheet", "数据手册", "datasheet url"],
}


def norm(h):
    return re.sub(r"[\s_\-()（）]", "", (h or "").strip().lower())


import re  # noqa: E402  (kept near norm for clarity)


def check_csv(text, required):
    reader = csv.DictReader(io.StringIO(text))
    headers = reader.fieldnames or []
    nm = {norm(h): h for h in headers}
    missing_cols = [k for k in required if not any(norm(a) in nm for a in ALIASES.get(k, [k]))]
    rows = list(reader)
    if not rows:
        return {"pass": False, "errors": ["BOM 无数据行"], "headers": headers,
                "missing_columns": missing_cols, "row_gaps": []}
    row_gaps = []
    for i, row in enumerate(rows, start=2):
        gaps = []
        for k in required:
            col = next((nm[norm(a)] for a in ALIASES.get(k, [k]) if norm(a) in nm), None)
            v = (row.get(col) or "").strip() if col else ""
            if not v or v.upper() in {"N/A", "NA", "TBD", "-"}:
                gaps.append(k)
        if gaps:
            row_gaps.append({"line": i, "designator": row.get("Reference") or row.get("位号") or "?",
                             "missing": gaps})
    errors = []
    if missing_cols:
        errors.append("缺列: " + ", ".join(missing_cols))
    if row_gaps:
        errors.append(f"{len(row_gaps)} 行存在字段缺口")
    return {"pass": not errors, "errors": errors, "warnings": [],
            "headers": headers, "missing_columns": missing_cols, "row_gaps": row_gaps,
            "total_rows": len(rows)}


def selfcheck():
    bad = []
    good = "Reference,Value,Footprint,MPN,Manufacturer\nR1,10k,R_0603,RC0603FR-0710KL,Yageo\n"
    badcsv = "Reference,Value\nR1,10k\nC1,\n"
    if not check_csv(good, DEFAULT_REQUIRED)["pass"]:
        bad.append("好样本被误判为 fail")
    r = check_csv(badcsv, DEFAULT_REQUIRED)
    if r["pass"]:
        bad.append("坏样本（缺列+空值）被误判为 pass")
    return {"pass": not bad, "errors": bad}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--csv", help="BOM CSV 路径")
    ap.add_argument("--required", default=",".join(DEFAULT_REQUIRED), help="必需字段（逗号分隔）")
    ap.add_argument("--strict", action="store_true", help="有缺口时退出码 1")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ap.add_argument("--selfcheck", action="store_true", help="内置好/坏样本自证门禁有效")
    args = ap.parse_args()
    if args.selfcheck:
        r = selfcheck()
        print(json.dumps(r, ensure_ascii=False, indent=2) if args.json else
              ("SELFCHECK PASS" if r["pass"] else "SELFCHECK FAIL: " + "; ".join(r["errors"])))
        return 0 if r["pass"] else 1
    if not args.csv:
        ap.error("需提供 --csv 或 --selfcheck")
    try:
        with open(args.csv, encoding="utf-8-sig") as f:
            text = f.read()
    except OSError as e:
        ap.error(str(e))
    required = [x.strip().lower() for x in args.required.split(",") if x.strip()]
    r = check_csv(text, required)
    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print(("PASS" if r["pass"] else "FAIL") + f"  {args.csv}")
        for e in r["errors"]:
            print("  ERROR: " + e)
        for g in r["row_gaps"][:30]:
            print(f"  GAP   : line {g['line']} {g['designator']}: {', '.join(g['missing'])}")
    return 1 if (args.strict and r["errors"]) else 0


if __name__ == "__main__":
    sys.exit(main())
