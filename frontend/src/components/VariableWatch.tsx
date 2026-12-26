import { Eye, Terminal } from 'lucide-react';

interface VariableWatchProps {
  variables: Record<string, unknown>;
  changedVars: string[];
  output: string[];
}

export function VariableWatch({ variables, changedVars, output }: VariableWatchProps) {
  const entries = Object.entries(variables);

  return (
    <div className="card">
      <div className="card-header">
        <div className="card-header-title">
          <Eye size={16} color="#4f46e5" />
          変数のいまの中身
        </div>
        <span style={{ fontSize: '0.74rem', color: '#64748b' }}>
          黄色枠 = このステップで変化
        </span>
      </div>
      <div className="card-body" style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
        {entries.length === 0 ? (
          <div style={{ fontSize: '0.84rem', color: '#64748b' }}>変数はまだ定義されていません</div>
        ) : (
          <div className="var-grid">
            {entries.map(([key, val]) => {
              const isChanged = changedVars.includes(key);
              return (
                <div key={key} className={`var-chip ${isChanged ? 'changed' : ''}`}>
                  <div className="var-name mono">{key}</div>
                  <div className="var-val mono">{String(val)}</div>
                </div>
              );
            })}
          </div>
        )}

        <div>
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: 6,
              fontSize: '0.76rem',
              fontWeight: 700,
              color: '#475569',
              marginBottom: 6,
            }}
          >
            <Terminal size={14} />
            実行ログ / 出力（最新8件）
          </div>
          <div className="console-box mono">
            {output.length === 0 ? (
              <span className="console-empty">まだ出力はありません...</span>
            ) : (
              output.slice(-8).map((line, i) => (
                <div key={i}>
                  <span style={{ color: '#64748b', marginRight: 6 }}>&gt;</span>
                  {line}
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
