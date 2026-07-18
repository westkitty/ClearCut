import React from 'react';
import { Play, Pause, XCircle } from 'lucide-react';

interface TimelineBarProps {
  currentTime: number;
  duration: number;
  currentFrame: number;
  totalFrames: number;
  inPoint: number;
  outPoint: number;
  onInPointChange: (val: number) => void;
  onOutPointChange: (val: number) => void;
  onSeek: (time: number) => void;
  isPlaying: boolean;
  onTogglePlay: () => void;
  jobStatus: any;
  onCancelJob: () => void;
}

export const TimelineBar: React.FC<TimelineBarProps> = ({
  currentTime,
  duration,
  currentFrame,
  totalFrames,
  inPoint,
  outPoint,
  onInPointChange,
  onOutPointChange,
  onSeek,
  isPlaying,
  onTogglePlay,
  jobStatus,
  onCancelJob
}) => {
  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = (seconds % 60).toFixed(2);
    return `${mins.toString().padStart(2, '0')}:${secs.padStart(5, '0')}`;
  };

  const isJobRunning = jobStatus && jobStatus.status === 'running';

  return (
    <footer className="bottom-timeline">
      <div className="timeline-controls">
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <button className="btn" onClick={onTogglePlay} style={{ width: '34px', padding: 0, justifyContent: 'center' }}>
            {isPlaying ? <Pause size={15} /> : <Play size={15} />}
          </button>

          <div className="time-display">
            {formatTime(currentTime)} / {formatTime(duration)}
            <span style={{ fontSize: '11px', color: 'var(--text-muted)', marginLeft: '8px' }}>
              (Frame {currentFrame} / {totalFrames})
            </span>
          </div>
        </div>

        {isJobRunning ? (
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <span style={{ fontSize: '12px', color: 'var(--accent-cyan)', fontWeight: 600 }}>
              Processing Frame {jobStatus.processed_frames} / {jobStatus.total_frames} ({jobStatus.progress_percent}%)
            </span>
            <button className="btn" onClick={onCancelJob} style={{ borderColor: 'var(--accent-red)', color: 'var(--accent-red)' }}>
              <XCircle size={14} /> Cancel
            </button>
          </div>
        ) : (
          <div style={{ fontSize: '12px', color: 'var(--text-secondary)' }}>
            Preview Range: {inPoint.toFixed(1)}s - {outPoint.toFixed(1)}s
          </div>
        )}
      </div>

      <div className="scrubber-track" onClick={(e) => {
        const rect = e.currentTarget.getBoundingClientRect();
        const ratio = (e.clientX - rect.left) / rect.width;
        onSeek(ratio * duration);
      }}>
        {isJobRunning ? (
          <div className="progress-bar-fill" style={{ width: `${jobStatus.progress_percent}%` }} />
        ) : (
          <div
            style={{
              position: 'absolute',
              top: 0,
              bottom: 0,
              left: `${(currentTime / (duration || 1)) * 100}%`,
              width: '2px',
              background: 'var(--accent-cyan)',
              boxShadow: '0 0 6px var(--accent-cyan)'
            }}
          />
        )}
      </div>
    </footer>
  );
};
