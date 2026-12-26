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
    emoji="🔍",
    title="二分探索（にぶんたんさく）",
    friendly_title="候補を半分ずつ消して探す「高速検索」アルゴリズム",
    subtitle="1000個あっても最大10回で見つかる効率的な探し方",
    difficulty="ちょいムズ",
    category="高速検索（探索）",
    summary=(
        "小さい順に並んだ数字の中からお目当ての数を探すとき、端から1個ずつ調べるのではなく、"
        "毎回「ど真ん中」を見て半分ずつ一気に捨てていく超高速テクニックです。"
    ),
    analogy_title="たとえるなら…「分厚い辞書をど真ん中からパッと開く探し方」",
    analogy_text=(
        "辞書で言葉を引くとき、1ページ目からめくる人はいませんよね。"
        "真ん中を開いて「もっと後ろだな」と思ったら前の半分を丸ごと捨てます。これを繰り返すだけで一瞬でお目当てにたどり着けます！"
    ),
    real_world_uses=[
        "データベースや検索エンジンの高速検索",
        "スマホの電話帳や辞書アプリのジャンプ検索",
        "動画のシークバーで指定時間のフレームをすぐ見つける処理",
    ],
    pitfall_title="たった「＋1」を忘れるだけで永遠に終わらなくなる！？",
    pitfall_description=(
        "真ん中をチェックして「ちがった！」と分かったのに、次の範囲にその真ん中を残したままにしてしまうと、"
        "残り2個になったとき同じ場所を何度も選び続けて無限ループ（フリーズ）にハマってしまいます。"
    ),
    key_takeaways=[
        "1回チェックするたびに「半分」が一気に消えるので、データが増えても爆速！",
        "ただし「あらかじめ順番に並んでいること」が大前提",
        "「失敗実験」では、たった1文字のミスでパソコンが固まる（無限ループ）瞬間を体験できます",
    ],
    code=CORRECT_CODE,
    buggy_code=BUGGY_CODE,
    buggy_label="失敗実験：確認済みを1つずらし忘れて無限ループになるパターン",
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
    output: list[str] = [f"{n}個のカードから「{target}」を探します"]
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
        friendly_expr: str | None = None,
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
                friendly_expr=friendly_expr,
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
        title=f"カード全体から「{target}」を探そう！",
        explanation=f"左端（青のL）から右端（紫のR）まで全部で {n} 枚が候補です。1枚ずつめくらずに、まずはど真ん中を狙います！",
        variables={"探す数": target, "左端(L)": left, "右端(R)": right},
        left=left,
        right=right,
        mid=None,
    )

    found_index: int | None = None
    infinite_loop = False

    while left <= right:
        if (left, right) in seen_ranges:
            infinite_loop = True
            output.append(f"⚠ 無限ループ発生！同じ範囲 ({left}〜{right}) を永遠にぐるぐる…")
            push(
                line=8,
                phase="bug",
                title="💥 無限ループでフリーズ！（安全のためストップ）",
                explanation=(
                    f"さっきとまったく同じ範囲をもう一度見ることになってしまいました！"
                    f"確認済みの真ん中を1つ右へずらし忘れたせいで、同じ場所を永遠に行ったり来たりしてしまいます。"
                ),
                variables={"探す数": target, "左端(L)": left, "右端(R)": right},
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
            title=f"残りの候補は {right - left + 1} 枚！",
            explanation=f"まだ候補が {right - left + 1} 枚残っています。この範囲のど真ん中をめくってみましょう。",
            variables={"探す数": target, "残り候補": f"{right - left + 1}枚", "左端(L)": left, "右端(R)": right},
            left=left,
            right=right,
            mid=None,
            expression=f"{left} <= {right}",
            friendly_expr="まだ候補のカードは残ってる？",
            expression_result=True,
        )

        mid = (left + right) // 2
        checks += 1
        mid_val = arr[mid]
        push(
            line=4,
            phase="update",
            title=f"ど真ん中のカードをめくる →「{mid_val}」",
            explanation=f"範囲のちょうど真ん中（オレンジのM）を開いたら「{mid_val}」でした！探している「{target}」と比べてみましょう。",
            variables={"探す数": target, "真ん中の値": mid_val, "左端(L)": left, "真ん中(M)": mid, "右端(R)": right},
            left=left,
            right=right,
            mid=mid,
        )

        if mid_val == target:
            found_index = mid
            output.append(f"🎉 発見！たった {checks} 回で「{target}」が見つかりました")
            push(
                line=6,
                phase="match",
                title=f"🎯 大当たり！「{target}」を発見！",
                explanation=f"ど真ん中が探していた「{target}」とぴったり一致！{n}枚の中からたった {checks} 回めくっただけで見つかりました！",
                variables={"探す数": target, "見つかった場所": f"左から{mid + 1}番目", "めくった回数": f"{checks}回"},
                left=left,
                right=right,
                mid=mid,
                found_index=mid,
                expression=f"arr[{mid}] ({mid_val}) == {target}",
                friendly_expr=f"めくった {mid_val} は探している {target} と同じ？",
                expression_result=True,
            )
            break

        is_less = mid_val < target
        push(
            line=7,
            phase="check",
            title=f"「{mid_val}」と「{target}」を比べて方向を決める",
            explanation=(
                f"めくった「{mid_val}」は「{target}」より小さい！つまりこれより左のカードはぜんぶ小さすぎるので、一気にポイッと捨てられます！"
                if is_less
                else f"めくった「{mid_val}」は「{target}」より大きい！つまりこれより右のカードはぜんぶ大きすぎるので、一気にポイッと捨てられます！"
            ),
            variables={"探す数": target, "真ん中の値": mid_val, "左端(L)": left, "真ん中(M)": mid, "右端(R)": right},
            left=left,
            right=right,
            mid=mid,
            expression=f"arr[{mid}] ({mid_val}) < {target}",
            friendly_expr=f"めくった {mid_val} は {target} より小さい？（右にある？）",
            expression_result=is_less,
        )

        if is_less:
            if not buggy_mode:
                left = mid + 1
                output.append(f"左半分を一気に除外！（{mid_val} 以下はぜんぶ不要）")
                push(
                    line=8,
                    phase="update",
                    title="✂️ 左半分をバッサリ切り捨て！",
                    explanation=f"左側のカードがぜんぶ薄く（除外）なりました！確認済みの真ん中も捨てて、右半分だけを探します。",
                    variables={"探す数": target, "新しい左端(L)": left, "右端(R)": right},
                    left=left,
                    right=right,
                    mid=None,
                )
            else:
                left = mid
                output.append(f"失敗: 真ん中を捨てずに left = {left} のままにした")
                push(
                    line=8,
                    phase="bug",
                    title="⚠️ あっ、確認済みのカードを1枚残しちゃった！",
                    explanation=(
                        "さっき「ちがう」と分かった真ん中のカードを捨てずに残してしまいました。"
                        "カードが少なくなると範囲がまったく縮まらなくなります！"
                    ),
                    variables={"探す数": target, "新しい左端(L)": left, "右端(R)": right},
                    left=left,
                    right=right,
                    mid=None,
                )
        else:
            right = mid - 1
            output.append(f"右半分を一気に除外！（{mid_val} 以上はぜんぶ不要）")
            push(
                line=10,
                phase="update",
                title="✂️ 右半分をバッサリ切り捨て！",
                explanation=f"右側のカードがぜんぶ薄く（除外）なりました！確認済みの真ん中も捨てて、左半分だけを探します。",
                variables={"探す数": target, "左端(L)": left, "新しい右端(R)": right},
                left=left,
                right=right,
                mid=None,
            )

    if found_index is None and not infinite_loop:
        output.append(f"「{target}」はこの中にはありませんでした")
        push(
            line=11,
            phase="done",
            title=f"「{target}」はありませんでした",
            explanation=f"候補のカードが0枚になりました。たった {checks} 回調べただけで「この中には無い！」と言い切れるのもスゴいところです。",
            variables={"探す数": target, "めくった回数": f"{checks}回", "結果": "見つからず"},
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
