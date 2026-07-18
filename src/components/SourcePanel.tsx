import React from 'react';
import { Video, User, Crosshair, PlusCircle, MinusCircle, Square, RotateCcw } from 'lucide-react';

interface SourcePanelProps {
  videoMetadata: any;
  mode: string; // "human" or "general"
  onModeChange: (newMode: string) => void;
  activeTool: string; // "positive", "negative", "box", "none"
  onToolChange: (tool: string) => void;
  positivePoints: number[][];
  negativePoints: number[][];
  selectionBox: number[] | null;
  onClearSelection: () => void;
}

export const SourcePanel: React.FC<SourcePanelProps> = ({
  videoMetadata,
  mode,
  onModeChange,
  activeTool,
  onToolChange,
  positivePoints,
  negativePoints,
  selectionBox,
  onClearSelection
}) => {
  return (
    <aside className="left-panel">
      <div className="panel-section">
        <div className="section-title">
          <span>Source & Video Metadata</span>
          <Video size={14} />
        </div>

        {videoMetadata ? (
          <div style={{ background: 'var(--bg-panel)', padding: '12px', borderRadius: '6px', display: 'flex', flexDirection: 'column', gap: '6px', fontSize: '12px' }}>
            <div className="label-row">
              <span style={{ color: 'var(--text-muted)' }}>Filename:</span>
              <span className="val-badge" style={{ maxWidth: '140px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{videoMetadata.filename}</span>
            </div>
            <div className="label-row">
              <span style={{ color: 'var(--text-muted)' }}>Resolution:</span>
              <span className="val-badge">{videoMetadata.probe?.width} x {videoMetadata.probe?.height}</span>
            </div>
            <div className="label-row">
              <span style={{ color: 'var(--text-muted)' }}>Frame Rate:</span>
              <span className="val-badge">{videoMetadata.probe?.fps} FPS</span>
            </div>
            <div className="label-row">
              <span style={{ color: 'var(--text-muted)' }}>Duration:</span>
              <span className="val-badge">{videoMetadata.probe?.duration}s ({videoMetadata.probe?.total_frames} frames)</span>
            </div>
            <div className="label-row">
              <span style={{ color: 'var(--text-muted)' }}>Audio Track:</span>
              <span className="val-badge" style={{ color: videoMetadata.probe?.has_audio ? 'var(--accent-green)' : 'var(--accent-orange)' }}>
                {videoMetadata.probe?.has_audio ? `AAC / Muxed` : 'No Audio'}
              </span>
            </div>
          </div>
        ) : (
          <div style={{ padding: '20px 10px', textAlign: 'center', color: 'var(--text-muted)', fontSize: '12px', border: '1px dashed var(--border-color)', borderRadius: '6px' }}>
            No video loaded. Click "Open Video" in the top bar to import a clip.
          </div>
        )}
      </div>

      <div className="panel-section">
        <div className="section-title">
          <span>Processing Mode</span>
          <User size={14} />
        </div>

        <div className="radio-grid">
          <button
            className={`btn ${mode === 'human' ? 'btn-active' : ''}`}
            onClick={() => onModeChange('human')}
            style={{ flexDirection: 'column', height: 'auto', padding: '10px', alignItems: 'flex-start' }}
          >
            <span style={{ fontWeight: 600, fontSize: '12px' }}>Precision Human</span>
            <span style={{ fontSize: '10px', color: 'var(--text-muted)', textAlign: 'left' }}>RVM Soft Alpha Matte + Temporal Recurrence</span>
          </button>

          <button
            className={`btn ${mode === 'general' ? 'btn-active' : ''}`}
            onClick={() => onModeChange('general')}
            style={{ flexDirection: 'column', height: 'auto', padding: '10px', alignItems: 'flex-start' }}
          >
            <span style={{ fontWeight: 600, fontSize: '12px' }}>General Subject</span>
            <span style={{ fontSize: '10px', color: 'var(--text-muted)', textAlign: 'left' }}>Point/Box Spatial Cutout Segmentation</span>
          </button>
        </div>
      </div>

      <div className="panel-section">
        <div className="section-title">
          <span>Subject Selection Tools</span>
          <Crosshair size={14} />
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <button
            className={`btn ${activeTool === 'positive' ? 'btn-active' : ''}`}
            onClick={() => onToolChange(activeTool === 'positive' ? 'none' : 'positive')}
          >
            <PlusCircle size={15} color="var(--accent-green)" /> + Click to Keep ({positivePoints.length})
          </button>

          <button
            className={`btn ${activeTool === 'negative' ? 'btn-active' : ''}`}
            onClick={() => onToolChange(activeTool === 'negative' ? 'none' : 'negative')}
          >
            <MinusCircle size={15} color="var(--accent-red)" /> - Click to Exclude ({negativePoints.length})
          </button>

          <button
            className={`btn ${activeTool === 'box' ? 'btn-active' : ''}`}
            onClick={() => onToolChange(activeTool === 'box' ? 'none' : 'box')}
          >
            <Square size={15} color="var(--accent-cyan)" /> Selection Box {selectionBox ? '(Set)' : ''}
          </button>

          {(positivePoints.length > 0 || negativePoints.length > 0 || selectionBox) && (
            <button className="btn" onClick={onClearSelection} style={{ color: 'var(--accent-orange)' }}>
              <RotateCcw size={14} /> Clear Selection Prompts
            </button>
          )}
        </div>
      </div>
    </aside>
  );
};
