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
    emoji="🪆",
    title="再帰関数（さいきかんすう）",
    friendly_title="自分自身を呼び出して答えを組み立てる仕組み",
    subtitle="大きな問題を「1つ小さい自分」に任せて解くテクニック",
    difficulty="ちょいムズ",
    category="関数の自己呼び出し（階乗）",
    summary=(
        "「4×3×2×1」のような計算をするとき、大きな問題をそのまま解かず、"
        "「1つ小さい計算の結果が分かれば、それに自分を掛けるだけ！」と次々にバトンを渡す考え方（再帰）です。"
    ),
    analogy_title="たとえるなら…「マトリョーシカのお願いリレー」",
    analogy_text=(
        "4番さんが「3番さん、あなたの答えを教えて！」とお願いし、3番さんは2番さんへ…と積み上がっていきます。"
        "一番小さい1番さんが「ぼくは1だよ！」と返事をすると、そこから一気に掛け算しながら答えが戻ってくるんです！"
    ),
    real_world_uses=[
        "パソコンの「フォルダの中のフォルダ…」を全部たどるファイル検索",
        "迷路のゴール探しや、将棋・チェスAIの先読み",
        "木の枝や雪の結晶みたいなフラクタル図形の描画",
    ],
    pitfall_title="「ストップの合図」を忘れるとパソコンはどうなるの？",
    pitfall_description=(
        "1番さんのところで「ここで終わり！」と止めるルールを書き忘れると、"
        "0番さん、-1番さん、-2番さん…と永遠にお願いが積み上がり、パソコンの記憶スペース（メモリ）がパンクしてしまいます。"
    ),
    key_takeaways=[
        "「行き」で小さな仕事に分解して積み上げ、「帰り」で答えを組み立てていく",
        "お願いした人たちは、返事が来るまでじっと待機している（消えない！）",
        "「失敗実験」では、ストップの合図を忘れるとタワーが限界突破してパンクする様子が見られます",
    ],
    code=CORRECT_CODE,
    buggy_code=BUGGY_CODE,
    buggy_label="失敗実験：ストップの合図を忘れてパンクするパターン",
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
    output: list[str] = [f"{n}!（{n}から1まで全部かける）を計算スタート"]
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
                "func": f"{curr}番さん（factorial({curr})）",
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
                title=f"🪆 {curr}番さんが登場！（タワー {len(stack)} 段目）",
                explanation=f"「{curr}!」の答えを求める担当として、{curr}番さんの箱がタワーに積まれました。",
                variables={"いまの担当": f"{curr}番さん", "タワーの高さ": f"{len(stack)}段"},
                direction="down",
            )

            is_base = curr <= 1
            push(
                line=2,
                phase="check",
                title=f"ストップの合図かな？（いま {curr}番さん）",
                explanation=(
                    f"{curr}番さんは一番小さいので、もう誰にもお願いしなくてOK！ここが折り返し地点です。"
                    if is_base
                    else f"{curr}番さんはまだ大きいので、1つ小さい「{curr - 1}番さん」に力を借ります！"
                ),
                variables={"いまの担当": f"{curr}番さん", "タワーの高さ": f"{len(stack)}段"},
                direction="base" if is_base else "down",
                expression=f"{curr} <= 1",
                friendly_expr=f"いちばん小さい「1番さん」に着いた？",
                expression_result=is_base,
            )

            if is_base:
                frame["status"] = "base"
                frame["return_value"] = 1
                output.append(f"折り返し！1番さん「ぼくの答えは 1 だよ！」")
                push(
                    line=3,
                    phase="base_case",
                    title="🏁 折り返し！1番さんが「答えは 1 だよ！」と返す",
                    explanation="1の階乗はそのまま「1」！下の段で待っているお兄さんへ「1」を渡します。ここから帰り道（答え合わせ）です！",
                    variables={"いまの担当": f"{curr}番さん", "渡す答え": 1},
                    direction="up",
                )
                stack.pop()
                return 1

            frame["status"] = "waiting"
            frame["waiting_expr"] = f"「{curr} × ({curr - 1}番さんの答え)」を計算するため返事待ち…"
            push(
                line=4,
                phase="push",
                title=f"📣 {curr}番さん「{curr - 1}番さん、答えを教えて！」",
                explanation=(
                    f"{curr}番さんは自分の数字「{curr}」を覚えながら一時停止して、"
                    f"上に {curr - 1}番さんを呼び出します。"
                ),
                variables={"いまの担当": f"{curr}番さん", "お願いした相手": f"{curr - 1}番さん"},
                direction="down",
            )

            sub = run_correct(curr - 1)

            frame["status"] = "returning"
            result = curr * sub
            frame["waiting_expr"] = f"返事が来た！ {curr} × {sub} = {result}"
            frame["return_value"] = result
            output.append(f"戻り計算: {curr}番さん「{curr} × {sub} = {result} だよ！」")
            push(
                line=5,
                phase="return",
                title=f"✨ 答えが戻ってきた！ {curr} × {sub} = {result}",
                explanation=(
                    f"{curr - 1}番さんから「{sub}」が返ってきました！"
                    f"{curr}番さんは自分の「{curr}」を掛けて「{result}」を作り、さらに下の段へバトンを戻します！"
                ),
                variables={"いまの担当": f"{curr}番さん", "もらった答え": sub, "計算した答え": result},
                direction="up",
            )
            stack.pop()
            return result

        final = run_correct(n)
        output.append(f"🎉 完成！ {n}! = {final}")
        push(
            line=5,
            phase="done",
            title=f"🎉 リレー完了！ {n}! の答えは「{final}」",
            explanation=f"全員のバトンが戻ってタワーがきれいに片付き、答え「{final}」が出ました！これが「再帰」の不思議な動きです。",
            variables={"最初の数": n, "最終の答え": final, "最高タワー": f"{max_depth}段"},
            direction="done",
            final_result=final,
        )
        stats = {"final_result": final, "max_depth": max_depth, "overflow": False}
    else:
        limit_depth = 7
        curr = n
        for step_d in range(limit_depth):
            frame_counter += 1
            frame = {
                "id": frame_counter,
                "func": f"{curr}番さん（factorial({curr})）",
                "n": curr,
                "status": "error" if step_d == limit_depth - 1 else "waiting",
                "waiting_expr": f"{curr - 1}番さんの返事待ち…" if step_d < limit_depth - 1 else "もう積めない！！",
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
                        f"😱 ヤバい！{curr}番さんになっても止まらない！"
                        if is_negative
                        else f"📣 {curr}番さん → {curr - 1}番さんへお願い"
                    ),
                    explanation=(
                        f"ストップの合図を書き忘れたせいで、1を通り過ぎて「{curr}」になっても永遠に次の人を呼び続けています！"
                        if is_negative
                        else f"ストップの合図がないので、そのまま1つ小さい {curr - 1}番さんを呼び出します。"
                    ),
                    variables={"いまの担当": f"{curr}番さん", "タワーの高さ": f"{len(stack)}段"},
                    direction="error" if is_negative else "down",
                )
            else:
                output.append("💥 パンク！タワーが天井を突き破りました（RecursionError）")
                push(
                    line=3,
                    phase="bug",
                    title="💥 メモリがパンクして強制終了！（スタックオーバーフロー）",
                    explanation=(
                        "終わる条件がないと、お願いタワーが無限に積み上がってパソコンの記憶がパンクします！"
                        "だから再帰には「ここで止める！」という合図が絶対に必要なんです。"
                    ),
                    variables={"いまの担当": f"{curr}番さん", "タワーの高さ": "限界突破💥"},
                    direction="error",
                )
            curr -= 1
        stats = {"final_result": None, "max_depth": max_depth, "overflow": True}

    return steps, stats, clean_params
