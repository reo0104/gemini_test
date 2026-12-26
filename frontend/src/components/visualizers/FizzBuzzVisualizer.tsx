import { AlertTriangle, CheckCircle2, MinusCircle, XCircle } from 'lucide-react';

interface GateItem {
  id: string;
  label: string;
  condition: string;
  status: 'idle' | 'passed' | 'failed' | 'skipped' | 'bug_caught';
}

interface ResultItem {
  num: number;
  value: string;
  kind: 'fizzbuzz' | 'fizz' | 'buzz' | 'number' | 'bug';
}

interface FizzBuzzVisualizerProps {
  visual: Record<string, unknown>;
}

export function FizzBuzzVisualizer({ visual }: FizzBuzzVisualizerProps) {
  const n = Number(visual.n ?? 15);
  const currentN = visual.current_n as number | null;
  const mod3 = visual.mod3 as number | null;
  const mod5 = visual.mod5 as number | null;
  const mod15 = visual.mod15 as number | null;
  const gates = (visual.gates as GateItem[]) ?? [];
  const results = (visual.results as ResultItem[]) ?? [];

  const resultMap = new Map<number, ResultItem>();
  results.forEach((r) => resultMap.set(r.num, r));

  const renderGateStatus = (status: GateItem['status']) => {
    switch (status) {
      case 'passed':
        return (
          <span style={{ display: 'inline-flex', alignItems: 'center', gap: 4, color: '#059669', fontWeight: 700, fontSize: '0.78rem' }}>
            <CheckCircle2 size={15} /> True（採用！）
          </span>
        );
      case 'failed':
        return (
          <span style={{ display: 'inline-flex', alignItems: 'center', gap: 4, color: '#dc2626', fontWeight: 700, fontSize: '0.78rem' }}>
            <XCircle size={15} /> False（次へ）
          </span>
        );
      case 'skipped':
        return (
          <span style={{ display: 'inline-flex', alignItems: 'center', gap: 4, color: '#64748b', fontSize: '0.75rem' }}>
            <MinusCircle size={14} /> スキップ
          </span>
        );
      case 'bug_caught':
        return (
          <span style={{ display: 'inline-flex', alignItems: 'center', gap: 4, color: '#be123c', fontWeight: 800, fontSize: '0.78rem' }}>
            <AlertTriangle size={15} /> 罠！ここで捕獲
          </span>
        );
      default:
        return <span style={{ color: '#94a3b8', fontSize: '0.75rem' }}>待機中</span>;
    }
  };

  return (
    <div className="stage-canvas">
      <div className="fb-top-row">
        <div className="fb-current-box">
          <div className="fb-current-label">現在の数字 i</div>
          <div className="fb-current-num mono">{currentN ?? '—'}</div>
          {currentN !== null ? (
            <div className="fb-mods mono">
              <span className={`fb-mod-pill ${mod3 === 0 ? 'zero' : ''}`}>%3={mod3}</span>
              <span className={`fb-mod-pill ${mod5 === 0 ? 'zero' : ''}`}>%5={mod5}</span>
              <span className={`fb-mod-pill ${mod15 === 0 ? 'zero' : ''}`}>%15={mod15}</span>
            </div>
          ) : (
            <div style={{ fontSize: '0.74rem', color: '#64748b' }}>準備 / 完了</div>
          )}
        </div>

        <div className="fb-gates">
          {gates.map((gate, idx) => (
            <div key={gate.id} className={`fb-gate ${gate.status}`}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                <span
                  style={{
                    width: 22,
                    height: 22,
                    borderRadius: 6,
                    background: '#e2e8f0',
                    display: 'grid',
                    placeItems: 'center',
                    fontSize: '0.72rem',
                    fontWeight: 800,
                    color: '#334155',
                  }}
                >
                  {idx + 1}
                </span>
                <div>
                  <div style={{ fontWeight: 700, fontSize: '0.86rem' }}>{gate.label}</div>
                  <div className="mono" style={{ fontSize: '0.73rem', color: '#64748b' }}>
                    {gate.condition}
                  </div>
                </div>
              </div>
              {renderGateStatus(gate.status)}
            </div>
          ))}
        </div>
      </div>

      <div>
        <div style={{ fontSize: '0.76rem', fontWeight: 700, color: '#475569', marginBottom: 8 }}>
          1 〜 {n} の判定結果ボード
        </div>
        <div className="fb-grid">
          {Array.from({ length: n }, (_, idx) => {
            const num = idx + 1;
            const res = resultMap.get(num);
            const isCurrent = currentN === num;
            const cls = [
              'fb-cell',
              res ? res.kind : 'pending',
              isCurrent ? 'current' : '',
            ]
              .filter(Boolean)
              .join(' ');
            return (
              <div key={num} className={cls}>
                <div className="fb-cell-idx mono">#{num}</div>
                <div className="fb-cell-val">{res ? (res.kind === 'bug' ? 'Fizz ⚠' : res.value) : '…'}</div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
