import { AlertOctagon, CheckCircle2, Search, XCircle } from 'lucide-react';

interface BinarySearchVisualizerProps {
  visual: Record<string, unknown>;
}

export function BinarySearchVisualizer({ visual }: BinarySearchVisualizerProps) {
  const array = (visual.array as number[]) ?? [];
  const target = Number(visual.target ?? 0);
  const left = visual.left as number | null;
  const right = visual.right as number | null;
  const mid = visual.mid as number | null;
  const eliminated = (visual.eliminated as number[]) ?? [];
  const foundIndex = visual.found_index as number | null;
  const notFound = Boolean(visual.not_found);
  const infiniteLoop = Boolean(visual.infinite_loop);
  const checks = Number(visual.checks ?? 0);

  return (
    <div className="stage-canvas">
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10, justifyContent: 'space-between', alignItems: 'center' }}>
        <div
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: 8,
            padding: '7px 14px',
            borderRadius: 10,
            background: '#eef2ff',
            border: '1.5px solid #c7d2fe',
            fontWeight: 800,
            color: '#3730a3',
          }}
        >
          <Search size={16} />
          探している値 target = <span className="mono">{target}</span>
        </div>

        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
          <span className="step-pill" style={{ background: '#fef3c7', color: '#92400e' }}>
            二分探索の比較: {checks} 回
          </span>
          <span className="step-pill">
            端から探すと最大: {array.length} 回
          </span>
        </div>
      </div>

      <div className="bs-array-row">
        {array.map((val, idx) => {
          const isElim = eliminated.includes(idx);
          const isFound = foundIndex === idx;
          const isMid = mid === idx;
          const inRange = left !== null && right !== null && idx >= left && idx <= right;

          const boxCls = [
            'bs-box',
            'mono',
            isFound ? 'is-found' : isMid ? 'is-mid' : inRange ? 'in-range' : '',
          ]
            .filter(Boolean)
            .join(' ');

          return (
            <div key={idx} className={`bs-slot ${isElim ? 'eliminated' : ''}`}>
              <div style={{ fontSize: '0.7rem', color: '#64748b' }} className="mono">
                [{idx}]
              </div>
              <div className={boxCls}>{val}</div>
              <div className="bs-pointers mono">
                {left === idx && <span className="ptr-tag left">L</span>}
                {mid === idx && <span className="ptr-tag mid">M</span>}
                {right === idx && <span className="ptr-tag right">R</span>}
              </div>
            </div>
          );
        })}
      </div>

      {foundIndex !== null && (
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            gap: 8,
            padding: '10px 14px',
            borderRadius: 12,
            background: '#ecfdf5',
            border: '1.5px solid #6ee7b7',
            color: '#065f46',
            fontWeight: 700,
            fontSize: '0.88rem',
          }}
        >
          <CheckCircle2 size={18} />
          インデックス {foundIndex} で {target} を発見しました！（比較 {checks} 回）
        </div>
      )}

      {notFound && (
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            gap: 8,
            padding: '10px 14px',
            borderRadius: 12,
            background: '#f1f5f9',
            border: '1.5px solid #cbd5e1',
            color: '#334155',
            fontWeight: 700,
            fontSize: '0.88rem',
          }}
        >
          <XCircle size={18} />
          探索範囲が空（left &gt; right）になったため、{target} は存在しません（-1）
        </div>
      )}

      {infiniteLoop && (
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            gap: 8,
            padding: '10px 14px',
            borderRadius: 12,
            background: '#ffe4e6',
            border: '1.5px solid #fb7185',
            color: '#9f1239',
            fontWeight: 800,
            fontSize: '0.88rem',
          }}
        >
          <AlertOctagon size={18} />
          無限ループ発生！ left = mid のまま範囲が縮まらず、永遠に終了しません
        </div>
      )}

      <div className="legend-row">
        <span className="legend-item">
          <span className="ptr-tag left">L</span> left（左端）
        </span>
        <span className="legend-item">
          <span className="ptr-tag mid">M</span> mid（中央）
        </span>
        <span className="legend-item">
          <span className="ptr-tag right">R</span> right（右端）
        </span>
        <span className="legend-item" style={{ opacity: 0.55 }}>
          半透明 = 候補から切り捨て済み
        </span>
      </div>
    </div>
  );
}
