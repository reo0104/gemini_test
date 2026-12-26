interface BubbleSortVisualizerProps {
  visual: Record<string, unknown>;
  showCode?: boolean;
}

export function BubbleSortVisualizer({ visual, showCode = false }: BubbleSortVisualizerProps) {
  const array = (visual.array as number[]) ?? [];
  const comparing = (visual.comparing as number[]) ?? [];
  const swapping = (visual.swapping as number[]) ?? [];
  const sortedIndices = (visual.sorted_indices as number[]) ?? [];
  const corruptedIndices = (visual.corrupted_indices as number[]) ?? [];
  const passIndex = visual.pass_index as number | null;
  const innerLimit = visual.inner_limit as number | null;
  const comparisons = Number(visual.comparisons ?? 0);
  const swaps = Number(visual.swaps ?? 0);
  const buggyMode = Boolean(visual.buggy_mode);

  const maxVal = Math.max(...array, 1);

  return (
    <div className="stage-canvas">
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10, justifyContent: 'space-between', alignItems: 'center' }}>
        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
          <span className="step-pill">
            {passIndex !== null ? `第 ${passIndex + 1} ラウンド` : '準備 / ゴール'}
          </span>
          <span className="step-pill">
            今回チェックする範囲: {innerLimit !== null ? `左から ${innerLimit + 1} 本` : 'すべて完了'}
          </span>
        </div>
        <div style={{ display: 'flex', gap: 8 }}>
          <span className="step-pill" style={{ background: '#fef3c7', color: '#92400e' }}>
            背くらべ: {comparisons} 回
          </span>
          <span className="step-pill" style={{ background: '#ffe4e6', color: '#9f1239' }}>
            入れ替え: {swaps} 回
          </span>
        </div>
      </div>

      <div className="bars-stage">
        {array.map((val, idx) => {
          const isSwapping = swapping.includes(idx);
          const isComparing = comparing.includes(idx);
          const isSorted = sortedIndices.includes(idx);
          const isCorrupted = corruptedIndices.includes(idx);
          const heightPct = Math.max(18, Math.round((val / maxVal) * 100));

          const cls = [
            'bar-rect',
            isSwapping ? 'swapping' : isComparing ? 'comparing' : isCorrupted ? 'corrupted' : isSorted ? 'sorted' : '',
          ]
            .filter(Boolean)
            .join(' ');

          const pointerLabel =
            comparing[0] === idx || swapping[0] === idx
              ? showCode
                ? 'j'
                : '左'
              : comparing[1] === idx || swapping[1] === idx
                ? showCode
                  ? 'j+1'
                  : '右'
                : isSorted && !buggyMode
                  ? 'ゴール'
                  : '';

          return (
            <div key={idx} className="bar-col">
              <div className="bar-value mono">{val}</div>
              <div className={cls} style={{ height: `${heightPct}%` }}>
                {isSwapping ? '⇄' : isComparing ? '👀' : isSorted && !buggyMode ? '✓' : ''}
              </div>
              {showCode && <div className="bar-index mono">[{idx}]</div>}
              <div style={{ minHeight: 20 }}>
                {pointerLabel && (
                  <span
                    className="ptr-tag"
                    style={{
                      background:
                        pointerLabel === 'ゴール'
                          ? '#059669'
                          : isSwapping
                            ? '#e11d48'
                            : '#d97706',
                    }}
                  >
                    {pointerLabel}
                  </span>
                )}
              </div>
            </div>
          );
        })}
      </div>

      <div className="legend-row">
        <span className="legend-item">
          <span className="legend-dot" style={{ background: '#4f46e5' }} /> まだ途中
        </span>
        <span className="legend-item">
          <span className="legend-dot" style={{ background: '#d97706' }} /> 背くらべ中
        </span>
        <span className="legend-item">
          <span className="legend-dot" style={{ background: '#e11d48' }} /> 場所を交代中
        </span>
        <span className="legend-item">
          <span className="legend-dot" style={{ background: '#059669' }} /> 定位置にゴール（右から埋まる！）
        </span>
      </div>
    </div>
  );
}
