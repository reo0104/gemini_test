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
            <div style={{ fontSize: '0.78rem', fontWeight: 700, color: '#475569', marginBottom: 8 }}>
              チェックするカッコの列（左から1つずつ見ていきます）
            </div>
            <div className="char-tape">
              {chars.map((ch, idx) => {
                const st = statuses[idx] ?? 'pending';
                return (
                  <div key={idx} className={`char-box ${st}`}>
                    <span className="mono" style={{ fontSize: '1.2rem', fontWeight: 800 }}>
                      {ch}
                    </span>
                    <span style={{ fontSize: '0.68rem', opacity: 0.7 }}>
                      {currentIndex === idx ? '▲' : `${idx + 1}`}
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
                fontSize: '0.88rem',
              }}
            >
              <CheckCircle2 size={18} />
              判定：⭕ OK！（すべてのカッコが正しく閉じています）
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
                fontSize: '0.88rem',
              }}
            >
              {buggyMode ? (
                <AlertTriangle size={18} style={{ flexShrink: 0, marginTop: 2 }} />
              ) : (
                <XCircle size={18} style={{ flexShrink: 0, marginTop: 2 }} />
              )}
              <div>
                <div>{buggyMode ? '失敗実験：だまされて誤判定！' : '判定：❌ NG（正しくないカッコ並び）'}</div>
                {errorReason && (
                  <div style={{ fontSize: '0.8rem', fontWeight: 500, marginTop: 2 }}>
                    {errorReason}
                  </div>
                )}
              </div>
            </div>
          )}

          <div className="legend-row" style={{ justifyContent: 'flex-start' }}>
            <span className="legend-item">
              <span className="legend-dot" style={{ background: '#0284c7' }} /> お皿タワーに積んだ
            </span>
            <span className="legend-item">
              <span className="legend-dot" style={{ background: '#059669' }} /> ペア成立で片付けた
            </span>
            <span className="legend-item">
              <span className="legend-dot" style={{ background: '#e11d48' }} /> ねじれ / 閉じ忘れ
            </span>
          </div>
        </div>

        <div>
          <div style={{ fontSize: '0.78rem', fontWeight: 700, color: '#475569', marginBottom: 8, textAlign: 'center' }}>
            {buggyMode ? 'お皿タワー未使用（数だけ）' : '🍽️ お皿タワー（上から出し入れ）'}
          </div>
          <div className="stack-bucket">
            {buggyMode ? (
              <div style={{ fontSize: '0.8rem', color: '#9f1239', textAlign: 'center', padding: 12 }}>
                失敗パターンはタワーを使わず<br />個数だけを比べています
              </div>
            ) : stack.length === 0 ? (
              <div style={{ fontSize: '0.82rem', color: '#94a3b8', padding: 16 }}>空っぽ！</div>
            ) : (
              stack.map((item, idx) => (
                <div
                  key={`${item.source_index}-${idx}`}
                  className={`bucket-item mono ${item.highlight}`}
                >
                  {item.char}
                  {idx === stack.length - 1 && (
                    <span style={{ fontSize: '0.68rem', marginLeft: 8, opacity: 0.85 }}>← いちばん上</span>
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
