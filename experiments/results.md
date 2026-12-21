# 首轮模拟记录

由 `python experiments/study.py` 生成。口径与反例见[实验说明](README.md)。没有人参与评分。

## 固定单对互换

丢帧标作 lost0。朴素规则的漏检数等于加覆盖条件后坏样本的待定数。
好样本只有恒等映射，两种规则均无误拒，均无未执行。

|图案|发出帧|不同序列|检出 / 坏|朴素漏检 / 坏|能发现 3↔7|加条件后好样本|
|---|---:|---:|---:|---:|---|---|
|all|1|1|0/1128|1128/1128|否|unknown|
|odd-even|2|2|576/1128|552/1128|否|unknown|
|spot-3-7|2|3|93/1128|1035/1128|能|unknown|
|two-bits|2|4|864/1128|264/1128|否|unknown|
|bits-0-2|2|4|864/1128|264/1128|能|unknown|
|six-bits|6|48|1128/1128|0/1128|能|pass|
|six-bits-lost0|6|25|1105/1128|23/1128|能|unknown|
|parity|7|48|1128/1128|0/1128|能|pass|
|parity-lost0|7|48|1128/1128|0/1128|能|pass|
|chase|48|48|1128/1128|0/1128|能|pass|
|chase-lost0|48|48|1128/1128|0/1128|能|pass|

## ZIP 快照

真值按实现标注。静态行使用原输入及正常读者，其他行都用改动后的输入。

|读者|规则|漏检 / 坏|待定 / 坏|未执行 / 坏|误拒 / 好|待定 / 好|未执行 / 好|
|---|---|---:|---:|---:|---:|---:|---:|
|static|exact|5/7|0/7|0/7|0/2|0/2|0/2|
|clear|count|4/7|0/7|0/7|0/2|0/2|0/2|
|clear|a+c|3/7|0/7|0/7|0/2|0/2|0/2|
|clear|a+d|3/7|0/7|0/7|0/2|0/2|0/2|
|clear|exact|0/7|0/7|0/7|0/2|0/2|0/2|
|clear|guarded|0/7|0/7|0/7|0/2|0/2|0/2|
|clear|audit|0/7|0/7|0/7|0/2|0/2|0/2|
|hide-c|count|3/7|0/7|0/7|2/2|0/2|0/2|
|hide-c|a+c|0/7|0/7|0/7|2/2|0/2|0/2|
|hide-c|a+d|3/7|0/7|0/7|0/2|0/2|0/2|
|hide-c|exact|0/7|0/7|0/7|2/2|0/2|0/2|
|hide-c|guarded|0/7|7/7|0/7|0/2|2/2|0/2|
|hide-c|audit|0/7|7/7|0/7|0/2|2/2|0/2|
|hide-d|count|4/7|0/7|0/7|0/2|0/2|0/2|
|hide-d|a+c|3/7|0/7|0/7|0/2|0/2|0/2|
|hide-d|a+d|4/7|0/7|0/7|0/2|0/2|0/2|
|hide-d|exact|1/7|0/7|0/7|0/2|0/2|0/2|
|hide-d|guarded|0/7|7/7|0/7|0/2|2/2|0/2|
|hide-d|audit|0/7|7/7|0/7|0/2|2/2|0/2|
|target-only-d|count|4/7|0/7|0/7|0/2|0/2|0/2|
|target-only-d|a+c|3/7|0/7|0/7|0/2|0/2|0/2|
|target-only-d|a+d|4/7|0/7|0/7|0/2|0/2|0/2|
|target-only-d|exact|1/7|0/7|0/7|0/2|0/2|0/2|
|target-only-d|guarded|1/7|0/7|0/7|0/2|0/2|0/2|
|target-only-d|audit|0/7|2/7|0/7|0/2|0/2|0/2|

## 正常读者下逐项判定

|实现|真值|count|a+c|a+d|exact|guarded|audit|
|---|---|---|---|---|---|---|---|
|copy|good|pass|pass|pass|pass|pass|pass|
|reordered|good|pass|pass|pass|pass|pass|pass|
|stale|bad|pass|fail|fail|fail|fail|fail|
|no-edit|bad|pass|fail|fail|fail|fail|fail|
|no-add|bad|fail|fail|pass|fail|fail|fail|
|no-delete|bad|fail|pass|fail|fail|fail|fail|
|corrupt-b|bad|pass|pass|pass|fail|fail|fail|
|swap-ac|bad|pass|fail|fail|fail|fail|fail|
|duplicate-b|bad|fail|pass|pass|fail|fail|fail|
