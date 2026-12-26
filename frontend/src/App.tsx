import { useCallback, useEffect, useState } from 'react';
import {
  AlertTriangle,
  ArrowUpDown,
  Brackets,
  Bug,
  CheckCircle2,
  GitBranch,
  Layers,
  Lightbulb,
  Search,
  Sparkles,
} from 'lucide-react';
import { fetchAlgorithms, simulateAlgorithm } from './api';
import { CodeViewer } from './components/CodeViewer';
import { InputPanel } from './components/InputPanel';
import { PlaybackControls } from './components/PlaybackControls';
import { VariableWatch } from './components/VariableWatch';
import { BinarySearchVisualizer } from './components/visualizers/BinarySearchVisualizer';
import { BracketStackVisualizer } from './components/visualizers/BracketStackVisualizer';
import { BubbleSortVisualizer } from './components/visualizers/BubbleSortVisualizer';
import { FizzBuzzVisualizer } from './components/visualizers/FizzBuzzVisualizer';
import { RecursionVisualizer } from './components/visualizers/RecursionVisualizer';
import type { AlgorithmId, AlgorithmMeta, SimulateResponse } from './types';

const ALGO_ICONS: Record<AlgorithmId, typeof GitBranch> = {
  fizzbuzz: GitBranch,
  bubble_sort: ArrowUpDown,
  binary_search: Search,
  recursion_factorial: Layers,
  bracket_stack: Brackets,
};

export default function App() {
  const [algorithms, setAlgorithms] = useState<AlgorithmMeta[]>([]);
  const [selectedId, setSelectedId] = useState<AlgorithmId>('fizzbuzz');
  const [buggyMode, setBuggyMode] = useState<boolean>(false);
  const [params, setParams] = useState<Record<string, unknown>>({});
  const [sim, setSim] = useState<SimulateResponse | null>(null);
  const [stepIdx, setStepIdx] = useState<number>(0);
  const [isPlaying, setIsPlaying] = useState<boolean>(false);
  const [speedMs, setSpeedMs] = useState<number>(900);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const runSimulation = useCallback(
    async (algoId: AlgorithmId, nextParams: Record<string, unknown>, isBuggy: boolean) => {
      setLoading(true);
      setError(null);
      setIsPlaying(false);
      try {
        const res = await simulateAlgorithm(algoId, nextParams, isBuggy);
        setSim(res);
        setParams(res.params);
        setStepIdx(0);
      } catch (err) {
        setError(err instanceof Error ? err.message : '通信エラーが発生しました');
      } finally {
        setLoading(false);
      }
    },
    [],
  );

  useEffect(() => {
    let active = true;
    fetchAlgorithms()
      .then((list) => {
        if (!active) return;
        setAlgorithms(list);
        if (list.length > 0) {
          const first = list[0];
          setSelectedId(first.id);
          runSimulation(first.id, first.default_params, false);
        }
      })
      .catch((err) => {
        if (!active) return;
        setError(err instanceof Error ? err.message : 'Python APIサーバーに接続できません');
        setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [runSimulation]);

  // Auto-playback timer
  useEffect(() => {
    if (!isPlaying || !sim) return;
    if (stepIdx >= sim.total_steps - 1) {
      setIsPlaying(false);
      return;
    }
    const timer = window.setTimeout(() => {
      setStepIdx((prev) => Math.min(sim.total_steps - 1, prev + 1));
    }, speedMs);
    return () => window.clearTimeout(timer);
  }, [isPlaying, stepIdx, sim, speedMs]);

  // Keyboard shortcuts (Left / Right / Space)
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (
        document.activeElement instanceof HTMLInputElement ||
        document.activeElement instanceof HTMLTextAreaElement
      ) {
        return;
      }
      if (!sim) return;
      if (e.key === 'ArrowRight') {
        e.preventDefault();
        setIsPlaying(false);
        setStepIdx((prev) => Math.min(sim.total_steps - 1, prev + 1));
      } else if (e.key === 'ArrowLeft') {
        e.preventDefault();
        setIsPlaying(false);
        setStepIdx((prev) => Math.max(0, prev - 1));
      } else if (e.key === ' ') {
        e.preventDefault();
        setIsPlaying((prev) => {
          if (!prev && stepIdx >= sim.total_steps - 1) {
            setStepIdx(0);
          }
          return !prev;
        });
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [sim, stepIdx]);

  const currentMeta = algorithms.find((a) => a.id === selectedId) ?? null;
  const currentStep = sim?.steps[stepIdx] ?? null;

  const handleSelectAlgorithm = (meta: AlgorithmMeta) => {
    setSelectedId(meta.id);
    setBuggyMode(false);
    runSimulation(meta.id, meta.default_params, false);
  };

  const handleToggleBuggy = (nextBuggy: boolean) => {
    setBuggyMode(nextBuggy);
    // Helpful default input when toggling buggy mode on specific algorithms
    let nextParams = { ...params };
    if (nextBuggy && selectedId === 'bracket_stack' && params.expression === '({[]})') {
      nextParams = { expression: '([)]' };
    } else if (nextBuggy && selectedId === 'binary_search' && params.target === 23) {
      nextParams = { ...params, target: 91 };
    }
    runSimulation(selectedId, nextParams, nextBuggy);
  };

  const handleTogglePlay = () => {
    if (!sim) return;
    if (!isPlaying && stepIdx >= sim.total_steps - 1) {
      setStepIdx(0);
      setIsPlaying(true);
    } else {
      setIsPlaying((p) => !p);
    }
  };

  const renderVisualizer = () => {
    if (!currentStep) return null;
    switch (selectedId) {
      case 'fizzbuzz':
        return <FizzBuzzVisualizer visual={currentStep.visual} />;
      case 'bubble_sort':
        return <BubbleSortVisualizer visual={currentStep.visual} />;
      case 'binary_search':
        return <BinarySearchVisualizer visual={currentStep.visual} />;
      case 'recursion_factorial':
        return <RecursionVisualizer visual={currentStep.visual} />;
      case 'bracket_stack':
        return <BracketStackVisualizer visual={currentStep.visual} />;
      default:
        return null;
    }
  };

  return (
    <div className="app-shell">
      <header className="app-header">
        <div className="brand">
          <div className="brand-logo">
            <Sparkles size={22} />
          </div>
          <div>
            <h1>
              LogicLens
              <span className="brand-badge">Python × React + TS</span>
            </h1>
            <p>プログラミング初心者が躓きやすいロジックを、1ステップずつ目で見て納得</p>
          </div>
        </div>

        <div className="header-pill">
          <span className="status-dot" />
          Python FastAPI トレースエンジン稼働中（← / → / Space キー操作対応）
        </div>
      </header>

      <nav className="algo-tabs" aria-label="アルゴリズム選択">
        {algorithms.map((algo) => {
          const Icon = ALGO_ICONS[algo.id] ?? GitBranch;
          const isActive = algo.id === selectedId;
          return (
            <button
              key={algo.id}
              className={`algo-tab ${isActive ? 'active' : ''}`}
              onClick={() => handleSelectAlgorithm(algo)}
            >
              <div className="algo-tab-top">
                <span className="algo-tab-title">
                  <Icon size={16} />
                  {algo.title}
                </span>
                <span
                  className={`diff-badge ${
                    algo.difficulty === '初級' ? 'beginner' : 'intermediate'
                  }`}
                >
                  {algo.difficulty}
                </span>
              </div>
              <div className="algo-tab-sub">{algo.subtitle}</div>
            </button>
          );
        })}
      </nav>

      {error && (
        <div
          className="card"
          style={{
            padding: 18,
            marginBottom: 18,
            borderColor: '#fda4af',
            background: '#fff1f2',
            color: '#9f1239',
            display: 'flex',
            alignItems: 'center',
            gap: 10,
            fontWeight: 700,
          }}
        >
          <AlertTriangle size={20} />
          {error}（Pythonバックエンドがポート8000で起動しているか確認してください）
        </div>
      )}

      {currentMeta && (
        <main className="workspace-grid">
          {/* Left Column: Visual Stage + Narration + Controls + Pitfall */}
          <div className="col-stack">
            <section className="card">
              <div className="card-header">
                <div>
                  <div className="card-header-title">
                    {currentMeta.title}
                    <span className="step-pill">{currentMeta.category}</span>
                  </div>
                  <div style={{ fontSize: '0.78rem', color: '#64748b', marginTop: 2 }}>
                    {currentMeta.summary}
                  </div>
                </div>

                {currentMeta.buggy_code && (
                  <div className="mode-toggle" role="group" aria-label="コードモード切替">
                    <button
                      className={`mode-btn ${!buggyMode ? 'active-ok' : ''}`}
                      onClick={() => handleToggleBuggy(false)}
                    >
                      <CheckCircle2 size={14} />
                      正しいコード
                    </button>
                    <button
                      className={`mode-btn ${buggyMode ? 'active-bug' : ''}`}
                      onClick={() => handleToggleBuggy(true)}
                    >
                      <Bug size={14} />
                      よくあるミス体験
                    </button>
                  </div>
                )}
              </div>

              {buggyMode && currentMeta.buggy_label && (
                <div
                  style={{
                    background: '#fff1f2',
                    borderBottom: '1px solid #fecdd3',
                    padding: '8px 18px',
                    fontSize: '0.8rem',
                    fontWeight: 700,
                    color: '#be123c',
                    display: 'flex',
                    alignItems: 'center',
                    gap: 8,
                  }}
                >
                  <Bug size={15} />
                  {currentMeta.buggy_label} — 実行して「なぜ失敗するのか」を観察してみよう！
                </div>
              )}

              <div className="card-body" style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
                {loading && !currentStep ? (
                  <div style={{ padding: 48, textAlign: 'center', color: '#64748b' }}>
                    Pythonトレースを生成中...
                  </div>
                ) : (
                  <>
                    {currentStep && (
                      <div className={`narration-box phase-${currentStep.phase}`}>
                        <div className="narration-top">
                          <div className="narration-title">
                            <span className="step-pill mono">Step {stepIdx + 1}</span>
                            {currentStep.title}
                          </div>
                          {currentStep.expression && (
                            <span
                              className={`expr-badge mono ${
                                currentStep.expression_result ? 'is-true' : 'is-false'
                              }`}
                            >
                              {currentStep.expression} →{' '}
                              {currentStep.expression_result ? 'True' : 'False'}
                            </span>
                          )}
                        </div>
                        <p className="narration-desc">{currentStep.explanation}</p>
                      </div>
                    )}

                    {renderVisualizer()}
                  </>
                )}
              </div>

              {sim && (
                <PlaybackControls
                  currentIndex={stepIdx}
                  totalSteps={sim.total_steps}
                  isPlaying={isPlaying}
                  speedMs={speedMs}
                  onSeek={(idx) => {
                    setIsPlaying(false);
                    setStepIdx(idx);
                  }}
                  onTogglePlay={handleTogglePlay}
                  onSpeedChange={setSpeedMs}
                />
              )}
            </section>

            <section className="pitfall-card">
              <h2 className="pitfall-title">
                <Lightbulb size={18} color="#ea580c" />
                つまずきポイント：{currentMeta.pitfall_title}
              </h2>
              <p className="pitfall-text">{currentMeta.pitfall_description}</p>
              <ul className="takeaway-list">
                {currentMeta.key_takeaways.map((tip, idx) => (
                  <li key={idx}>{tip}</li>
                ))}
              </ul>
            </section>
          </div>

          {/* Right Column: Code Viewer + Variable Watch + Input Panel */}
          <div className="col-stack">
            {sim && currentStep && (
              <>
                <CodeViewer
                  code={sim.code}
                  activeLine={currentStep.line}
                  phase={currentStep.phase}
                  buggyMode={sim.buggy_mode}
                />
                <VariableWatch
                  variables={currentStep.variables}
                  changedVars={currentStep.changed_vars}
                  output={currentStep.output}
                />
              </>
            )}

            <InputPanel
              algorithmId={selectedId}
              params={params}
              onApply={(nextParams) => runSimulation(selectedId, nextParams, buggyMode)}
            />
          </div>
        </main>
      )}
    </div>
  );
}
