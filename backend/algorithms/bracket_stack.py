from typing import Any
from models import AlgorithmMeta, TraceStep

CORRECT_CODE = [
    "def is_valid_brackets(text):",
    "    pairs = {')': '(', ']': '[', '}': '{'}",
    "    stack = []",
    "    for ch in text:",
    "        if ch in '([{':",
    "            stack.append(ch)",
    "        elif ch in ')]}':",
    "            if not stack or stack.pop() != pairs[ch]:",
    "                return False",
    "    return len(stack) == 0",
]

BUGGY_CODE = [
    "def is_valid_brackets_buggy(text):",
    "    # 罠: 開きと閉じの「個数」だけ数えて順番を無視！",
    "    opens = text.count('(') + text.count('[') + text.count('{')",
    "    closes = text.count(')') + text.count(']') + text.count('}')",
    "    return opens == closes    # '([)]' でも True になってしまう！",
]

META = AlgorithmMeta(
    id="bracket_stack",
    title="スタック（括弧チェック）",
    subtitle="あと入れ先出し（LIFO）で入れ子構造を検証",
    difficulty="中級",
    category="データ構造（スタック）",
    summary=(
        "プログラムのコードや数式の括弧 `({[]})` が正しく閉じているかを、"
        "スタック（最後に積んだものを最初に取り出す仕組み）を使って1文字ずつ判定します。"
    ),
    pitfall_title="なぜ「開き括弧と閉じ括弧の数を数えるだけ」ではダメなの？",
    pitfall_description=(
        "初心者はつい『( と ) の数が同じならOK』と考えがちですが、`([)]` や `)(` のように数は合っていても"
        "順番が交差しているケースを誤判定してしまいます。直前に開いた括弧を覚える『スタック』を使うことで、"
        "正しい入れ子構造かどうかを正確に判定できます。"
    ),
    key_takeaways=[
        "スタックは『本の山』と同じ：上に積んで（push）、一番上から取る（pop）＝ LIFO",
        "開き括弧を見つけたら積み、閉じ括弧が来たら一番上とペアになっているか確認する",
        "最後にスタックが空（`len(stack) == 0`）なら、閉じ忘れもなく完璧に一致！",
    ],
    code=CORRECT_CODE,
    buggy_code=BUGGY_CODE,
    buggy_label="よくあるミス：個数だけ数えて順番を無視する版",
    default_params={"expression": "({[]})"},
)


def _diff_vars(prev: dict[str, Any], curr: dict[str, Any]) -> list[str]:
    return [k for k, v in curr.items() if prev.get(k) != v]


def simulate(params: dict[str, Any], buggy_mode: bool = False) -> tuple[list[TraceStep], dict[str, Any], dict[str, Any]]:
    raw_expr = str(params.get("expression", "({[]})")).strip()
    allowed = [c for c in raw_expr if c in "()[]{}"]
    if not allowed:
        allowed = list("({[]})")
    allowed = allowed[:14]
    expr = "".join(allowed)
    clean_params = {"expression": expr}

    pairs = {")": "(", "]": "[", "}": "{"}
    steps: list[TraceStep] = []
    prev_vars: dict[str, Any] = {}
    output: list[str] = [f"入力文字列: '{expr}' を検証開始"]

    chars = list(expr)
    statuses: list[str] = ["pending"] * len(chars)
    stack: list[dict[str, Any]] = []
    max_stack = 0

    def push(
        line: int,
        phase: str,
        title: str,
        explanation: str,
        variables: dict[str, Any],
        current_index: int | None,
        verdict: str = "running",
        error_reason: str | None = None,
        expression: str | None = None,
        expression_result: bool | None = None,
    ) -> None:
        nonlocal prev_vars
        changed = _diff_vars(prev_vars, variables)
        prev_vars = dict(variables)
        steps.append(
            TraceStep(
                step_index=len(steps),
                line=line,
                phase=phase,
                title=title,
                explanation=explanation,
                expression=expression,
                expression_result=expression_result,
                variables=dict(variables),
                changed_vars=changed,
                output=list(output),
                visual={
                    "chars": chars,
                    "current_index": current_index,
                    "statuses": list(statuses),
                    "stack": [dict(s) for s in stack],
                    "verdict": verdict,
                    "error_reason": error_reason,
                    "buggy_mode": buggy_mode,
                },
            )
        )

    if buggy_mode:
        # Compute ground truth to show discrepancy
        gt_stack: list[str] = []
        gt_valid = True
        for c in chars:
            if c in "([{":
                gt_stack.append(c)
            elif c in ")]}":
                if not gt_stack or gt_stack.pop() != pairs[c]:
                    gt_valid = False
                    break
        if gt_stack:
            gt_valid = False

        opens = sum(1 for c in chars if c in "([{")
        closes = sum(1 for c in chars if c in ")]}")
        buggy_result = opens == closes

        push(
            line=3,
            phase="check",
            title=f"開き括弧の個数をカウント: {opens} 個",
            explanation=f"文字列全体から `(`, `[`, `{{` の合計個数だけを数えます（順番は見ません）。合計 {opens} 個です。",
            variables={"text": expr, "opens": opens},
            current_index=None,
        )
        push(
            line=4,
            phase="check",
            title=f"閉じ括弧の個数をカウント: {closes} 個",
            explanation=f"文字列全体から `)`, `]`, `}}` の合計個数だけを数えます。合計 {closes} 個です。",
            variables={"text": expr, "opens": opens, "closes": closes},
            current_index=None,
        )
        is_wrong = buggy_result != gt_valid
        output.append(f"バグ版の判定: {buggy_result}（本来の正解: {gt_valid}）")
        push(
            line=5,
            phase="bug" if is_wrong else "done",
            title=(
                f"誤判定発生！本来は {gt_valid} なのに {buggy_result} を返した"
                if is_wrong
                else f"たまたま一致（{buggy_result}）— `([)]` や `)(` で試してみて！"
            ),
            explanation=(
                f"個数は {opens} == {closes} で一致していますが、括弧の入れ子順番が壊れています！順番を覚える『スタック』が必要です。"
                if is_wrong
                else f"今回は個数カウントでも {buggy_result} になりましたが、入力を `([)]` や `)(` に変えると誤判定するバグが露出します！"
            ),
            variables={"opens": opens, "closes": closes, "バグ版の答え": buggy_result, "本来の正解": gt_valid},
            current_index=None,
            verdict="invalid" if is_wrong else ("valid" if buggy_result else "invalid"),
            error_reason="個数だけでは括弧の交差（例: ([)]）や逆順（例: )(）を見抜けません" if is_wrong else None,
            expression=f"{opens} == {closes}",
            expression_result=buggy_result,
        )
        return steps, {"is_valid": buggy_result, "ground_truth": gt_valid, "max_stack": 0}, clean_params

    # Correct stack algorithm
    push(
        line=3,
        phase="init",
        title="空のスタックを用意",
        explanation="これから文字列を左から1文字ずつ読み込みます。まだ閉じていない『開き括弧』をスタックに積んで記憶します。",
        variables={"text": expr, "stack": "[]"},
        current_index=None,
    )

    for idx, ch in enumerate(chars):
        statuses[idx] = "current"
        stack_str = "".join(s["char"] for s in stack)
        push(
            line=4,
            phase="loop",
            title=f"{idx + 1}文字目 '{ch}' を読み込み",
            explanation=f"インデックス {idx} の文字 '{ch}' に注目します。現在のスタックは [{stack_str}] です。",
            variables={"index": idx, "ch": ch, "stack": f"[{stack_str}]"},
            current_index=idx,
        )

        if ch in "([{":
            stack.append({"char": ch, "source_index": idx, "highlight": "pushing"})
            max_stack = max(max_stack, len(stack))
            statuses[idx] = "pushed"
            stack_str = "".join(s["char"] for s in stack)
            output.append(f"'{ch}' をスタックに積む (push) → [{stack_str}]")
            push(
                line=6,
                phase="push",
                title=f"開き括弧 '{ch}' をスタックに積む（Push）",
                explanation=f"'{ch}' は開き括弧なので、対応する閉じ括弧が来るまでスタックの一番上に積んで覚えておきます。",
                variables={"index": idx, "ch": ch, "stack": f"[{stack_str}]"},
                current_index=idx,
                expression=f"'{ch}' in '([{{'",
                expression_result=True,
            )
            stack[-1]["highlight"] = "normal"
        elif ch in ")]}":
            expected = pairs[ch]
            if not stack:
                statuses[idx] = "error"
                output.append(f"エラー！'{ch}' に対応する開き括弧がスタックにありません")
                push(
                    line=9,
                    phase="bug",
                    title=f"不一致！スタックが空なのに '{ch}' が来た",
                    explanation=f"閉じ括弧 '{ch}' の相方である '{expected}' を取り出したいのに、スタックが空っぽです。即座に False を返します。",
                    variables={"index": idx, "ch": ch, "期待する相方": expected, "stack": "[] (空)"},
                    current_index=idx,
                    verdict="invalid",
                    error_reason=f"'{ch}' に対応する開き括弧がありません",
                    expression="not stack",
                    expression_result=True,
                )
                return steps, {"is_valid": False, "max_stack": max_stack}, clean_params

            top = stack[-1]
            if top["char"] != expected:
                top["highlight"] = "mismatch"
                statuses[idx] = "error"
                output.append(f"エラー！一番上は '{top['char']}' だが '{ch}' の相方は '{expected}'")
                push(
                    line=9,
                    phase="bug",
                    title=f"ペア不一致！ '{top['char']}' と '{ch}' は噛み合わない",
                    explanation=(
                        f"閉じ括弧 '{ch}' が来たのでスタックの一番上を見ると '{top['char']}' でした。"
                        f"必要なのは '{expected}' なので入れ子が崩れています！False を返します。"
                    ),
                    variables={
                        "index": idx,
                        "ch": ch,
                        "取り出した文字": top["char"],
                        "期待する相方": expected,
                    },
                    current_index=idx,
                    verdict="invalid",
                    error_reason=f"直前の開き括弧 '{top['char']}' と閉じ括弧 '{ch}' の種類が一致しません",
                    expression=f"'{top['char']}' != '{expected}'",
                    expression_result=True,
                )
                return steps, {"is_valid": False, "max_stack": max_stack}, clean_params

            top["highlight"] = "matching"
            push(
                line=8,
                phase="match",
                title=f"ペア成立！ '{top['char']}' と '{ch}' が一致",
                explanation=(
                    f"スタックの一番上にあった '{top['char']}' と、今読んだ '{ch}' がぴったりペアになりました！"
                    "スタックから取り除きます（Pop）。"
                ),
                variables={"index": idx, "ch": ch, "取り出した文字": top["char"], "期待する相方": expected},
                current_index=idx,
                expression=f"stack.pop() ('{top['char']}') == '{expected}'",
                expression_result=True,
            )
            popped = stack.pop()
            statuses[popped["source_index"]] = "matched"
            statuses[idx] = "matched"
            stack_str = "".join(s["char"] for s in stack)
            output.append(f"ペア成立: '{popped['char']}' + '{ch}' (pop) → 残り [{stack_str}]")

    is_empty = len(stack) == 0
    if is_empty:
        output.append("すべての括弧が正しく対応しています → True")
        push(
            line=10,
            phase="done",
            title="完璧！すべての括弧が正しく閉じました（True）",
            explanation="すべての文字を読み終わり、スタックも空っぽです！開きっぱなしの括弧もなく、完全に正しい括弧列です。",
            variables={"残りスタック": "[] (空)", "返り値": True},
            current_index=None,
            verdict="valid",
            expression="len(stack) == 0",
            expression_result=True,
        )
    else:
        for item in stack:
            item["highlight"] = "mismatch"
            statuses[item["source_index"]] = "error"
        rem = "".join(s["char"] for s in stack)
        output.append(f"エラー！閉じられていない括弧 [{rem}] が残りました → False")
        push(
            line=10,
            phase="bug",
            title=f"閉じ忘れ！スタックに [{rem}] が残った（False）",
            explanation=f"最後まで読み終わりましたが、スタックに '{rem}' が残っています。閉じ括弧が足りないため False を返します。",
            variables={"残りスタック": f"[{rem}]", "返り値": False},
            current_index=None,
            verdict="invalid",
            error_reason=f"開き括弧 '{rem}' が閉じられていません",
            expression="len(stack) == 0",
            expression_result=False,
        )

    return steps, {"is_valid": is_empty, "max_stack": max_stack}, clean_params
