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
    emoji="🍽️",
    title="スタック（Stack）",
    friendly_title="最後に積んだものから取り出す「記憶の入れ物」",
    subtitle="後入れ先出し（LIFO）の性質を使った括弧の整合性チェック",
    difficulty="ちょいムズ",
    category="データ構造（スタック）",
    summary=(
        "「({[]})」のようなカッコの並びが正しく閉じているかを、"
        "カフェのお皿みたいに『上に積んで、上から取る』入れ物（スタック）だけで見抜く面白いアイデアです。"
    ),
    analogy_title="たとえるなら…「カフェの積み上げたお皿（上からしか取れない）」",
    analogy_text=(
        "開きカッコが来たらお皿を上に積み、閉じカッコが来たら『一番上のお皿』とペアになるかチェックして片付けます。"
        "最後にテーブルのお皿がぜんぶ片付けば完璧！"
    ),
    real_world_uses=[
        "ブラウザの「← 戻る」ボタン（直前に見たページから順に戻る）",
        "ワードやペイントの「やり直し（Ctrl+Z）」機能",
        "電卓アプリの数式カッコ計算やコードのエラーチェック",
    ],
    pitfall_title="「開く数」と「閉じる数」が同じならOKじゃないの？",
    pitfall_description=(
        "パッと見は『( と ) の数が同じなら大丈夫そう』に思えますよね。"
        "でも `([)]` のように種類がねじれて交差していたり、`)(` のように逆向きだったりすると、数だけ数える方法では見抜けないんです！"
    ),
    key_takeaways=[
        "上に積む（入れる）＆ 一番上から取る、という超シンプルな箱が「スタック」",
        "直前に開いたカッコが常に一番上にあるので、ねじれをすぐ見抜ける！",
        "「失敗実験」では、個数だけ数える方法だと `([)]` にだまされる様子が見られます",
    ],
    code=CORRECT_CODE,
    buggy_code=BUGGY_CODE,
    buggy_label="失敗実験：個数だけ数えて『ねじれ』を見逃すパターン",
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
    output: list[str] = [f"「{expr}」のカッコが正しく閉じているかチェック！"]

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
        friendly_expr: str | None = None,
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
                friendly_expr=friendly_expr,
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
            title=f"開きカッコの数を数える → {opens} 個",
            explanation=f"順番をまったく見ずに、開きカッコがぜんぶで何個あるかだけ数えます。合計 {opens} 個です。",
            variables={"文字": expr, "開きの数": opens},
            current_index=None,
        )
        push(
            line=4,
            phase="check",
            title=f"閉じカッコの数を数える → {closes} 個",
            explanation=f"こちらも順番は見ずに、閉じカッコの数だけ数えます。合計 {closes} 個です。",
            variables={"文字": expr, "開きの数": opens, "閉じの数": closes},
            current_index=None,
        )
        is_wrong = buggy_result != gt_valid
        output.append(f"個数チェックの答え: {'OK' if buggy_result else 'NG'}（本当は {'OK' if gt_valid else 'NG'}）")
        push(
            line=5,
            phase="bug" if is_wrong else "done",
            title=(
                "😱 だまされた！ねじれているのに「OK」と判定してしまった！"
                if is_wrong
                else f"今回はたまたま一致（`([)]` や `)(` で試してみて！）"
            ),
            explanation=(
                f"数は {opens} 個と {closes} 個で同じですが、カッコの順番がぐちゃぐちゃに交差しています！だから「お皿タワー（スタック）」が必要なんです。"
                if is_wrong
                else f"今回は個数だけでも当たりましたが、下のボタンから「ねじれ `([)]`」や「逆順 `)(`」を選ぶとだまされる様子が見られます！"
            ),
            variables={"開きの数": opens, "閉じの数": closes, "この判定": "OK" if buggy_result else "NG", "本当は": "OK" if gt_valid else "NG"},
            current_index=None,
            verdict="invalid" if is_wrong else ("valid" if buggy_result else "invalid"),
            error_reason="数だけ数えても、カッコのねじれ（例: ([)]）や逆向き（例: )(）は見抜けません" if is_wrong else None,
            expression=f"{opens} == {closes}",
            friendly_expr=f"開きの数({opens})と閉じの数({closes})は同じ？",
            expression_result=buggy_result,
        )
        return steps, {"is_valid": buggy_result, "ground_truth": gt_valid, "max_stack": 0}, clean_params

    push(
        line=3,
        phase="init",
        title="空のお皿スタンドを用意！",
        explanation="左から1文字ずつ見ていきます。「開きカッコ」を見つけたら右のタワーに積み、「閉じカッコ」が来たら一番上とペアにして片付けます！",
        variables={"文字": expr, "積んだお皿": "なし"},
        current_index=None,
    )

    for idx, ch in enumerate(chars):
        statuses[idx] = "current"
        stack_str = "".join(s["char"] for s in stack)
        push(
            line=4,
            phase="loop",
            title=f"{idx + 1}文字目「{ch}」をチェック",
            explanation=f"つぎの文字は「{ch}」です。開きカッコならタワーに積み、閉じカッコなら一番上のお皿と照らし合わせます。",
            variables={"いまの文字": ch, "積んだお皿": stack_str or "なし"},
            current_index=idx,
        )

        if ch in "([{":
            stack.append({"char": ch, "source_index": idx, "highlight": "pushing"})
            max_stack = max(max_stack, len(stack))
            statuses[idx] = "pushed"
            stack_str = "".join(s["char"] for s in stack)
            output.append(f"「{ch}」をタワーの上に積んだ！ → [{stack_str}]")
            push(
                line=6,
                phase="push",
                title=f"🍽️ 開きカッコ「{ch}」を一番上に積む！",
                explanation=f"「{ch}」は開きカッコなので、あとでペアの閉じカッコが来るまでタワーの一番上に置いておきます。",
                variables={"いまの文字": ch, "積んだお皿": stack_str},
                current_index=idx,
                expression=f"'{ch}' in '([{{'",
                friendly_expr=f"「{ch}」は開きカッコ？",
                expression_result=True,
            )
            stack[-1]["highlight"] = "normal"
        elif ch in ")]}":
            expected = pairs[ch]
            if not stack:
                statuses[idx] = "error"
                output.append(f"💥 不一致！タワーが空なのに「{ch}」が来た")
                push(
                    line=9,
                    phase="bug",
                    title=f"💥 相手がいない！タワーが空なのに「{ch}」が来た",
                    explanation=f"閉じカッコ「{ch}」とペアになる「{expected}」を探しましたが、タワーは空っぽ！正しくない並びと判明しました。",
                    variables={"いまの文字": ch, "ほしい相手": expected, "積んだお皿": "空っぽ"},
                    current_index=idx,
                    verdict="invalid",
                    error_reason=f"「{ch}」とペアになる開きカッコがありません",
                    expression="not stack",
                    friendly_expr="タワーは空っぽ？",
                    expression_result=True,
                )
                return steps, {"is_valid": False, "max_stack": max_stack}, clean_params

            top = stack[-1]
            if top["char"] != expected:
                top["highlight"] = "mismatch"
                statuses[idx] = "error"
                output.append(f"💥 ねじれ発見！一番上は「{top['char']}」なのに「{ch}」が来た")
                push(
                    line=9,
                    phase="bug",
                    title=f"💥 ねじれ発見！「{top['char']}」と「{ch}」はペアじゃない",
                    explanation=(
                        f"閉じカッコ「{ch}」が来たので一番上のお皿を見ると「{top['char']}」でした。"
                        f"ほしいのは「{expected}」なので噛み合いません！ここでNG確定です。"
                    ),
                    variables={"いまの文字": ch, "一番上のお皿": top["char"], "ほしい相手": expected},
                    current_index=idx,
                    verdict="invalid",
                    error_reason=f"直前に開いた「{top['char']}」を閉じる前に「{ch}」が来てしまいました",
                    expression=f"'{top['char']}' != '{expected}'",
                    friendly_expr=f"一番上({top['char']})は {ch} の正しいペア？",
                    expression_result=False,
                )
                return steps, {"is_valid": False, "max_stack": max_stack}, clean_params

            top["highlight"] = "matching"
            push(
                line=8,
                phase="match",
                title=f"✨ ペア成立！「{top['char']}」と「{ch}」がぴったり一致",
                explanation=(
                    f"タワーの一番上にあった「{top['char']}」と、いま読んだ「{ch}」がぴったりペア！"
                    "お皿を1枚すっと片付けます。"
                ),
                variables={"いまの文字": ch, "一番上のお皿": top["char"]},
                current_index=idx,
                expression=f"stack.pop() ('{top['char']}') == '{expected}'",
                friendly_expr=f"一番上({top['char']})は {ch} の正しいペア？",
                expression_result=True,
            )
            popped = stack.pop()
            statuses[popped["source_index"]] = "matched"
            statuses[idx] = "matched"
            stack_str = "".join(s["char"] for s in stack)
            output.append(f"ペア成立！「{popped['char']}」＋「{ch}」を片付けた → 残り [{stack_str}]")

    is_empty = len(stack) == 0
    if is_empty:
        output.append("🎉 タワーが空っぽ！ぜんぶ正しく閉じています")
        push(
            line=10,
            phase="done",
            title="🎉 完璧！ぜんぶのお皿がキレイに片付きました！",
            explanation="最後まで読み終わって、タワーに残ったお皿もゼロ！開きっぱなしもねじれもない、完璧なカッコ並びです。",
            variables={"残りのお皿": "ゼロ！", "判定": "OK（正しい）"},
            current_index=None,
            verdict="valid",
            expression="len(stack) == 0",
            friendly_expr="タワーのお皿はぜんぶ片付いた？",
            expression_result=True,
        )
    else:
        for item in stack:
            item["highlight"] = "mismatch"
            statuses[item["source_index"]] = "error"
        rem = "".join(s["char"] for s in stack)
        output.append(f"💥 閉じ忘れ！[{rem}] がタワーに残ってしまった")
        push(
            line=10,
            phase="bug",
            title=f"💥 閉じ忘れ！タワーに「{rem}」が残っちゃった",
            explanation=f"最後まで読み終わりましたが、タワーに「{rem}」が片付かず残っています。閉じカッコが足りないのでNGです！",
            variables={"残りのお皿": rem, "判定": "NG（閉じ忘れ）"},
            current_index=None,
            verdict="invalid",
            error_reason=f"開きカッコ「{rem}」が閉じられていません",
            expression="len(stack) == 0",
            friendly_expr="タワーのお皿はぜんぶ片付いた？",
            expression_result=False,
        )

    return steps, {"is_valid": is_empty, "max_stack": max_stack}, clean_params
