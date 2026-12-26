import { ArrowDown, ArrowUp, CheckCircle2, Flame, Layers } from 'lucide-react';

interface StackFrame {
  id: number;
  func: string;
  n: number;
  status: 'active' | 'waiting' | 'returning' | 'base' | 'error';
  waiting_expr: string | null;
  return_value: number | null;
}

interface RecursionVisualizerProps {
  visual: Record<string, unknown>;
  showCode?: boolean;
}

export function RecursionVisualizer({ visual, showCode = false }: RecursionVisualizerProps) {
  const stack = (visual.stack as StackFrame[]) ?? [];
  const direction = String(visual.direction ?? 'down');
  const finalResult = visual.final_result as number | null;
  const targetN = Number(visual.target_n ?? 4);
  const maxDepth = Number(visual.max_depth ?? 0);

  const dirBadge = () => {
    if (direction === 'down') {
      return (
        <span className="step-pill" style={{ background: '#e0e7ff', color: '#3730a3', display: 'inline-flex', alignItems: 'center', gap: 5 }}>
          <ArrowUp size={14} /> 行き：小さい担当へお願いを積み上げ中
        </span>
      );
    }
    if (direction === 'base') {
      return (
        <span className="step-pill" style={{ background: '#d1fae5', color: '#065f46', display: 'inline-flex', alignItems: 'center', gap: 5 }}>
          <CheckCircle2 size={14} /> 折り返し地点（1番さんに到着！）
        </span>
      );
    }
    if (direction === 'up') {
      return (
        <span className="step-pill" style={{ background: '#dcfce7', color: '#166534', display: 'inline-flex', alignItems: 'center', gap: 5 }}>
          <ArrowDown size={14} /> 帰り：掛け算しながら答えを戻し中
        </span>
      );
    }
    if (direction === 'error') {
      return (
        <span className="step-pill" style={{ background: '#ffe4e6', color: '#9f1239', display: 'inline-flex', alignItems: 'center', gap: 5 }}>
          <Flame size={14} /> タワー限界突破（パンク！）
        </span>
      );
    }
    return (
      <span className="step-pill" style={{ background: '#d1fae5', color: '#065f46' }}>
        🎉 リレー完了！
      </span>
    );
  };

  return (
    <div className="stage-canvas">
      <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 8 }}>
        {dirBadge()}
        <span className="step-pill" style={{ display: 'inline-flex', alignItems: 'center', gap: 5 }}>
          <Layers size={14} /> いまのタワーの高さ: {stack.length}段（最高 {maxDepth}段）
        </span>
      </div>

      <div className="callstack-wrap">
        {stack.length === 0 ? (
          <div style={{ textAlign: 'center', padding: 24 }}>
            <div style={{ fontSize: '0.86rem', color: '#64748b', marginBottom: 8 }}>
              タワーはぜんぶ片付きました！
            </div>
            {finalResult !== null && (
              <div
                style={{
                  fontSize: '1.5rem',
                  fontWeight: 800,
                  color: '#059669',
                  padding: '10px 22px',
                  borderRadius: 14,
                  background: '#ecfdf5',
                  border: '2px solid #6ee7b7',
                }}
              >
                {targetN}! の答え ＝ <span className="mono">{finalResult}</span>
              </div>
            )}
          </div>
        ) : (
          stack.map((frame, idx) => (
            <div key={frame.id} className={`stack-frame ${frame.status}`}>
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                  <span style={{ fontSize: '0.73rem', fontWeight: 700, color: '#64748b' }}>
                    {idx + 1}段目
                  </span>
                  <span style={{ fontWeight: 800, fontSize: '0.96rem' }}>
                    🪆 {showCode ? frame.func : `${frame.n}番さん`}
                  </span>
                </div>
                {frame.waiting_expr && (
                  <div style={{ fontSize: '0.8rem', color: '#475569', marginTop: 3 }}>
                    {frame.waiting_expr}
                  </div>
                )}
              </div>

              <div style={{ textAlign: 'right', flexShrink: 0 }}>
                {frame.return_value !== null ? (
                  <span
                    style={{
                      display: 'inline-block',
                      padding: '4px 10px',
                      borderRadius: 8,
                      background: '#059669',
                      color: 'white',
                      fontWeight: 800,
                      fontSize: '0.82rem',
                    }}
                  >
                    {showCode ? `return ${frame.return_value}` : `答え ${frame.return_value} を渡す`}
                  </span>
                ) : frame.status === 'error' ? (
                  <span
                    style={{
                      display: 'inline-block',
                      padding: '4px 10px',
                      borderRadius: 8,
                      background: '#e11d48',
                      color: 'white',
                      fontWeight: 800,
                      fontSize: '0.78rem',
                    }}
                  >
                    パンク💥
                  </span>
                ) : frame.status === 'waiting' ? (
                  <span style={{ fontSize: '0.76rem', fontWeight: 700, color: '#64748b' }}>
                    返事待ち…
                  </span>
                ) : (
                  <span style={{ fontSize: '0.76rem', fontWeight: 700, color: '#4f46e5' }}>
                    いま考え中
                  </span>
                )}
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
