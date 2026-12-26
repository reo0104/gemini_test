from typing import Any
from models import AlgorithmMeta, TraceStep

CORRECT_CODE = [
    "def fizzbuzz(n):",
    "    for i in range(1, n + 1):",
    "        if i % 15 == 0:",
    "            print('FizzBuzz')",
    "        elif i % 3 == 0:",
    "            print('Fizz')",
    "        elif i % 5 == 0:",
    "            print('Buzz')",
    "        else:",
    "            print(i)",
]

BUGGY_CODE = [
    "def fizzbuzz_buggy(n):",
    "    for i in range(1, n + 1):",
    "        if i % 3 == 0:        # 罠: 15もここで引っかかる！",
    "            print('Fizz')",
    "        elif i % 5 == 0:",
    "            print('Buzz')",
    "        elif i % 15 == 0:     # ここには絶対に到達しない",
    "            print('FizzBuzz')",
    "        else:",
    "            print(i)",
]

META = AlgorithmMeta(
    id="fizzbuzz",
    title="FizzBuzz",
    subtitle="if / elif の順番が生む落とし穴",
    difficulty="初級",
    category="条件分岐とループ",
    summary=(
        "1からnまでの数字を順に調べ、3の倍数ならFizz、5の倍数ならBuzz、"
        "両方の倍数（15の倍数）ならFizzBuzzと出力する定番問題です。"
    ),
    pitfall_title="なぜ「15の倍数」を一番最初に書く必要があるの？",
    pitfall_description=(
        "if / elif は上から順番にチェックされ、最初に True になったブロックだけを実行して残りを飛ばします。"
        "もし『3の倍数』を先に書くと、15は3でも割り切れるため 'Fizz' で処理が終わってしまい、"
        "後ろにある『15の倍数』の判定に二度と到達しません。"
    ),
    key_takeaways=[
        "if / elif は『狭い（厳しい）条件』を上に、『広い条件』を下に書くのが鉄則",
        "剰余演算子 `%` は『割り算の余り』を返す。余りが 0 なら割り切れる（倍数）",
        "15の倍数 = 3と5の公倍数。`i % 3 == 0 and i % 5 == 0` と書いても同じ",
    ],
    code=CORRECT_CODE,
    buggy_code=BUGGY_CODE,
    buggy_label="よくあるミス：3の倍数を先に書いてしまった版",
    default_params={"n": 15},
)


def _diff_vars(prev: dict[str, Any], curr: dict[str, Any]) -> list[str]:
    return [k for k, v in curr.items() if prev.get(k) != v]


def simulate(params: dict[str, Any], buggy_mode: bool = False) -> tuple[list[TraceStep], dict[str, Any], dict[str, Any]]:
    raw_n = params.get("n", 15)
    try:
        n = int(raw_n)
    except (TypeError, ValueError):
        n = 15
    n = max(1, min(30, n))
    clean_params = {"n": n}

    steps: list[TraceStep] = []
    output: list[str] = []
    results: list[dict[str, Any]] = []
    prev_vars: dict[str, Any] = {}
    bug_hits = 0

    def base_gates() -> list[dict[str, Any]]:
        if not buggy_mode:
            return [
                {"id": "g15", "label": "15の倍数？", "condition": "i % 15 == 0", "status": "idle"},
                {"id": "g3", "label": "3の倍数？", "condition": "i % 3 == 0", "status": "idle"},
                {"id": "g5", "label": "5の倍数？", "condition": "i % 5 == 0", "status": "idle"},
                {"id": "else", "label": "どれでもない", "condition": "else", "status": "idle"},
            ]
        return [
            {"id": "g3", "label": "3の倍数？", "condition": "i % 3 == 0", "status": "idle"},
            {"id": "g5", "label": "5の倍数？", "condition": "i % 5 == 0", "status": "idle"},
            {"id": "g15", "label": "15の倍数？", "condition": "i % 15 == 0", "status": "idle"},
            {"id": "else", "label": "どれでもない", "condition": "else", "status": "idle"},
        ]

    def push(
        line: int,
        phase: str,
        title: str,
        explanation: str,
        variables: dict[str, Any],
        gates: list[dict[str, Any]],
        current_n: int | None,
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
                    "n": n,
                    "current_n": current_n,
                    "mod3": current_n % 3 if current_n is not None else None,
                    "mod5": current_n % 5 if current_n is not None else None,
                    "mod15": current_n % 15 if current_n is not None else None,
                    "gates": [dict(g) for g in gates],
                    "results": [dict(r) for r in results],
                    "buggy_mode": buggy_mode,
                },
            )
        )

    push(
        line=1,
        phase="init",
        title="FizzBuzz を開始",
        explanation=f"n = {n} で関数を開始します。1 から {n} まで1つずつ数字を取り出して、上から順番に条件ゲートを通していきます。",
        variables={"n": n},
        gates=base_gates(),
        current_n=None,
    )

    for i in range(1, n + 1):
        vars_now = {"n": n, "i": i, "i % 3": i % 3, "i % 5": i % 5, "i % 15": i % 15}
        gates = base_gates()
        push(
            line=2,
            phase="loop",
            title=f"i = {i} をチェック開始",
            explanation=f"ループ変数 i が {i} になりました。余りを計算すると 3で割った余りは {i % 3}、5で割った余りは {i % 5} です。",
            variables=vars_now,
            gates=gates,
            current_n=i,
        )

        if not buggy_mode:
            # 1st gate: 15
            cond15 = i % 15 == 0
            gates[0]["status"] = "passed" if cond15 else "failed"
            push(
                line=3,
                phase="check",
                title="ゲート1: 15の倍数か確認",
                explanation=(
                    f"{i} ÷ 15 の余りは {i % 15} です。"
                    + ("余りが 0 なので True！3と5の両方の倍数です。" if cond15 else "0 ではないので False。次の elif へ進みます。")
                ),
                variables=vars_now,
                gates=gates,
                current_n=i,
                expression=f"{i} % 15 == 0",
                expression_result=cond15,
            )
            if cond15:
                gates[1]["status"] = "skipped"
                gates[2]["status"] = "skipped"
                gates[3]["status"] = "skipped"
                output.append("FizzBuzz")
                results.append({"num": i, "value": "FizzBuzz", "kind": "fizzbuzz"})
                push(
                    line=4,
                    phase="match",
                    title="FizzBuzz を出力！",
                    explanation=f"最初の条件に一致したため 'FizzBuzz' を出力します。後ろの elif / else はすべてスキップされます。",
                    variables=vars_now,
                    gates=gates,
                    current_n=i,
                )
                continue

            # 2nd gate: 3
            cond3 = i % 3 == 0
            gates[1]["status"] = "passed" if cond3 else "failed"
            push(
                line=5,
                phase="check",
                title="ゲート2: 3の倍数か確認",
                explanation=(
                    f"{i} ÷ 3 の余りは {i % 3} です。"
                    + ("余りが 0 なので True！3の倍数です。" if cond3 else "0 ではないので False。次の elif へ進みます。")
                ),
                variables=vars_now,
                gates=gates,
                current_n=i,
                expression=f"{i} % 3 == 0",
                expression_result=cond3,
            )
            if cond3:
                gates[2]["status"] = "skipped"
                gates[3]["status"] = "skipped"
                output.append("Fizz")
                results.append({"num": i, "value": "Fizz", "kind": "fizz"})
                push(
                    line=6,
                    phase="match",
                    title="Fizz を出力！",
                    explanation="3の倍数の条件に一致したため 'Fizz' を出力します。残りの条件はスキップされます。",
                    variables=vars_now,
                    gates=gates,
                    current_n=i,
                )
                continue

            # 3rd gate: 5
            cond5 = i % 5 == 0
            gates[2]["status"] = "passed" if cond5 else "failed"
            push(
                line=7,
                phase="check",
                title="ゲート3: 5の倍数か確認",
                explanation=(
                    f"{i} ÷ 5 の余りは {i % 5} です。"
                    + ("余りが 0 なので True！5の倍数です。" if cond5 else "0 ではないので False。最後の else へ進みます。")
                ),
                variables=vars_now,
                gates=gates,
                current_n=i,
                expression=f"{i} % 5 == 0",
                expression_result=cond5,
            )
            if cond5:
                gates[3]["status"] = "skipped"
                output.append("Buzz")
                results.append({"num": i, "value": "Buzz", "kind": "buzz"})
                push(
                    line=8,
                    phase="match",
                    title="Buzz を出力！",
                    explanation="5の倍数の条件に一致したため 'Buzz' を出力します。",
                    variables=vars_now,
                    gates=gates,
                    current_n=i,
                )
                continue

            # else
            gates[3]["status"] = "passed"
            output.append(str(i))
            results.append({"num": i, "value": str(i), "kind": "number"})
            push(
                line=10,
                phase="match",
                title=f"数字 {i} をそのまま出力",
                explanation=f"どの倍数でもなかったため else が実行され、数字 {i} をそのまま出力します。",
                variables=vars_now,
                gates=gates,
                current_n=i,
            )
        else:
            # Buggy order: 3 -> 5 -> 15 -> else
            cond3 = i % 3 == 0
            is_bug_15 = i % 15 == 0
            gates[0]["status"] = "bug_caught" if is_bug_15 else ("passed" if cond3 else "failed")
            push(
                line=3,
                phase="bug" if is_bug_15 else "check",
                title="罠が発生！15が「3の倍数」に捕まった" if is_bug_15 else "ゲート1: 3の倍数か確認",
                explanation=(
                    f"大注目！i = {i} は15の倍数ですが、3でも割り切れるため `if i % 3 == 0` が True になってしまいました！"
                    if is_bug_15
                    else f"{i} ÷ 3 の余りは {i % 3} です。" + ("True なので 'Fizz' を出力します。" if cond3 else "False なので次の elif へ進みます。")
                ),
                variables=vars_now,
                gates=gates,
                current_n=i,
                expression=f"{i} % 3 == 0",
                expression_result=cond3,
            )
            if cond3:
                gates[1]["status"] = "skipped"
                gates[2]["status"] = "skipped"
                gates[3]["status"] = "skipped"
                output.append("Fizz")
                if is_bug_15:
                    bug_hits += 1
                    results.append({"num": i, "value": "Fizz (本来FizzBuzz!)", "kind": "bug"})
                else:
                    results.append({"num": i, "value": "Fizz", "kind": "fizz"})
                push(
                    line=4,
                    phase="bug" if is_bug_15 else "match",
                    title="バグ！FizzBuzz にならず Fizz を出力" if is_bug_15 else "Fizz を出力",
                    explanation=(
                        f"if ブロックが実行された時点で後ろの `elif i % 15 == 0` はスキップされます。"
                        f"そのため {i} が 'FizzBuzz' ではなく誤って 'Fizz' になってしまいました！"
                        if is_bug_15
                        else "3の倍数なので 'Fizz' を出力して次の数字へ進みます。"
                    ),
                    variables=vars_now,
                    gates=gates,
                    current_n=i,
                )
                continue

            cond5 = i % 5 == 0
            gates[1]["status"] = "passed" if cond5 else "failed"
            push(
                line=5,
                phase="check",
                title="ゲート2: 5の倍数か確認",
                explanation=(
                    f"{i} ÷ 5 の余りは {i % 5} です。"
                    + ("True なので 'Buzz' を出力します。" if cond5 else "False なので次の elif へ進みます。")
                ),
                variables=vars_now,
                gates=gates,
                current_n=i,
                expression=f"{i} % 5 == 0",
                expression_result=cond5,
            )
            if cond5:
                gates[2]["status"] = "skipped"
                gates[3]["status"] = "skipped"
                output.append("Buzz")
                results.append({"num": i, "value": "Buzz", "kind": "buzz"})
                push(
                    line=6,
                    phase="match",
                    title="Buzz を出力",
                    explanation="5の倍数なので 'Buzz' を出力します。",
                    variables=vars_now,
                    gates=gates,
                    current_n=i,
                )
                continue

            # Gate 3: 15 (unreachable as True!)
            gates[2]["status"] = "failed"
            push(
                line=7,
                phase="check",
                title="ゲート3: 15の倍数か確認（永遠にFalse）",
                explanation=f"{i} は3の倍数ではないので、15の倍数になることも絶対にありません（False）。この行は実質デッドコードです。",
                variables=vars_now,
                gates=gates,
                current_n=i,
                expression=f"{i} % 15 == 0",
                expression_result=False,
            )

            gates[3]["status"] = "passed"
            output.append(str(i))
            results.append({"num": i, "value": str(i), "kind": "number"})
            push(
                line=10,
                phase="match",
                title=f"数字 {i} をそのまま出力",
                explanation=f"どの条件にも当てはまらず、数字 {i} を出力します。",
                variables=vars_now,
                gates=gates,
                current_n=i,
            )

    push(
        line=2,
        phase="done",
        title="完了！" if bug_hits == 0 else f"完了（バグが {bug_hits} 件発生！）",
        explanation=(
            f"1 から {n} までの FizzBuzz が正しく完了しました！"
            if bug_hits == 0
            else f"処理が終わりましたが、15の倍数がすべて 'Fizz' になるバグが {bug_hits} 件発生しました。正しい版に切り替えて順番の違いを比べてみましょう。"
        ),
        variables={"n": n, "出力数": len(output)},
        gates=base_gates(),
        current_n=None,
    )

    stats = {
        "total_numbers": n,
        "fizzbuzz_count": sum(1 for r in results if r["kind"] == "fizzbuzz"),
        "bug_hits": bug_hits,
    }
    return steps, stats, clean_params
