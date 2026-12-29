# 双模型审稿记录与复核

以[虚构示例](../../examples/neon-review.synthetic.json)为格式参考，在任务工作目录按版本保存独立的 JSON 文件。不要把示例值、评语或身份当作真实结果。以下命令从 paper-skill 根目录运行。Python 3.10+，仅用标准库。

```bash
python -X utf8 tools/neon_review.py examples/neon-review.synthetic.json
python -X utf8 tools/neon_review.py path/to/review.json --strict
python -X utf8 tools/neon_review.py v2.json --previous v1.json --strict
```

[本地工具](../../tools/neon_review.py)只读检查输入记录的内部一致性。它不会请求 Gemini、访问论文数据库、执行记录中的命令或验证原始文件的真实性。Codex 必须实际核对原文、外部回复和实验产物后填写记录。案例中出现的 synthetic 来源只用于测试。

## 每版如何记录

- `synthetic` 标示演示数据，真实任务设为 false。`version` 标识本次评审使用的稿件与证据快照。`cycle` 和 `limit` 是从 1 开始的迭代序号和上限。`changed` 只在存在新稿、新证据或实质更正时为 true。
- `scope` 取 review（只审）、revise（允许改稿）或 experiment（含实验迭代）。这是本次授权的记录，不能凭此字段自行扩大权限。
- `reports` 以 codex、neon 分开保存五项观察。填写当前 version，只有实际可用的完整报告标记 COMPLETE。拒答可标记 REFUSED，缺席可省略对应模型。每个维度写判断和依据，材料缺失时明确缺口。另存真实网页轮次、版本及重试情况。
- `target` 与 `peers` 共用 field、task、protocol。先统一术语，protocol 要包括影响比较的条件。每篇另填唯一 id、规范化来源 source、页表定位 locator、查证标记 verified 和本次比较的目标稿 version。旧版成对判断需重新核实，否则标为 NEEDS_REVIEW。将标题、年份、查证日期、纳入理由及原始意见保留在本地对照表。工具按字段匹配，不能自动识别同义任务或同篇论文的不同网址。
- 同条件的每篇对标分别记录 value（贡献价值）和 evidence（证据强度）。两次展示依次为“目标稿 A、对标 B”和“对标 A、目标稿 B”。数组按展示顺序填写胜出的位置 A 或 B，相当填 TIE，不足填 ?。例如 `["A","B"]` 表示两次都选中目标稿，`["A","A"]` 表示判断不稳定。未做的比较留空或省略该轴，不能补票。只将实际核对的原始选择归入对应展示序号。
- `evidence` 列出唯一 id、version、source 和 verified。source 需能定位到原文、数据表或原始结果。version 指该证据最近在哪个快照下核实，不得批量重标旧版本。保留真实的原始文件版本。
- `issues` 每条记录 id、位置 location、主张 claim、质疑 objection、最强反证 response、严重程度 severity、裁定 decision、理由 rationale、证据编号数组 basis。采用[裁定规则](review.md)。无依据的驳回或直接修订会转为待作者处理。未解决问题不能从下一版静默删除。
- EXPERIMENT 还需填写 test，写清判据和限制。`runs` 逐次记录 id、关联问题 issue 和状态 PLANNED、PILOT、FAILED、REPORTED 或 COMPLETE。正式完成时补齐 version、command、config、result 和 artifact（指向已核验的证据编号）。config 中记录数据、代码版本与适用的种子。结果为负也要保留。
- 修复或实验问题经复审后，补 `closure`，含 version、具体修改或结论 change、当前证据编号数组 evidence 和实际复核者 checked_by。实验闭环另填 run，对应同一问题的正式运行编号，其产物必须在 evidence 中。未经复审勿填写两名复核者。

## 复审时保留历史

1. 复审时保留上一版记录，用 `--previous` 检查同一问题编号有无遗漏。改变裁定时填 `previous_decision` 和改判理由。刚从 EXPERIMENT 改判时可以保留原运行，不能当作新问题的完成依据。更早的历史运行保留在相应旧版文件中。
2. 作者自查写入问题的 `author_note`，不得将作者写入 `checked_by`。若只收到作者口述，记录如 `{"id":"T2","issue":"Q3","version":"v2","status":"REPORTED","result":"作者称开关缓存均为 0.68，尚缺原始表和命令"}`。工具输出 VERIFY_RUN，先找原始记录，不代填命令或验收，也不因缺少材料直接重跑。
3. 拿到原始文件后核对命令、配置、结果和修订段落，再填 COMPLETE。两位复核者确认新版后才可关闭。严格模式只检查记录是否齐全，不给稿件评定录用状态。

以下是不同数组和问题中的虚构片段，需与相同版本的报告配套使用。

```json
{
  "evidence_record": {"id":"E4","version":"v2","source":"synthetic:run-2/results.csv 第 2 行","verified":true},
  "run_record": {"id":"T2","issue":"Q3","status":"COMPLETE","version":"v2","command":"example-only --cache ablation","config":"synthetic code r2, split-A, seed 7","result":"关闭与开启缓存的 nDCG@10 均为 0.68","artifact":"E4"},
  "issue_closure": {"version":"v2","change":"撤回准确率增益来自缓存的归因，保留无差异结果。","evidence":["E4"],"checked_by":["codex","neon"],"run":"T2"}
}
```

## 读取输出

- `peers` 显示纳入、仅限背景、未核实、失配或重复。比较轴出现 UNSTABLE 或 INSUFFICIENT 时只报告限制，不作稳定排序。
- `actions` 逐问题报告裁定执行状态。`blockers` 是尚未解决的核心问题。`missing_reports` 表示缺席、无效或过期的审稿报告。
- `next` 的 ITERATE 只提示仍有范围内的工作。STOP 开头的结果均须说明停止原因。REVIEW_COMPLETE 仅表示本份记录已闭环，不能据此宣称可以投稿、结果真实或必然录用。
- 普通模式有效记录返回 0。`--strict` 对尚未闭环的记录返回 1。格式错误返回 2。示例含一项待做消融和一项顺序不稳定的对比，严格模式预期返回 1。
