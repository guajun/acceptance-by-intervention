"""Run the paired experiments. No network, device or file input required."""
import argparse
from collections import Counter
import json
from pathlib import Path

import lamps
import snapshots as ziptest


def score(rows, rule, truth):
    subset = [r for r in rows if r["truth"] == truth]
    counts = Counter(r["verdicts"][rule] for r in subset)
    error = "pass" if truth == "bad" else "fail"
    return [f"{counts[key]}/{len(subset)}" for key in (error, "unknown", "not-run")]


def report(lights, files):
    yield "# 首轮模拟记录"
    yield ""
    yield "由 `python experiments/study.py` 生成。口径与反例见[实验说明](README.md)。没有人参与评分。"
    yield ""
    yield "## 固定单对互换"
    yield ""
    yield "丢帧标作 lost0。朴素规则的漏检数等于加覆盖条件后坏样本的待定数。"
    yield "好样本只有恒等映射，两种规则均无误拒，均无未执行。"
    yield ""
    yield "|图案|发出帧|不同序列|检出 / 坏|朴素漏检 / 坏|能发现 3↔7|加条件后好样本|"
    yield "|---|---:|---:|---:|---:|---|---|"
    total = len(lamps.SWAPS)
    for name, row in lights.items():
        missed = row["same_as_good"]
        spot = "否" if (3, 7) in missed else "能"
        yield (f"|{name}|{row['frames']}|{row['distinct']}|{total-len(missed)}/{total}|"
               f"{len(missed)}/{total}|{spot}|{row['good_if_guarded']}|")
    yield ""
    yield "## ZIP 快照"
    yield ""
    yield "真值按实现标注。静态行使用原输入及正常读者，其他行都用改动后的输入。"
    yield ""
    yield "|读者|规则|漏检 / 坏|待定 / 坏|未执行 / 坏|误拒 / 好|待定 / 好|未执行 / 好|"
    yield "|---|---|---:|---:|---:|---:|---:|---:|"
    clear = [r for r in files if r["reader"] == "clear"]
    static = []
    for row in clear:
        matches = Counter(row["before_clear"]) == Counter(ziptest.OLD)
        static.append(dict(row, verdicts={"exact": "pass" if matches else "fail"}))
    for reader in ("static",) + ziptest.READERS:
        group = static if reader == "static" else [r for r in files if r["reader"] == reader]
        for rule in (("exact",) if reader == "static" else ziptest.RULES):
            cells = [reader, rule, *score(group, rule, "bad"), *score(group, rule, "good")]
            yield "|" + "|".join(cells) + "|"
    yield ""
    yield "## 正常读者下逐项判定"
    yield ""
    yield "|实现|真值|" + "|".join(ziptest.RULES) + "|"
    yield "|---|---|" + "---|" * len(ziptest.RULES)
    for row in clear:
        yield "|" + "|".join([row["policy"], row["truth"], *row["verdicts"].values()]) + "|"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--json", action="store_true", help="show evidence and labels")
    modes.add_argument("--check", action="store_true", help="compare with results.md")
    modes.add_argument("--write", action="store_true", help="regenerate results.md")
    args = parser.parse_args()
    lights, files = dict(lamps.cases()), list(ziptest.cases())
    if args.json:
        print(json.dumps({"lights": lights, "zip": files}, separators=(",", ":")))
        return
    content = "\n".join(report(lights, files)) + "\n"
    path = Path(__file__).with_name("results.md")
    if args.write:
        path.write_bytes(content.encode("utf-8"))
    elif args.check:
        if content != path.read_text(encoding="utf-8"):
            raise SystemExit("results.md differs from the experiment")
        print("results.md OK")
    else:
        print(content, end="")


if __name__ == "__main__":
    main()
