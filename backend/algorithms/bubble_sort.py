from typing import Any
from models import AlgorithmMeta, TraceStep

CORRECT_CODE = [
    "def bubble_sort(arr):",
    "    n = len(arr)",
    "    for i in range(n - 1):",
    "        for j in range(n - 1 - i):",
    "            if arr[j] > arr[j + 1]:",
    "                arr[j], arr[j + 1] = arr[j + 1], arr[j]",
    "    return arr",
]

BUGGY_CODE = [
    "def bubble_sort_buggy(arr):",
    "    n = len(arr)",
    "    for i in range(n - 1):",
    "        for j in range(n - 1 - i):",
    "            if arr[j] > arr[j + 1]:",
    "                arr[j] = arr[j + 1]   # 罠: 元の arr[j] が消える！",
    "                arr[j + 1] = arr[j]   # 同じ値をコピーしてしまう",
    "    return arr",
]

META = AlgorithmMeta(
    id="bubble_sort",
    emoji="🫧",
    title="バブルソート",
    friendly_title="隣同士を比べて整える「並び替え」アルゴリズム",
    subtitle="単純な比較と入れ替えを繰り返して順番に並べる仕組み",
    difficulty="かんたん",
    category="並び替え（ソート）",
    summary=(
        "バラバラに並んだ数字を「となり同士を比べて、左の方が大きければ入れ替える」というたった1つのルールだけで、"
        "小さい順にキレイに並べ替える古典的な仕組みです。"
    ),
    analogy_title="たとえるなら…「体育の授業で背の順に並ぶクラスメイト」",
    analogy_text=(
        "左から順番にとなりの人と背くらべをして、背が高い人が右へ1歩ずつ移動します。"
        "1回通り過ぎるたびに一番背が高い人が右端に落ち着く様子が、水の泡（バブル）がぷかぷか浮かぶみたいなので「バブルソート」と呼ばれます。"
    ),
    real_world_uses=[
        "ネット通販の「価格が安い順」「人気順」の並び替え",
        "ゲームのスコアランキング集計",
        "スマホの写真や連絡先の名前順整理",
    ],
    pitfall_title="なんで「席を入れ替える」だけでも失敗するの？",
    pitfall_description=(
        "人間なら2つのコップの中身を直接入れ替えられず、空きコップを1つ用意しますよね。"
        "コンピュータもメモを取らずに「左の箱に右の数字を入れる」とやると、もともと左にあった数字が消えてしまい、同じ数字が2つに増えてしまいます！"
    ),
    key_takeaways=[
        "1周スキャンするごとに、いちばん大きい数字が右端（緑色）に確定していく",
        "確定した右端はもう触らなくていいので、回を重ねるごとに見る範囲が狭くなる",
        "「失敗実験」では、入れ替え方を間違うと元の数字が消えてしまう様子が見られます",
    ],
    code=CORRECT_CODE,
    buggy_code=BUGGY_CODE,
    buggy_label="失敗実験：メモを取らずに上書きして数字が消えちゃうパターン",
    default_params={"array": [5, 3, 8, 4, 2]},
)


def _diff_vars(prev: dict[str, Any], curr: dict[str, Any]) -> list[str]:
    return [k for k, v in curr.items() if prev.get(k) != v]


def simulate(params: dict[str, Any], buggy_mode: bool = False) -> tuple[list[TraceStep], dict[str, Any], dict[str, Any]]:
    raw_arr = params.get("array", [5, 3, 8, 4, 2])
    arr: list[int] = []
    if isinstance(raw_arr, list):
        for item in raw_arr[:9]:
            try:
                arr.append(max(1, min(99, int(item))))
            except (TypeError, ValueError):
                continue
    if len(arr) < 3:
        arr = [5, 3, 8, 4, 2]

    original_arr = list(arr)
    clean_params = {"array": list(arr)}
    n = len(arr)

    steps: list[TraceStep] = []
    prev_vars: dict[str, Any] = {}
    sorted_indices: list[int] = []
    corrupted_indices: set[int] = set()
    comparisons = 0
    swaps = 0
    output: list[str] = [f"最初の並び: {original_arr}"]

    def push(
        line: int,
        phase: str,
        title: str,
        explanation: str,
        variables: dict[str, Any],
        comparing: list[int] | None = None,
        swapping: list[int] | None = None,
        pass_index: int | None = None,
        inner_limit: int | None = None,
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
                    "array": list(arr),
                    "original": list(original_arr),
                    "comparing": comparing or [],
                    "swapping": swapping or [],
                    "sorted_indices": list(sorted_indices),
                    "corrupted_indices": sorted(corrupted_indices),
                    "pass_index": pass_index,
                    "inner_limit": inner_limit,
                    "comparisons": comparisons,
                    "swaps": swaps,
                    "buggy_mode": buggy_mode,
                },
            )
        )

    push(
        line=2,
        phase="init",
        title="背の順ならびかえスタート！",
        explanation=f"{n}本のブロックを、左から小さい順に並べ替えます。大きいブロックを1周ごとに右端へ運んでいく様子を眺めてみましょう！",
        variables={"個数(n)": n, "いまの並び": str(arr)},
    )

    for i in range(n - 1):
        limit = n - 1 - i
        push(
            line=3,
            phase="loop",
            title=f"第 {i + 1} ラウンド開始！",
            explanation=(
                f"左から順番にとなり同士を比べていきます。"
                + (f"右端の {i} 本はもうゴール済みなので、残りの {limit + 1} 本だけチェックします。" if i > 0 else "まずは一番大きい数字を右端まで運びます！")
            ),
            variables={"ラウンド": f"第{i + 1}周", "見る範囲": f"左から {limit + 1} 本", "いまの並び": str(arr)},
            pass_index=i,
            inner_limit=limit,
        )

        for j in range(limit):
            comparisons += 1
            left_val = arr[j]
            right_val = arr[j + 1]
            need_swap = left_val > right_val
            push(
                line=5,
                phase="check",
                title=f"背くらべ：「{left_val}」と「{right_val}」",
                explanation=(
                    f"左の「{left_val}」の方が大きいので、場所を入れ替えます！"
                    if need_swap
                    else f"右の「{right_val}」の方が大きい（または同じ）ので、そのままでOK！つぎのペアへ進みます。"
                ),
                variables={"ラウンド": f"第{i + 1}周", "左の値": left_val, "右の値": right_val},
                comparing=[j, j + 1],
                pass_index=i,
                inner_limit=limit,
                expression=f"arr[{j}] ({left_val}) > arr[{j + 1}] ({right_val})",
                friendly_expr=f"左({left_val})の方が右({right_val})より大きい？",
                expression_result=need_swap,
            )

            if need_swap:
                swaps += 1
                if not buggy_mode:
                    arr[j], arr[j + 1] = arr[j + 1], arr[j]
                    output.append(f"入れ替え: {left_val} ↔ {right_val} → {arr}")
                    push(
                        line=6,
                        phase="swap",
                        title=f"🔄「{left_val}」と「{right_val}」を交代！",
                        explanation=f"大きい「{left_val}」が右へ1歩すすみました。こうして少しずつ右端へ向かって浮かび上がっていきます！",
                        variables={"ラウンド": f"第{i + 1}周", "左の値": arr[j], "右の値": arr[j + 1]},
                        swapping=[j, j + 1],
                        pass_index=i,
                        inner_limit=limit,
                    )
                else:
                    lost_val = arr[j]
                    arr[j] = arr[j + 1]
                    corrupted_indices.add(j)
                    push(
                        line=6,
                        phase="bug",
                        title=f"😱 あっ！「{lost_val}」が上書きされて消えた！",
                        explanation=(
                            f"メモを取らずに左の場所へ「{arr[j]}」をそのまま入れたため、もともといた「{lost_val}」が消えてしまいました！"
                        ),
                        variables={"左の値": arr[j], "右の値": arr[j + 1], "消えた数字": lost_val},
                        swapping=[j, j + 1],
                        pass_index=i,
                        inner_limit=limit,
                    )
                    arr[j + 1] = arr[j]
                    corrupted_indices.add(j + 1)
                    output.append(f"失敗: {lost_val} が消えて両方 {arr[j]} に → {arr}")
                    push(
                        line=7,
                        phase="bug",
                        title=f"💥 同じ数字「{arr[j]}」が2つになっちゃった",
                        explanation=(
                            f"右の場所にも左の数字をコピーしても、すでに中身は「{arr[j]}」に変わっています。"
                            f"「{lost_val}」は二度と戻ってきません！"
                        ),
                        variables={"左の値": arr[j], "右の値": arr[j + 1]},
                        swapping=[j, j + 1],
                        pass_index=i,
                        inner_limit=limit,
                    )

        confirmed_idx = n - 1 - i
        sorted_indices.append(confirmed_idx)
        push(
            line=3,
            phase="update",
            title=f"✅ 第 {i + 1} ラウンド終了！「{arr[confirmed_idx]}」が定位置にゴール",
            explanation=(
                f"いま残っている中で一番大きい「{arr[confirmed_idx]}」が右端に収まりました（緑色）。"
                "次のラウンドではもう動かさなくて大丈夫です！"
            ),
            variables={"ゴールした数": arr[confirmed_idx], "いまの並び": str(arr)},
            pass_index=i,
            inner_limit=limit,
        )

    sorted_indices.append(0)
    output.append(f"最終結果: {arr}")
    done_line = 8 if buggy_mode else 7
    push(
        line=done_line,
        phase="bug" if buggy_mode else "done",
        title="🎉 キレイに背の順にならびました！" if not buggy_mode else "🧪 実験完了：元の数字が消えてしまいました！",
        explanation=(
            f"となり同士を比べるだけの単純な動きで、全部キレイに整列しました！（比べた回数 {comparisons} 回・入れ替え {swaps} 回）"
            if not buggy_mode
            else f"もともと {original_arr} だったのに {arr} になってしまいました。コンピュータは「同時に交代」か「一時メモ」がないと中身が消えることがわかります。"
        ),
        variables={"比べた回数": comparisons, "入れ替え回数": swaps, "結果": str(arr)},
    )

    stats = {
        "comparisons": comparisons,
        "swaps": swaps,
        "is_sorted_correctly": arr == sorted(original_arr),
    }
    return steps, stats, clean_params
