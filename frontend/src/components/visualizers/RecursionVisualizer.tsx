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
}

export function RecursionVisualizer({ visual }: RecursionVisualizerProps) {
  const stack = (visual.stack as StackFrame[]) ?? [];
  const direction = String(visual.direction ?? 'down');
  const finalResult = visual.final_result as number | null;
  const targetN = Number(visual.target_n ?? 4);
  const maxDepth = Number(visual.max_depth ?? 0);

  const dirBadge = () => {
    if (direction === 'down') {
      return (
        <span className="step-pill" style={{ background: '#e0e7ff', color: '#3730a3', display: 'inline-flex', alignItems: 'center', gap: 5 }}>
          <ArrowUp size={14} /> 往路：関数を呼び出して箱を積む
        </span>
      );
    }
    if (direction === 'base') {
      return (
        <span className="step-pill" style={{ background: '#d1fae5', color: '#065f46', display: 'inline-flex', alignItems: 'center', gap: 5 }}>
          <CheckCircle2 size={14} /> 折り返し地点（ベースケース）
        </span>
      );
    }
    if (direction === 'up') {
      return (
        <span className="step-pill" style={{ background: '#dcfce7', color: '#166534', display: 'inline-flex', alignItems: 'center', gap: 5 }}>
          <ArrowDown size={14} /> 復路：答えを返しながら箱を片付ける
        </span>
      );
    }
    if (direction === 'error') {
      return (
        <span className="step-pill" style={{ background: '#ffe4e6', color: '#9f1239', display: 'inline-flex', alignItems: 'center', gap: 5 }}>
          <Flame size={14} /> スタックオーバーフロー！
        </span>
      );
    }
    return (
      <span className="step-pill" style={{ background: '#d1fae5', color: '#065f46' }}>
        計算完了！
      </span>
    );
  };

  return (
    <div className="stage-canvas">
      <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 8 }}>
        {dirBadge()}
        <span className="step-pill" style={{ display: 'inline-flex', alignItems: 'center', gap: 5 }}>
          <Layers size={14} /> 現在の深さ: {stack.length}（最大 {maxDepth}）
        </span>
      </div>

      <div className="callstack-wrap">
        {stack.length === 0 ? (
          <div style={{ textAlign: 'center', padding: 24 }}>
            <div style={{ fontSize: '0.85rem', color: '#64748b', marginBottom: 6 }}>
              コールスタックは空です
            </div>
            {finalResult !== null && (
              <div
                className="mono"
                style={{
                  fontSize: '1.6rem',
                  fontWeight: 800,
                  color: '#059669',
                  padding: '8px 20px',
                  borderRadius: 12,
                  background: '#ecfdf5',
                  border: '2px solid #6ee7b7',
                }}
              >
                {targetN}! = {finalResult}
              </div>
            )}
          </div>
        ) : (
          stack.map((frame, idx) => (
            <div key={frame.id} className={`stack-frame ${frame.status}`}>
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                  <span style={{ fontSize: '0.72rem', fontWeight: 700, color: '#64748b' }}>
                    段 {idx + 1}
                  </span>
                  <span className="mono" style={{ fontWeight: 800, fontSize: '0.96rem' }}>
                    {frame.func}
                  </span>
                </div>
                {frame.waiting_expr && (
                  <div className="mono" style={{ fontSize: '0.78rem', color: '#475569', marginTop: 3 }}>
                    {frame.waiting_expr}
                  </div>
                )}
              </div>

              <div style={{ textAlign: 'right' }}>
                {frame.return_value !== null ? (
                  <span
                    className="mono"
                    style={{
                      display: 'inline-block',
                      padding: '4px 10px',
                      borderRadius: 8,
                      background: '#059669',
                      color: 'white',
                      fontWeight: 800,
                      fontSize: '0.84rem',
                    }}
                  >
                    return {frame.return_value}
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
                    限界突破💥
                  </span>
                ) : frame.status === 'waiting' ? (
                  <span style={{ fontSize: '0.75rem', fontWeight: 700, color: '#64748b' }}>
                    返事待ち…
                  </span>
                ) : (
                  <span style={{ fontSize: '0.75rem', fontWeight: 700, color: '#4f46e5' }}>
                    実行中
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
