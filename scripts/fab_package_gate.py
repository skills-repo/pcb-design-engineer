#!/usr/bin/env python3
"""fab_package_gate.py — 制造文件（Gerber/钻孔）齐套性门禁.

确定性任务：给定 Gerber 输出目录，按常见 fab 交付约定检查必需文件类别是否齐套，
输出 pass / errors / warnings 的结构化报告。不做视觉审查（那是 gerber-fab-review 的事）。

用法:
    python3 fab_package_gate.py --dir <gerber_dir> [--strict] [--json]
    python3 fab_package_gate.py --selfcheck

退出码:
    0 = 无 error；1 = 有 error（--strict 时）；2 = 用法错误
"""
import argparse
import json
import os
import re
import sys

# 类别 -> (说明, 匹配正则)。大小写不敏感；匹配文件名（含扩展名）。
CATEGORIES = {
    "board_outline": ("板框 / Edge.Cuts", r"(edge|outline|board|轮廓|板框).*\.(gbr|ger|gm1|gko)$"),
    "copper_top": ("顶层铜", r"(^|[._-])f\.?(cu|copper)?[._-]?top|(top[_.-]?copper)|^gtl|fr4[_.-]?top", ),
    "copper_bottom": ("底层铜", r"(^|[._-])b\.?(cu|copper)?[._-]?bottom|(bottom[_.-]?copper)|^gbl"),
    "soldermask_top": ("顶层阻焊", r"(top[_.-]?solder[_.-]?mask|mask[_.-]?top|^gts|f\.?mask)"),
    "soldermask_bottom": ("底层阻焊", r"(bottom[_.-]?solder[_.-]?mask|mask[_.-]?bottom|^gbs|b\.?mask)"),
    "silkscreen_top": ("顶层丝印", r"(top[_.-]?silk|^gto|f\.?silk)"),
    "drill": ("钻孔文件", r"\.(drl|txt|xln|gbrjob)$|drill|钻孔"),
}
# 铜层用更宽松的备用匹配（KiCad 默认 F.Cu.gbr / B.Cu.gbr）
FALLBACK = {
    "copper_top": r"f[_.-]?cu",
    "copper_bottom": r"b[_.-]?cu",
    "soldermask_top": r"f[_.-]?mask",
    "soldermask_bottom": r"b[_.-]?mask",
    "silkscreen_top": r"f[_.-]?silk",
}


def check_dir(path):
    errors, warnings, found = [], [], {}
    if not os.path.isdir(path):
        return {"pass": False, "dir": path,
                "errors": [f"目录不存在: {path}"], "warnings": [], "files": {}}
    files = [f for f in os.listdir(path) if os.path.isfile(os.path.join(path, f))]
    for key, (label, pattern) in CATEGORIES.items():
        hits = [f for f in files if re.search(pattern, f, re.I)]
        if not hits and key in FALLBACK:
            hits = [f for f in files if re.search(FALLBACK[key], f, re.I)]
        found[key] = hits
        if not hits:
            errors.append(f"缺少必需类别: {label} ({key})")
    if not any(re.search(r"\.gbrjob$|job", f, re.I) for f in files):
        warnings.append("未发现 Gerber job 文件（.gbrjob），部分 fab 厂建议提供")
    if len(files) < 5:
        warnings.append(f"文件总数仅 {len(files)}，少于常见最小交付量，请人工确认")
    return {
        "pass": not errors,
        "dir": path,
        "errors": errors,
        "warnings": warnings,
        "files": {k: v for k, v in found.items()},
    }


def selfcheck():
    import tempfile
    bad = []
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, "F.Cu.gbr"), "w").close()
        r = check_dir(d)
        if r["pass"]:
            bad.append("坏样本（仅 1 个文件）被误判为 pass")
    with tempfile.TemporaryDirectory() as d:
        for name in ["Edge.Cuts.gbr", "F.Cu.gbr", "B.Cu.gbr", "F.Mask.gbr",
                     "B.Mask.gbr", "F.SilkS.gbr", "drill.drl", "job.gbrjob"]:
            open(os.path.join(d, name), "w").close()
        r = check_dir(d)
        if not r["pass"]:
            bad.append("好样本（齐全）被误判为 fail: " + str(r["errors"]))
    return {"pass": not bad, "errors": bad}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", help="Gerber 输出目录")
    ap.add_argument("--strict", action="store_true", help="有 error 时退出码 1")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ap.add_argument("--selfcheck", action="store_true", help="内置好/坏样本自证门禁有效")
    args = ap.parse_args()
    if args.selfcheck:
        r = selfcheck()
        print(json.dumps(r, ensure_ascii=False, indent=2) if args.json else
              ("SELFCHECK PASS" if r["pass"] else "SELFCHECK FAIL: " + "; ".join(r["errors"])))
        return 0 if r["pass"] else 1
    if not args.dir:
        ap.error("需提供 --dir 或 --selfcheck")
    r = check_dir(os.path.abspath(args.dir))
    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print(("PASS" if r["pass"] else "FAIL") + f"  {r['dir']}")
        for e in r["errors"]:
            print("  ERROR: " + e)
        for w in r["warnings"]:
            print("  WARN : " + w)
        for k, v in r["files"].items():
            if v:
                print(f"  OK   : {k} -> {', '.join(v)}")
    return 1 if (args.strict and r["errors"]) else 0


if __name__ == "__main__":
    sys.exit(main())
