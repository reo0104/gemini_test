from typing import Any
from models import AlgorithmMeta, TraceStep

CORRECT_CODE = [
    "def factorial(n):",
    "    if n <= 1:              # 終了条件（ベースケース）",
    "        return 1",
    "    sub = factorial(n - 1)  # 自分自身を呼び出す",
    "    return n * sub          # 戻ってきた結果に n を掛ける",
]

BUGGY_CODE = [
    "def factorial_buggy(n):",
    "    # 罠: 終了条件（if n <= 1）を書き忘れた！",
    "    sub = factorial_buggy(n - 1)",
    "    return n * sub",
]

META = AlgorithmMeta(
    id="recursion_factorial",
    title="再帰関数（階乗）",
    subtitle="コールスタックが積まれて戻る動きを可視化",
    difficulty="中級",
    category="再帰とコールスタック",
    summary=(
        "関数の中から自分自身を呼び出す『再帰』で階乗 n!（例: 4! = 4×3×2×1 = 24）を計算します。"
        "呼び出しが箱のように積み上がり（往路）、終了条件で折り返して結果が戻る（復路）様子を見られます。"
    ),
    pitfall_title="関数が自分を呼ぶと、さっきの変数 n はどうなるの？",
    pitfall_description=(
        "再帰で一番混乱するのは『n の値が上書きされないの？』という疑問です。"
        "実は関数を呼ぶたびにコンピュータのメモリ（コールスタック）に新しい専用の箱が作られ、"
        "前の箱は『答えが返ってくるまで待機』します。また終了条件（ベースケース）を忘れると"
        "箱が永遠に積み上がり、RecursionError（スタックオーバーフロー）でクラッシュします。"
    ),
    key_takeaways=[
        "呼び出しごとに『別の箱（スタックフレーム）』が作られるので、それぞれの n は独立して保たれる",
        "行き（呼び出し）で問題を小さく分解し、帰り（return）で答えを組み立てる",
        "必ず止まるための終了条件（ベースケース: `if n <= 1: return 1`）が必須",
    ],
    code=CORRECT_CODE,
    buggy_code=BUGGY_CODE,
    buggy_label="よくあるミス：終了条件を忘れてスタックオーバーフローする版",
    default_params={"n": 4},
)


def _diff_vars(prev: dict[str, Any], curr: dict[str, Any]) -> list[str]:
    return [k for k, v in curr.items() if prev.get(k) != v]


def simulate(params: dict[str, Any], buggy_mode: bool = False) -> tuple[list[TraceStep], dict[str, Any], dict[str, Any]]:
    raw_n = params.get("n", 4)
    try:
        n = int(raw_n)
    except (TypeError, ValueError):
        n = 4
    n = max(1, min(6, n))
    clean_params = {"n": n}

    steps: list[TraceStep] = []
    prev_vars: dict[str, Any] = {}
    stack: list[dict[str, Any]] = []
    output: list[str] = [f"factorial({n}) を計算開始"]
    max_depth = 0
    frame_counter = 0

    def push(
        line: int,
        phase: str,
        title: str,
        explanation: str,
        variables: dict[str, Any],
        direction: str,
        final_result: int | None = None,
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
                    "target_n": n,
                    "stack": [dict(f) for f in stack],
                    "direction": direction,
                    "final_result": final_result,
                    "max_depth": max_depth,
                    "buggy_mode": buggy_mode,
                },
            )
        )

    if not buggy_mode:
        def run_correct(curr: int) -> int:
            nonlocal max_depth, frame_counter
            frame_counter += 1
            fid = frame_counter
            frame = {
                "id": fid,
                "func": f"factorial({curr})",
                "n": curr,
                "status": "active",
                "waiting_expr": None,
                "return_value": None,
            }
            stack.append(frame)
            max_depth = max(max_depth, len(stack))

            push(
                line=1,
                phase="push",
                title=f"新しい箱 factorial({curr}) を積む",
                explanation=f"コールスタックの深さ {len(stack)} に factorial({curr}) の専用メモリ領域（箱）が作られました。",
                variables={"現在のn": curr, "スタック深さ": len(stack)},
                direction="down",
            )

            is_base = curr <= 1
            push(
                line=2,
                phase="check",
                title=f"終了条件をチェック: {curr} <= 1 ?",
                explanation=(
                    f"{curr} <= 1 は True！ここが折り返し地点（ベースケース）です。もう自分自身は呼び出しません。"
                    if is_base
                    else f"{curr} <= 1 は False。まだ答えがわからないので、1つ小さい factorial({curr - 1}) の力を借ります。"
                ),
                variables={"現在のn": curr, "スタック深さ": len(stack)},
                direction="base" if is_base else "down",
                expression=f"{curr} <= 1",
                expression_result=is_base,
            )

            if is_base:
                frame["status"] = "base"
                frame["return_value"] = 1
                output.append(f"折り返し！ factorial({curr}) → 1 を返す")
                push(
                    line=3,
                    phase="base_case",
                    title="ベースケース到達！ 1 を返して折り返す",
                    explanation="1! = 1 は計算しなくても確定なので、呼び出し元の箱へ 1 を返します。ここから復路（戻りフェーズ）です！",
                    variables={"現在のn": curr, "返り値": 1, "スタック深さ": len(stack)},
                    direction="up",
                )
                stack.pop()
                return 1

            frame["status"] = "waiting"
            frame["waiting_expr"] = f"{curr} × factorial({curr - 1}) の返事待ち..."
            push(
                line=4,
                phase="push",
                title=f"factorial({curr - 1}) を呼び出して一時停止",
                explanation=(
                    f"factorial({curr}) は『{curr} × (factorial({curr - 1})の結果)』を計算したいので、"
                    f"一旦ここで待機状態になり、上に factorial({curr - 1}) を積み上げます。"
                ),
                variables={"現在のn": curr, "呼び出し先": f"factorial({curr - 1})", "スタック深さ": len(stack)},
                direction="down",
            )

            sub = run_correct(curr - 1)

            frame["status"] = "returning"
            result = curr * sub
            frame["waiting_expr"] = f"{curr} × {sub} = {result}"
            frame["return_value"] = result
            output.append(f"戻り計算: factorial({curr}) = {curr} × {sub} = {result}")
            push(
                line=5,
                phase="return",
                title=f"答えが戻ってきた！ {curr} × {sub} = {result}",
                explanation=(
                    f"待っていた factorial({curr - 1}) から {sub} が返ってきました！"
                    f"自分の箱に覚えていた n={curr} と掛けて {result} を計算し、さらに下の箱へ返します。"
                ),
                variables={"現在のn": curr, "sub": sub, "返り値": result, "スタック深さ": len(stack)},
                direction="up",
            )
            stack.pop()
            return result

        final = run_correct(n)
        output.append(f"最終結果: {n}! = {final}")
        push(
            line=5,
            phase="done",
            title=f"完了！ {n}! = {final}",
            explanation=f"すべての箱が片付き、最終結果 {final} が得られました。最大スタック深さは {max_depth} 段でした。",
            variables={"n": n, "最終結果": final, "最大深さ": max_depth},
            direction="done",
            final_result=final,
        )
        stats = {"final_result": final, "max_depth": max_depth, "overflow": False}
    else:
        # Buggy mode: no base case -> simulate until depth 7 and crash!
        limit_depth = 7
        curr = n
        for step_d in range(limit_depth):
            frame_counter += 1
            frame = {
                "id": frame_counter,
                "func": f"factorial_buggy({curr})",
                "n": curr,
                "status": "error" if step_d == limit_depth - 1 else "waiting",
                "waiting_expr": f"{curr} × factorial_buggy({curr - 1}) 待ち..." if step_d < limit_depth - 1 else "メモリ限界！",
                "return_value": None,
            }
            stack.append(frame)
            max_depth = len(stack)
            is_negative = curr <= 0
            if step_d < limit_depth - 1:
                push(
                    line=3,
                    phase="bug" if is_negative else "push",
                    title=(
                        f"危険！n = {curr} でも止まらない！"
                        if is_negative
                        else f"factorial_buggy({curr}) → ({curr - 1}) を呼び出し"
                    ),
                    explanation=(
                        f"終了条件がないため、n が 1 を通り過ぎて {curr} になっても呼び出しが止まりません！スタックが際限なく積まれていきます。"
                        if is_negative
                        else f"終了条件のチェックが存在しないため、そのまま factorial_buggy({curr - 1}) を呼び出します。"
                    ),
                    variables={"現在のn": curr, "スタック深さ": len(stack)},
                    direction="error" if is_negative else "down",
                )
            else:
                output.append("💥 RecursionError: maximum recursion depth exceeded!")
                push(
                    line=3,
                    phase="bug",
                    title="💥 RecursionError（スタックオーバーフロー）！",
                    explanation=(
                        "終了条件（ベースケース）がないため関数呼び出しが無限に積み上がり、メモリの上限に達してクラッシュしました！"
                        "再帰関数には必ず『ここで止まる』という条件が必要です。"
                    ),
                    variables={"現在のn": curr, "スタック深さ": f"{len(stack)} (限界突破!)"},
                    direction="error",
                )
            curr -= 1
        stats = {"final_result": None, "max_depth": max_depth, "overflow": True}

    return steps, stats, clean_params
