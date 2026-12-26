import { Code2 } from 'lucide-react';

interface CodeViewerProps {
  code: string[];
  activeLine: number;
  phase: string;
  buggyMode: boolean;
}

export function CodeViewer({ code, activeLine, phase, buggyMode }: CodeViewerProps) {
  const isBug = phase === 'bug';
  const isMatch = phase === 'match' || phase === 'done' || phase === 'base_case';

  return (
    <div className="code-card">
      <div className="code-card-header">
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <div className="mac-dots">
            <span className="mac-dot" style={{ background: '#fb7185' }} />
            <span className="mac-dot" style={{ background: '#fbbf24' }} />
            <span className="mac-dot" style={{ background: '#34d399' }} />
          </div>
          <span style={{ display: 'inline-flex', alignItems: 'center', gap: 6 }}>
            <Code2 size={15} />
            Python 実行トレース {buggyMode ? '（バグ体験版）' : '（正しいコード）'}
          </span>
        </div>
        <span className="mono" style={{ fontSize: '0.73rem', color: '#94a3b8' }}>
          Line {activeLine}
        </span>
      </div>

      <div className="code-lines mono">
        {code.map((lineText, idx) => {
          const ln = idx + 1;
          const isActive = ln === activeLine;
          const cls = [
            'code-line',
            isActive ? 'active' : '',
            isActive && isBug ? 'is-bug' : '',
            isActive && isMatch ? 'is-match' : '',
          ]
            .filter(Boolean)
            .join(' ');

          return (
            <div key={ln} className={cls}>
              <span className="code-ln">{ln}</span>
              <span className="code-arrow">{isActive ? '▶' : ''}</span>
              <span>{lineText}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
