import {
  ChevronLeft,
  ChevronRight,
  Pause,
  Play,
  SkipBack,
  SkipForward,
} from 'lucide-react';

interface PlaybackControlsProps {
  currentIndex: number;
  totalSteps: number;
  isPlaying: boolean;
  speedMs: number;
  onSeek: (index: number) => void;
  onTogglePlay: () => void;
  onSpeedChange: (ms: number) => void;
}

const SPEED_OPTIONS = [
  { label: 'ゆっくり', ms: 1600 },
  { label: 'ふつう', ms: 950 },
  { label: 'はやい', ms: 480 },
  { label: '超はやい', ms: 200 },
];

export function PlaybackControls({
  currentIndex,
  totalSteps,
  isPlaying,
  speedMs,
  onSeek,
  onTogglePlay,
  onSpeedChange,
}: PlaybackControlsProps) {
  const maxIndex = Math.max(0, totalSteps - 1);

  return (
    <div className="playback-bar">
      <div className="playback-row">
        <div className="playback-buttons">
          <button
            className="icon-btn"
            onClick={() => onSeek(0)}
            disabled={currentIndex <= 0}
            title="最初に戻る"
          >
            <SkipBack size={16} />
          </button>
          <button
            className="icon-btn"
            onClick={() => onSeek(Math.max(0, currentIndex - 1))}
            disabled={currentIndex <= 0}
            title="1コマ戻る (←キー)"
          >
            <ChevronLeft size={18} />
          </button>
          <button
            className={`play-btn ${isPlaying ? 'playing' : ''}`}
            onClick={onTogglePlay}
          >
            {isPlaying ? <Pause size={16} /> : <Play size={16} />}
            {isPlaying
              ? '一時停止'
              : currentIndex >= maxIndex
                ? 'もういちど見る'
                : 'うごきを見てみる'}
          </button>
          <button
            className="icon-btn"
            onClick={() => onSeek(Math.min(maxIndex, currentIndex + 1))}
            disabled={currentIndex >= maxIndex}
            title="1コマ進む (→キー)"
          >
            <ChevronRight size={18} />
          </button>
          <button
            className="icon-btn"
            onClick={() => onSeek(maxIndex)}
            disabled={currentIndex >= maxIndex}
            title="最後まで見る"
          >
            <SkipForward size={16} />
          </button>
        </div>

        <div className="speed-control">
          <span>スピード</span>
          <div className="speed-pills">
            {SPEED_OPTIONS.map((opt) => (
              <button
                key={opt.label}
                className={`speed-pill ${speedMs === opt.ms ? 'active' : ''}`}
                onClick={() => onSpeedChange(opt.ms)}
              >
                {opt.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      <div className="timeline-row">
        <input
          type="range"
          min={0}
          max={maxIndex}
          value={currentIndex}
          onChange={(e) => onSeek(Number(e.target.value))}
          className="timeline-slider"
          aria-label="コマ送りスライダー"
        />
        <span className="timeline-counter mono">
          {currentIndex + 1} / {Math.max(1, totalSteps)} コマ
        </span>
      </div>
    </div>
  );
}
