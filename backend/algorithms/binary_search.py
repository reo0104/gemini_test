from typing import Any
from models import AlgorithmMeta, TraceStep

CORRECT_CODE = [
    "def binary_search(arr, target):",
    "    left, right = 0, len(arr) - 1",
    "    while left <= right:",
    "        mid = (left + right) // 2",
    "        if arr[mid] == target:",
    "            return mid",
    "        elif arr[mid] < target:",
    "            left = mid + 1",
    "        else:",
    "            right = mid - 1",
    "    return -1",
]

BUGGY_CODE = [
    "def binary_search_buggy(arr, target):",
    "    left, right = 0, len(arr) - 1",
    "    while left <= right:",
    "        mid = (left + right) // 2",
    "        if arr[mid] == target:",
    "            return mid",
    "        elif arr[mid] < target:",
    "            left = mid          # 罠: +1 を忘れると進まなくなる！",
    "        else:",
    "            right = mid - 1",
    "    return -1",
]

META = AlgorithmMeta(
    id="binary_search",
    title="二分探索",
    subtitle="left / mid / right ポインタと境界の罠",
    difficulty="中級",
    category="探索とポインタ操作",
    summary=(
        "ソート済みの配列から目的の値を探すとき、毎回『ど真ん中』と比べて探索範囲を半分ずつ切り捨てる高速アルゴリズムです。"
    ),
    pitfall_title="なぜ `left = mid + 1` と `+1` を書くの？",
    pitfall_description=(
        "`arr[mid]` はすでに target ではないと確認済みです。"
        "それなのに `left = mid` としてしまうと、残り2個（例: left=4, right=5）になったとき "
        "`mid = (4 + 5) // 2 = 4` となり、再び `left = 4` のまま動かず無限ループに陥ります！"
    ),
    key_takeaways=[
        "前提条件：配列はあらかじめ昇順に並んでいる必要がある",
        "1回の比較で候補の半分が一気に消えるため、1000個あっても最大10回で見つかる（O(log n)）",
        "`mid` 自体は確認済みなので、次は必ず `mid + 1` または `mid - 1` へずらす",
    ],
    code=CORRECT_CODE,
    buggy_code=BUGGY_CODE,
    buggy_label="よくあるミス：left = mid にして無限ループする版",
    default_params={"array": [2, 5, 8, 12, 16, 23, 38, 56, 72, 91], "target": 23},
)


def _diff_vars(prev: dict[str, Any], curr: dict[str, Any]) -> list[str]:
    return [k for k, v in curr.items() if prev.get(k) != v]


def simulate(params: dict[str, Any], buggy_mode: bool = False) -> tuple[list[TraceStep], dict[str, Any], dict[str, Any]]:
    raw_arr = params.get("array", [2, 5, 8, 12, 16, 23, 38, 56, 72, 91])
    arr: list[int] = []
    if isinstance(raw_arr, list):
        for item in raw_arr[:12]:
            try:
                arr.append(max(-99, min(999, int(item))))
            except (TypeError, ValueError):
                continue
    if len(arr) < 3:
        arr = [2, 5, 8, 12, 16, 23, 38, 56, 72, 91]
    arr = sorted(set(arr))
    if len(arr) < 3:
        arr = [2, 5, 8, 12, 16, 23, 38, 56, 72, 91]

    raw_target = params.get("target", 23)
    try:
        target = int(raw_target)
    except (TypeError, ValueError):
        target = arr[len(arr) // 2]

    clean_params = {"array": arr, "target": target}
    n = len(arr)

    steps: list[TraceStep] = []
    prev_vars: dict[str, Any] = {}
    output: list[str] = [f"ソート済み配列 ({n}件) から {target} を探索"]
    checks = 0
    seen_ranges: set[tuple[int, int]] = set()

    def eliminated_indices(l: int, r: int) -> list[int]:
        return [idx for idx in range(n) if idx < l or idx > r]

    def push(
        line: int,
        phase: str,
        title: str,
        explanation: str,
        variables: dict[str, Any],
        left: int | None,
        right: int | None,
        mid: int | None,
        found_index: int | None = None,
        not_found: bool = False,
        infinite_loop: bool = False,
        expression: str | None = None,
        expression_result: bool | None = None,
    ) -> None:
        nonlocal prev_vars
        changed = _diff_vars(prev_vars, variables)
        prev_vars = dict(variables)
        elim = eliminated_indices(left, right) if (left is not None and right is not None) else []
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
                    "array": arr,
                    "target": target,
                    "left": left,
                    "right": right,
                    "mid": mid,
                    "eliminated": elim,
                    "found_index": found_index,
                    "not_found": not_found,
                    "infinite_loop": infinite_loop,
                    "checks": checks,
                    "buggy_mode": buggy_mode,
                },
            )
        )

    left = 0
    right = n - 1
    push(
        line=2,
        phase="init",
        title="探索範囲の左端と右端をセット",
        explanation=f"配列全体（インデックス 0 〜 {right}）を探索範囲にします。target = {target} を探します。",
        variables={"target": target, "left": left, "right": right},
        left=left,
        right=right,
        mid=None,
    )

    found_index: int | None = None
    infinite_loop = False

    while left <= right:
        if (left, right) in seen_ranges:
            infinite_loop = True
            output.append(f"⚠ 無限ループ検知！ left={left}, right={right} から進めません")
            push(
                line=8,
                phase="bug",
                title="無限ループを検知して強制停止！",
                explanation=(
                    f"探索範囲 [left={left}, right={right}] が前回とまったく同じになってしまいました！"
                    f"`left = mid` だと mid={left} のとき left が増えず永遠に抜け出せません。`left = mid + 1` が必須です。"
                ),
                variables={"target": target, "left": left, "right": right, "mid": (left + right) // 2},
                left=left,
                right=right,
                mid=(left + right) // 2,
                infinite_loop=True,
            )
            break
        seen_ranges.add((left, right))

        push(
            line=3,
            phase="loop",
            title=f"探索範囲が残っているか確認 ({left} <= {right})",
            explanation=f"left({left}) <= right({right}) は True。まだ候補が {right - left + 1} 個残っているので探索を続けます。",
            variables={"target": target, "left": left, "right": right, "残り候補": right - left + 1},
            left=left,
            right=right,
            mid=None,
            expression=f"{left} <= {right}",
            expression_result=True,
        )

        mid = (left + right) // 2
        checks += 1
        mid_val = arr[mid]
        push(
            line=4,
            phase="update",
            title=f"ど真ん中 mid = {mid}（値: {mid_val}）を計算",
            explanation=f"({left} + {right}) // 2 = {mid}。まずはど真ん中の要素 arr[{mid}] = {mid_val} と target({target}) を比べます。",
            variables={"target": target, "left": left, "mid": mid, "right": right, "arr[mid]": mid_val},
            left=left,
            right=right,
            mid=mid,
        )

        if mid_val == target:
            found_index = mid
            output.append(f"発見！インデックス {mid} に {target} がありました（比較 {checks} 回）")
            push(
                line=6,
                phase="match",
                title=f"発見！インデックス {mid} が正解",
                explanation=f"arr[{mid}] ({mid_val}) == target ({target}) が True！たった {checks} 回の比較で見つかりました。",
                variables={"target": target, "left": left, "mid": mid, "right": right, "返り値": mid},
                left=left,
                right=right,
                mid=mid,
                found_index=mid,
                expression=f"arr[{mid}] ({mid_val}) == {target}",
                expression_result=True,
            )
            break

        is_less = mid_val < target
        push(
            line=7,
            phase="check",
            title=f"大小を比較: {mid_val} と {target}",
            explanation=(
                f"真ん中の {mid_val} は探している {target} より小さい（True）！"
                f"つまり {mid} より左側は全部小さすぎるので一気に捨てて、右半分を探します。"
                if is_less
                else f"真ん中の {mid_val} は探している {target} より大きい（False）！"
                f"つまり {mid} より右側は全部大きすぎるので一気に捨てて、左半分を探します。"
            ),
            variables={"target": target, "left": left, "mid": mid, "right": right, "arr[mid]": mid_val},
            left=left,
            right=right,
            mid=mid,
            expression=f"arr[{mid}] ({mid_val}) < {target}",
            expression_result=is_less,
        )

        if is_less:
            if not buggy_mode:
                left = mid + 1
                output.append(f"arr[{mid}]={mid_val} < {target} → 左半分を除外 (left = {left})")
                push(
                    line=8,
                    phase="update",
                    title=f"左半分を切り捨て！ left = {left}",
                    explanation=f"arr[{mid}] までは確実に target より小さいので、left を mid + 1 = {left} に動かします。",
                    variables={"target": target, "left": left, "right": right},
                    left=left,
                    right=right,
                    mid=None,
                )
            else:
                left = mid
                output.append(f"バグ: left = mid ({left}) に更新（+1なし）")
                push(
                    line=8,
                    phase="bug" if left == mid else "update",
                    title=f"left = {left} に更新（+1を忘れている！）",
                    explanation=(
                        f"本来は mid + 1 にすべきところを `left = mid` ({left}) にしてしまいました。"
                        "もし left と mid が同じ位置だと範囲がまったく縮まりません！"
                    ),
                    variables={"target": target, "left": left, "right": right},
                    left=left,
                    right=right,
                    mid=None,
                )
        else:
            right = mid - 1
            output.append(f"arr[{mid}]={mid_val} > {target} → 右半分を除外 (right = {right})")
            push(
                line=10,
                phase="update",
                title=f"右半分を切り捨て！ right = {right}",
                explanation=f"arr[{mid}] 以降は確実に target より大きいので、right を mid - 1 = {right} に動かします。",
                variables={"target": target, "left": left, "right": right},
                left=left,
                right=right,
                mid=None,
            )

    if found_index is None and not infinite_loop:
        output.append(f"{target} は配列内に見つかりませんでした（-1 を返却）")
        push(
            line=11,
            phase="done",
            title="見つかりませんでした（-1 を返す）",
            explanation=f"left({left}) > right({right}) となり探索範囲が空になりました。配列の中に {target} は存在しないため -1 を返します。",
            variables={"target": target, "left": left, "right": right, "返り値": -1},
            left=left,
            right=right,
            mid=None,
            not_found=True,
        )

    stats = {
        "checks": checks,
        "found_index": found_index,
        "array_length": n,
        "infinite_loop": infinite_loop,
    }
    return steps, stats, clean_params
