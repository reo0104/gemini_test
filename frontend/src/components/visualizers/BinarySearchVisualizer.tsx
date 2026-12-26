import { AlertOctagon, CheckCircle2, Search, XCircle } from 'lucide-react';

interface BinarySearchVisualizerProps {
  visual: Record<string, unknown>;
  showCode?: boolean;
}

export function BinarySearchVisualizer({ visual, showCode = false }: BinarySearchVisualizerProps) {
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
            padding: '8px 14px',
            borderRadius: 12,
            background: '#eef2ff',
            border: '1.5px solid #c7d2fe',
            fontWeight: 800,
            color: '#3730a3',
          }}
        >
          <Search size={16} />
          探している数字：<span className="mono">{target}</span>
        </div>

        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
          <span className="step-pill" style={{ background: '#fef3c7', color: '#92400e' }}>
            いまめくった回数: {checks} 回
          </span>
          <span className="step-pill">
            1枚ずつ端から探すと最大: {array.length} 回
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
              {showCode && (
                <div style={{ fontSize: '0.7rem', color: '#64748b' }} className="mono">
                  [{idx}]
                </div>
              )}
              <div className={boxCls}>{val}</div>
              <div className="bs-pointers">
                {left === idx && <span className="ptr-tag left">{showCode ? 'L' : '左はし'}</span>}
                {mid === idx && <span className="ptr-tag mid">{showCode ? 'M' : '真ん中'}</span>}
                {right === idx && <span className="ptr-tag right">{showCode ? 'R' : '右はし'}</span>}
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
            fontSize: '0.9rem',
          }}
        >
          <CheckCircle2 size={18} />
          大当たり！たった {checks} 回めくっただけで「{target}」を発見しました！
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
          候補がゼロになったので、「{target}」はこの中には存在しません！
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
          無限ループでフリーズ！同じ範囲を永遠にぐるぐる回ってしまいました
        </div>
      )}

      <div className="legend-row">
        <span className="legend-item">
          <span className="ptr-tag left">左はし</span> 候補の左端
        </span>
        <span className="legend-item">
          <span className="ptr-tag mid">真ん中</span> いまめくったカード
        </span>
        <span className="legend-item">
          <span className="ptr-tag right">右はし</span> 候補の右端
        </span>
        <span className="legend-item" style={{ opacity: 0.55 }}>
          うすいカード = もう探さなくていい半分！
        </span>
      </div>
    </div>
  );
}
