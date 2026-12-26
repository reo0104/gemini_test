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
    emoji="🚧",
    title="FizzBuzz（フィズバズ）",
    friendly_title="「条件分岐」を上から順にチェックする仕組み",
    subtitle="if文を並べる順番が違うだけで結果が変わる基本ルール",
    difficulty="かんたん",
    category="条件分岐（if / elif）",
    summary=(
        "1から順番に数字をチェックして、3の倍数なら「Fizz」、5の倍数なら「Buzz」、"
        "両方の倍数（15の倍数）なら特別な「FizzBuzz」と呼ぶ、世界中で有名な思考パズルです。"
    ),
    analogy_title="たとえるなら…「VIP専用レーンのある関所チェック」",
    analogy_text=(
        "コンピュータは上から順番にチェックして、最初に当てはまったところで「はい決定！」と終わってしまいます。"
        "だから一番めずらしい『特別ゲスト（15の倍数）』を最初にチェックしないと、手前の『普通のレーン（3の倍数）』に吸い込まれてしまうんです。"
    ),
    real_world_uses=[
        "お店の割引計算（VIP割引 → クーポン割引 → 通常価格の順番）",
        "ゲームのダメージ判定やレアアイテム抽選のルール",
        "メールの自動振り分けフィルター",
    ],
    pitfall_title="なぜ「3と5の両方」をいちばん上に置かないといけないの？",
    pitfall_description=(
        "もし『3でわり切れる？』を一番上に置くと、15番さんが来たときに「おっ、15は3でわり切れるね！はいFizz！」とそこで終了してしまい、"
        "後ろにあるはずの『両方（15）の関所』まで一生たどり着けません。"
    ),
    key_takeaways=[
        "コンピュータは『上から順番』に見て、最初に当たったルールだけを使う",
        "めずらしい条件（特別なルール）ほど上に置くのがコツ！",
        "「わざと失敗してみる実験」に切り替えると、15番さんが手前で捕まる瞬間が見られます",
    ],
    code=CORRECT_CODE,
    buggy_code=BUGGY_CODE,
    buggy_label="失敗実験：『3でわり切れる？』を先に置いてしまったパターン",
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
                {"id": "g15", "label": "3と5の両方でわり切れる？（15の倍数）", "condition": "i % 15 == 0", "status": "idle"},
                {"id": "g3", "label": "3でわり切れる？", "condition": "i % 3 == 0", "status": "idle"},
                {"id": "g5", "label": "5でわり切れる？", "condition": "i % 5 == 0", "status": "idle"},
                {"id": "else", "label": "どれにも当てはまらない", "condition": "else", "status": "idle"},
            ]
        return [
            {"id": "g3", "label": "3でわり切れる？", "condition": "i % 3 == 0", "status": "idle"},
            {"id": "g5", "label": "5でわり切れる？", "condition": "i % 5 == 0", "status": "idle"},
            {"id": "g15", "label": "3と5の両方でわり切れる？（15の倍数）", "condition": "i % 15 == 0", "status": "idle"},
            {"id": "else", "label": "どれにも当てはまらない", "condition": "else", "status": "idle"},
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
        title="関所チェックをスタート！",
        explanation=f"1番さんから {n}番さんまで、ひとりずつ順番に4つの関所を通していきます。どの関所で止まるか見てみましょう！",
        variables={"ゴール(n)": n},
        gates=base_gates(),
        current_n=None,
    )

    for i in range(1, n + 1):
        vars_now = {"ゴール(n)": n, "いまの数(i)": i, "3で割った余り": i % 3, "5で割った余り": i % 5}
        gates = base_gates()
        push(
            line=2,
            phase="loop",
            title=f"{i}番さんがやってきた！",
            explanation=f"つぎは数字の「{i}」をチェックします。上から順番に関所を見ていきますよ。",
            variables=vars_now,
            gates=gates,
            current_n=i,
        )

        if not buggy_mode:
            cond15 = i % 15 == 0
            gates[0]["status"] = "passed" if cond15 else "failed"
            push(
                line=3,
                phase="check",
                title="関所1：3と5の両方（15）でわり切れる？",
                explanation=(
                    f"おおっ！{i} は15でぴったりわり切れます（余り0）！めずらしい特別ゲストです！"
                    if cond15
                    else f"{i} を15で割ると余りは {i % 15}。わり切れないので、つぎの関所へ進みます。"
                ),
                variables=vars_now,
                gates=gates,
                current_n=i,
                expression=f"{i} % 15 == 0",
                friendly_expr=f"{i} は 15 でわり切れる？",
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
                    title="🎉「FizzBuzz」に決定！",
                    explanation=f"{i}番さんは特別関所で「FizzBuzz」に決まりました！決まった瞬間、残りの関所はぜんぶ素通りして次の数字へ進みます。",
                    variables=vars_now,
                    gates=gates,
                    current_n=i,
                )
                continue

            cond3 = i % 3 == 0
            gates[1]["status"] = "passed" if cond3 else "failed"
            push(
                line=5,
                phase="check",
                title="関所2：3でわり切れる？",
                explanation=(
                    f"{i} は3でぴったりわり切れます（余り0）！ここで決まりです。"
                    if cond3
                    else f"{i} を3で割ると余りは {i % 3}。わり切れないので、つぎの関所へ進みます。"
                ),
                variables=vars_now,
                gates=gates,
                current_n=i,
                expression=f"{i} % 3 == 0",
                friendly_expr=f"{i} は 3 でわり切れる？",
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
                    title="✨「Fizz」に決定！",
                    explanation="3の関所で「Fizz」に決まりました！残りの関所は見ずに、つぎの数字へ進みます。",
                    variables=vars_now,
                    gates=gates,
                    current_n=i,
                )
                continue

            cond5 = i % 5 == 0
            gates[2]["status"] = "passed" if cond5 else "failed"
            push(
                line=7,
                phase="check",
                title="関所3：5でわり切れる？",
                explanation=(
                    f"{i} は5でぴったりわり切れます（余り0）！ここで決まりです。"
                    if cond5
                    else f"{i} を5で割ると余りは {i % 5}。どの特別な倍数でもありませんでした。"
                ),
                variables=vars_now,
                gates=gates,
                current_n=i,
                expression=f"{i} % 5 == 0",
                friendly_expr=f"{i} は 5 でわり切れる？",
                expression_result=cond5,
            )
            if cond5:
                gates[3]["status"] = "skipped"
                output.append("Buzz")
                results.append({"num": i, "value": "Buzz", "kind": "buzz"})
                push(
                    line=8,
                    phase="match",
                    title="🌟「Buzz」に決定！",
                    explanation="5の関所で「Buzz」に決まりました！",
                    variables=vars_now,
                    gates=gates,
                    current_n=i,
                )
                continue

            gates[3]["status"] = "passed"
            output.append(str(i))
            results.append({"num": i, "value": str(i), "kind": "number"})
            push(
                line=10,
                phase="match",
                title=f"そのまま「{i}」に決定",
                explanation=f"どの特別な関所にも当てはまらなかったので、そのまま「{i}」と呼びます。",
                variables=vars_now,
                gates=gates,
                current_n=i,
            )
        else:
            cond3 = i % 3 == 0
            is_bug_15 = i % 15 == 0
            gates[0]["status"] = "bug_caught" if is_bug_15 else ("passed" if cond3 else "failed")
            push(
                line=3,
                phase="bug" if is_bug_15 else "check",
                title="😱 あっ！15番さんが手前の「3の関所」に捕まった！" if is_bug_15 else "関所1：3でわり切れる？",
                explanation=(
                    f"ここが見どころ！{i} は本来「FizzBuzz」になるはずの特別ゲストなのに、3でもわり切れるせいで一番上の関所で「はい！」になってしまいました！"
                    if is_bug_15
                    else f"{i} を3で割った余りは {i % 3}。" + ("わり切れるので「Fizz」にします。" if cond3 else "わり切れないので次へ。")
                ),
                variables=vars_now,
                gates=gates,
                current_n=i,
                expression=f"{i} % 3 == 0",
                friendly_expr=f"{i} は 3 でわり切れる？",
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
                    title="💥 失敗！FizzBuzzにならずにFizzで終了" if is_bug_15 else "「Fizz」に決定",
                    explanation=(
                        f"最初に当てはまった時点で後ろの関所はぜんぶスキップされます。"
                        f"3番目の『15の関所』まで届く前に、{i}番さんが間違って「Fizz」になってしまいました！"
                        if is_bug_15
                        else "3でわり切れるので「Fizz」にして次の数字へ進みます。"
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
                title="関所2：5でわり切れる？",
                explanation=(
                    f"{i} は5でわり切れます！ここで「Buzz」に決まります。"
                    if cond5
                    else f"{i} を5で割ると余りは {i % 5}。わり切れないので次へ進みます。"
                ),
                variables=vars_now,
                gates=gates,
                current_n=i,
                expression=f"{i} % 5 == 0",
                friendly_expr=f"{i} は 5 でわり切れる？",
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
                    title="「Buzz」に決定",
                    explanation="5の関所で「Buzz」に決まりました！",
                    variables=vars_now,
                    gates=gates,
                    current_n=i,
                )
                continue

            gates[2]["status"] = "failed"
            push(
                line=7,
                phase="check",
                title="関所3：15でわり切れる？（ここは誰も当たらない…）",
                explanation=f"{i} はすでに「3でわり切れない」と分かっているので、15でわり切れることも絶対にありません。せっかく置いた関所なのに開店休業状態です。",
                variables=vars_now,
                gates=gates,
                current_n=i,
                expression=f"{i} % 15 == 0",
                friendly_expr=f"{i} は 15 でわり切れる？",
                expression_result=False,
            )

            gates[3]["status"] = "passed"
            output.append(str(i))
            results.append({"num": i, "value": str(i), "kind": "number"})
            push(
                line=10,
                phase="match",
                title=f"そのまま「{i}」に決定",
                explanation=f"どの関所にも当てはまらなかったので、そのまま「{i}」と呼びます。",
                variables=vars_now,
                gates=gates,
                current_n=i,
            )

    push(
        line=2,
        phase="done" if bug_hits == 0 else "bug",
        title="🎉 ぜんぶ完了！" if bug_hits == 0 else f"🧪 実験完了：まちがいが {bug_hits} 件おきました！",
        explanation=(
            f"1 から {n} まで、すべての数字が正しく分類できました！上の「失敗実験」ボタンも押して違いを見比べてみてください。"
            if bug_hits == 0
            else f"ルールの順番を変えただけで、15の倍数がぜんぶ「Fizz」になってしまう現象が {bug_hits} 件おきました！「正しい動き」と比べると一目瞭然です。"
        ),
        variables={"ゴール(n)": n, "判定した数": len(output)},
        gates=base_gates(),
        current_n=None,
    )

    stats = {
        "total_numbers": n,
        "fizzbuzz_count": sum(1 for r in results if r["kind"] == "fizzbuzz"),
        "bug_hits": bug_hits,
    }
    return steps, stats, clean_params
