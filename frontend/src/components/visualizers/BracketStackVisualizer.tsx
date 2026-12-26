import { AlertTriangle, CheckCircle2, XCircle } from 'lucide-react';

interface StackCharItem {
  char: string;
  source_index: number;
  highlight: 'normal' | 'pushing' | 'matching' | 'mismatch';
}

interface BracketStackVisualizerProps {
  visual: Record<string, unknown>;
}

export function BracketStackVisualizer({ visual }: BracketStackVisualizerProps) {
  const chars = (visual.chars as string[]) ?? [];
  const currentIndex = visual.current_index as number | null;
  const statuses = (visual.statuses as string[]) ?? [];
  const stack = (visual.stack as StackCharItem[]) ?? [];
  const verdict = String(visual.verdict ?? 'running');
  const errorReason = visual.error_reason as string | null;
  const buggyMode = Boolean(visual.buggy_mode);

  return (
    <div className="stage-canvas">
      <div className="bracket-layout">
        <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
          <div>
            <div style={{ fontSize: '0.76rem', fontWeight: 700, color: '#475569', marginBottom: 8 }}>
              入力文字列（左から1文字ずつスキャン）
            </div>
            <div className="char-tape">
              {chars.map((ch, idx) => {
                const st = statuses[idx] ?? 'pending';
                return (
                  <div key={idx} className={`char-box ${st}`}>
                    <span className="mono" style={{ fontSize: '1.15rem', fontWeight: 800 }}>
                      {ch}
                    </span>
                    <span className="mono" style={{ fontSize: '0.65rem', opacity: 0.65 }}>
                      {currentIndex === idx ? '▲' : idx}
                    </span>
                  </div>
                );
              })}
            </div>
          </div>

          {verdict === 'valid' && (
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 8,
                padding: '10px 14px',
                borderRadius: 12,
                background: '#ecfdf5',
                border: '1.5px solid #6ee7b7',
                color: '#065f46',
                fontWeight: 700,
                fontSize: '0.86rem',
              }}
            >
              <CheckCircle2 size={18} />
              判定結果: True（正しい括弧の対応です！）
            </div>
          )}

          {verdict === 'invalid' && (
            <div
              style={{
                display: 'flex',
                alignItems: 'flex-start',
                gap: 8,
                padding: '10px 14px',
                borderRadius: 12,
                background: '#ffe4e6',
                border: '1.5px solid #fb7185',
                color: '#9f1239',
                fontWeight: 700,
                fontSize: '0.86rem',
              }}
            >
              {buggyMode ? <AlertTriangle size={18} style={{ flexShrink: 0, marginTop: 2 }} /> : <XCircle size={18} style={{ flexShrink: 0, marginTop: 2 }} />}
              <div>
                <div>{buggyMode ? 'バグによる誤判定！' : '判定結果: False（正しくない括弧列）'}</div>
                {errorReason && <div style={{ fontSize: '0.78rem', fontWeight: 500, marginTop: 2 }}>{errorReason}</div>}
              </div>
            </div>
          )}

          <div className="legend-row" style={{ justifyContent: 'flex-start' }}>
            <span className="legend-item">
              <span className="legend-dot" style={{ background: '#0284c7' }} /> スタックに積んだ
            </span>
            <span className="legend-item">
              <span className="legend-dot" style={{ background: '#059669' }} /> ペア成立
            </span>
            <span className="legend-item">
              <span className="legend-dot" style={{ background: '#e11d48' }} /> 不一致 / 未閉じ
            </span>
          </div>
        </div>

        <div>
          <div style={{ fontSize: '0.76rem', fontWeight: 700, color: '#475569', marginBottom: 8, textAlign: 'center' }}>
            {buggyMode ? 'スタック未使用（個数のみ）' : 'スタック（上から出し入れ）'}
          </div>
          <div className="stack-bucket">
            {buggyMode ? (
              <div style={{ fontSize: '0.78rem', color: '#9f1239', textAlign: 'center', padding: 12 }}>
                バグ版はスタックを使わず<br />個数だけ比較しています
              </div>
            ) : stack.length === 0 ? (
              <div style={{ fontSize: '0.8rem', color: '#94a3b8', padding: 16 }}>空（empty）</div>
            ) : (
              stack.map((item, idx) => (
                <div
                  key={`${item.source_index}-${idx}`}
                  className={`bucket-item mono ${item.highlight}`}
                >
                  {item.char}
                  {idx === stack.length - 1 && (
                    <span style={{ fontSize: '0.68rem', marginLeft: 8, opacity: 0.8 }}>← TOP</span>
                  )}
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
