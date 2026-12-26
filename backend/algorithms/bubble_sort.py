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
    title="バブルソート",
    subtitle="二重ループと「値の入れ替え」の仕組み",
    difficulty="初級",
    category="ソートと二重ループ",
    summary=(
        "隣り合う2つの要素を比べて、左の方が大きければ入れ替える操作を繰り返すことで、"
        "大きい値が泡（バブル）のように右端へ浮かび上がって整列するアルゴリズムです。"
    ),
    pitfall_title="なぜ二重ループで `n - 1 - i` まで？ ＆ 値の入れ替えの罠",
    pitfall_description=(
        "1つ目の罠は『i と j の役割』。外側の i が1周終わるたびに一番大きい数が右端に確定するので、"
        "内側の j は確定済みを除く `n - 1 - i` まででOKです。"
        "2つ目の罠は『値の交換』。`a = b; b = a` と書くと最初の a が上書きされて消えてしまいます。"
        "Pythonでは `a, b = b, a`（または一時変数 `tmp`）を使って同時に交換します。"
    ),
    key_takeaways=[
        "外側ループ `i` = 『何周目のスキャンか（右端に確定した個数）』",
        "内側ループ `j` = 『隣同士 arr[j] と arr[j+1] を比較する位置』",
        "値の入れ替えは直接上書きせず、タプル交換 `arr[j], arr[j+1] = arr[j+1], arr[j]` を使う",
    ],
    code=CORRECT_CODE,
    buggy_code=BUGGY_CODE,
    buggy_label="よくあるミス：一時変数なしで上書き交換してしまう版",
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
    output: list[str] = [f"初期配列: {original_arr}"]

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
        title="配列の長さを取得",
        explanation=f"要素数 n = {n} の配列を小さい順に並べ替えます。大きい数字を1周ごとに右端へ運んでいきます。",
        variables={"n": n, "arr": str(arr)},
    )

    for i in range(n - 1):
        limit = n - 1 - i
        push(
            line=3,
            phase="loop",
            title=f"外側ループ i = {i}（第 {i + 1} 周目）",
            explanation=(
                f"第 {i + 1} 周目のスキャンを始めます。右端の {i} 個はすでに確定しているので、"
                f"今回はインデックス 0 〜 {limit} の範囲を比べます。"
            ),
            variables={"n": n, "i": i, "範囲(n-1-i)": limit, "arr": str(arr)},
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
                title=f"隣同士を比較: arr[{j}]({left_val}) と arr[{j + 1}]({right_val})",
                explanation=(
                    f"左の {left_val} と右の {right_val} を比べます。"
                    + (
                        f"{left_val} > {right_val} は True！左の方が大きいので入れ替えます。"
                        if need_swap
                        else f"{left_val} > {right_val} は False。順番通りなので入れ替えず次へ進みます。"
                    )
                ),
                variables={"n": n, "i": i, "j": j, "arr[j]": left_val, "arr[j+1]": right_val},
                comparing=[j, j + 1],
                pass_index=i,
                inner_limit=limit,
                expression=f"arr[{j}] ({left_val}) > arr[{j + 1}] ({right_val})",
                expression_result=need_swap,
            )

            if need_swap:
                swaps += 1
                if not buggy_mode:
                    arr[j], arr[j + 1] = arr[j + 1], arr[j]
                    output.append(f"交換: [{j}]↔[{j+1}] ({left_val} ↔ {right_val}) → {arr}")
                    push(
                        line=6,
                        phase="swap",
                        title=f"{left_val} と {right_val} を入れ替え！",
                        explanation=(
                            f"Pythonの同時代入で arr[{j}] と arr[{j + 1}] を安全に入れ替えました。"
                            f"大きい {left_val} が右へ1マス進みました。"
                        ),
                        variables={"n": n, "i": i, "j": j, "arr[j]": arr[j], "arr[j+1]": arr[j + 1]},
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
                        title=f"罠！arr[{j}] の値 {lost_val} が上書きされて消失",
                        explanation=(
                            f"`arr[{j}] = arr[{j + 1}]` を実行すると、もともと入っていた {lost_val} が保存されないまま消えてしまい、"
                            f"両方とも {arr[j]} になってしまいます！"
                        ),
                        variables={"n": n, "i": i, "j": j, "arr[j]": arr[j], "arr[j+1]": arr[j + 1], "消えた値": lost_val},
                        swapping=[j, j + 1],
                        pass_index=i,
                        inner_limit=limit,
                    )
                    arr[j + 1] = arr[j]
                    corrupted_indices.add(j + 1)
                    output.append(f"バグ交換: {lost_val} が消えて [{j}]=[{j+1}]={arr[j]} → {arr}")
                    push(
                        line=7,
                        phase="bug",
                        title=f"同じ値 {arr[j]} をコピーしてしまった",
                        explanation=(
                            f"次の行 `arr[{j + 1}] = arr[{j}]` では、すでに書き換わった後の {arr[j]} を代入してしまうため、"
                            f"{lost_val} は二度と戻ってきません！"
                        ),
                        variables={"n": n, "i": i, "j": j, "arr[j]": arr[j], "arr[j+1]": arr[j + 1]},
                        swapping=[j, j + 1],
                        pass_index=i,
                        inner_limit=limit,
                    )

        confirmed_idx = n - 1 - i
        sorted_indices.append(confirmed_idx)
        push(
            line=3,
            phase="update",
            title=f"第 {i + 1} 周目完了！インデックス {confirmed_idx} が確定",
            explanation=(
                f"1周終わって、インデックス {confirmed_idx} の値（{arr[confirmed_idx]}）の位置が確定しました。"
                "次の周からはここを比較しなくて済みます。"
            ),
            variables={"n": n, "i": i, "確定位置": confirmed_idx, "arr": str(arr)},
            pass_index=i,
            inner_limit=limit,
        )

    sorted_indices.append(0)
    output.append(f"結果: {arr}")
    done_line = 8 if buggy_mode else 7
    push(
        line=done_line,
        phase="bug" if buggy_mode else "done",
        title="ソート完了！" if not buggy_mode else "バグ完了：元の数字が消えてしまいました！",
        explanation=(
            f"すべての要素が昇順に並びました！比較回数 {comparisons} 回、交換回数 {swaps} 回でした。"
            if not buggy_mode
            else f"元の配列 {original_arr} が {arr} になってしまいました。一時変数なしで上書きするとデータが壊れることがわかります。"
        ),
        variables={"n": n, "比較回数": comparisons, "交換回数": swaps, "結果": str(arr)},
    )

    stats = {
        "comparisons": comparisons,
        "swaps": swaps,
        "is_sorted_correctly": arr == sorted(original_arr),
    }
    return steps, stats, clean_params
