import { useCallback, useEffect, useState } from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  Code2,
  Compass,
  FlaskConical,
  Lightbulb,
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

export default function App() {
  const [algorithms, setAlgorithms] = useState<AlgorithmMeta[]>([]);
  const [selectedId, setSelectedId] = useState<AlgorithmId>('fizzbuzz');
  const [buggyMode, setBuggyMode] = useState<boolean>(false);
  const [showCodePanel, setShowCodePanel] = useState<boolean>(false);
  const [params, setParams] = useState<Record<string, unknown>>({});
  const [sim, setSim] = useState<SimulateResponse | null>(null);
  const [stepIdx, setStepIdx] = useState<number>(0);
  const [isPlaying, setIsPlaying] = useState<boolean>(false);
  const [speedMs, setSpeedMs] = useState<number>(950);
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
        setError(err instanceof Error ? err.message : 'サーバーに接続できません');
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
        return <FizzBuzzVisualizer visual={currentStep.visual} showCode={showCodePanel} />;
      case 'bubble_sort':
        return <BubbleSortVisualizer visual={currentStep.visual} showCode={showCodePanel} />;
      case 'binary_search':
        return <BinarySearchVisualizer visual={currentStep.visual} showCode={showCodePanel} />;
      case 'recursion_factorial':
        return <RecursionVisualizer visual={currentStep.visual} showCode={showCodePanel} />;
      case 'bracket_stack':
        return <BracketStackVisualizer visual={currentStep.visual} />;
      default:
        return null;
    }
  };

  const exprLabel = showCodePanel
    ? currentStep?.expression
    : currentStep?.friendly_expr ?? currentStep?.expression;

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
              <span className="brand-badge">みてわかる！プログラムの頭の中</span>
            </h1>
            <p>
              プログラミングを知らなくても大丈夫。コンピュータの面白い考え方を、動きで眺めてみよう！
            </p>
          </div>
        </div>

        <button
          className={`code-toggle-btn ${showCodePanel ? 'is-open' : ''}`}
          onClick={() => setShowCodePanel((prev) => !prev)}
        >
          <Code2 size={16} />
          {showCodePanel ? 'Pythonコードを閉じる' : '実際のPythonコードものぞく'}
        </button>
      </header>

      <nav className="algo-tabs" aria-label="テーマ選択">
        {algorithms.map((algo) => {
          const isActive = algo.id === selectedId;
          return (
            <button
              key={algo.id}
              className={`algo-tab ${isActive ? 'active' : ''}`}
              onClick={() => handleSelectAlgorithm(algo)}
            >
              <div className="algo-tab-top">
                <span className="algo-emoji" aria-hidden="true">
                  {algo.emoji}
                </span>
                <span
                  className={`diff-badge ${
                    algo.difficulty === 'かんたん' ? 'beginner' : 'intermediate'
                  }`}
                >
                  {algo.difficulty}
                </span>
              </div>
              <div className="algo-tab-title">{algo.title}</div>
              <div className="algo-tab-cat">{algo.category}</div>
              <div className="algo-tab-sub">{algo.friendly_title}</div>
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
          {error}
        </div>
      )}

      {currentMeta && (
        <>
          {/* Story & Analogy Hero Banner */}
          <section className="story-banner">
            <div className="story-main">
              <div className="concept-identity">
                <span className="concept-name">
                  {currentMeta.emoji} {currentMeta.title}
                </span>
                <span className="concept-cat">{currentMeta.category}</span>
              </div>
              <div className="concept-lead">{currentMeta.friendly_title}</div>
              <div className="story-eyebrow">
                <span>💡 {currentMeta.analogy_title}</span>
              </div>
              <p className="story-text">{currentMeta.analogy_text}</p>
            </div>
            <div className="story-uses">
              <div className="story-uses-title">
                <Compass size={14} />
                じつは普段こんなところで使われてる！
              </div>
              <div className="use-chips">
                {currentMeta.real_world_uses.map((use, idx) => (
                  <span key={idx} className="use-chip">
                    {use}
                  </span>
                ))}
              </div>
            </div>
          </section>

          <main className={`workspace-grid ${showCodePanel ? 'with-code' : 'story-only'}`}>
            {/* Main Visual Stage Column */}
            <div className="col-stack">
              <section className="card">
                <div className="card-header">
                  <div className="card-header-meta">
                    <div className="card-header-title">
                      <span>{currentMeta.emoji}</span>
                      <span>{currentMeta.title}</span>
                      <span className="step-pill">{currentMeta.category}</span>
                    </div>
                    <div style={{ fontSize: '0.8rem', color: '#64748b', marginTop: 3 }}>
                      {currentMeta.summary}
                    </div>
                  </div>

                  {currentMeta.buggy_code && (
                    <div className="mode-toggle" role="group" aria-label="実験モード切替">
                      <button
                        className={`mode-btn ${!buggyMode ? 'active-ok' : ''}`}
                        onClick={() => handleToggleBuggy(false)}
                      >
                        <CheckCircle2 size={14} />
                        正しいうごき
                      </button>
                      <button
                        className={`mode-btn ${buggyMode ? 'active-bug' : ''}`}
                        onClick={() => handleToggleBuggy(true)}
                      >
                        <FlaskConical size={14} />
                        失敗実験
                      </button>
                    </div>
                  )}
                </div>

                {buggyMode && currentMeta.buggy_label && (
                  <div className="bug-banner">
                    <FlaskConical size={16} />
                    <span>
                      {currentMeta.buggy_label} — 再生して「どう変になるのか」を観察してみよう！
                    </span>
                  </div>
                )}

                <div className="card-body" style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
                  {loading && !currentStep ? (
                    <div style={{ padding: 48, textAlign: 'center', color: '#64748b' }}>
                      うごきを準備中...
                    </div>
                  ) : (
                    <>
                      {currentStep && (
                        <div className={`narration-box phase-${currentStep.phase}`}>
                          <div className="narration-top">
                            <div className="narration-title">
                              <span className="step-pill">コマ {stepIdx + 1}</span>
                              {currentStep.title}
                            </div>
                            {exprLabel && currentStep.expression_result !== null && (
                              <span
                                className={`expr-badge ${showCodePanel ? 'mono' : ''} ${
                                  currentStep.expression_result ? 'is-true' : 'is-false'
                                }`}
                              >
                                {exprLabel} →{' '}
                                {showCodePanel
                                  ? currentStep.expression_result
                                    ? 'True（はい）'
                                    : 'False（いいえ）'
                                  : currentStep.expression_result
                                    ? '⭕ はい！'
                                    : '❌ ちがう'}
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

              <div className="bottom-info-grid">
                <section className="pitfall-card">
                  <h2 className="pitfall-title">
                    <Lightbulb size={18} color="#ea580c" />
                    なるほどポイント：{currentMeta.pitfall_title}
                  </h2>
                  <p className="pitfall-text">{currentMeta.pitfall_description}</p>
                  <ul className="takeaway-list">
                    {currentMeta.key_takeaways.map((tip, idx) => (
                      <li key={idx}>{tip}</li>
                    ))}
                  </ul>
                </section>

                <InputPanel
                  algorithmId={selectedId}
                  params={params}
                  onApply={(nextParams) => runSimulation(selectedId, nextParams, buggyMode)}
                />
              </div>
            </div>

            {/* Optional Engineer / Code Peek Column */}
            {showCodePanel && sim && currentStep && (
              <aside className="col-stack code-drawer">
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
              </aside>
            )}
          </main>
        </>
      )}
    </div>
  );
}
