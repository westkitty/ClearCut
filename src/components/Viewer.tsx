import React, { useState, useRef } from 'react';
import { Eye, ZoomIn, ZoomOut, RefreshCw, Move } from 'lucide-react';

interface ViewerProps {
  videoMetadata: any;
  previewUrl: string | null;
  activeView: string; // "original", "foreground", "mask", "checkerboard", "composite", "split"
  onViewChange: (view: string) => void;
  activeTool: string;
  onAddPoint: (pt: number[], isPositive: boolean) => void;
  positivePoints: number[][];
  negativePoints: number[][];
  isPlaying: boolean;
  onTogglePlay: () => void;
  currentTime: number;
  duration: number;
  onSeek: (time: number) => void;
  isProcessing: boolean;
}

export const Viewer: React.FC<ViewerProps> = ({
  videoMetadata,
  previewUrl,
  activeView,
  onViewChange,
  activeTool,
  onAddPoint,
  positivePoints,
  negativePoints,
  isPlaying,
  onTogglePlay,
  currentTime,
  duration,
  onSeek,
  isProcessing
}) => {
  const [zoom, setZoom] = useState(100);
  const [pan, setPan] = useState<{ x: number; y: number }>({ x: 0, y: 0 });
  const [isPanning, setIsPanning] = useState(false);
  const [startPan, setStartPan] = useState<{ x: number; y: number }>({ x: 0, y: 0 });

  const viewportRef = useRef<HTMLDivElement>(null);

  const handleWheel = (e: React.WheelEvent) => {
    e.preventDefault();
    const delta = e.deltaY < 0 ? 15 : -15;
    setZoom(prev => Math.min(500, Math.max(50, prev + delta)));
  };

  const handleMouseDown = (e: React.MouseEvent) => {
    if (e.button === 1 || e.shiftKey || activeTool === 'pan') {
      setIsPanning(true);
      setStartPan({ x: e.clientX - pan.x, y: e.clientY - pan.y });
    }
  };

  const handleMouseMove = (e: React.MouseEvent) => {
    if (isPanning) {
      setPan({ x: e.clientX - startPan.x, y: e.clientY - startPan.y });
    }
  };

  const handleMouseUp = () => {
    setIsPanning(false);
  };

  const handleCanvasClick = (e: React.MouseEvent<HTMLDivElement>) => {
    if (!viewportRef.current || activeTool === 'none' || activeTool === 'pan' || isPanning) return;
    const rect = viewportRef.current.getBoundingClientRect();
    const x = ((e.clientX - rect.left) / rect.width) * (videoMetadata?.probe?.width || 640);
    const y = ((e.clientY - rect.top) / rect.height) * (videoMetadata?.probe?.height || 360);

    if (activeTool === 'positive') {
      onAddPoint([Math.round(x), Math.round(y)], true);
    } else if (activeTool === 'negative') {
      onAddPoint([Math.round(x), Math.round(y)], false);
    }
  };

  const currentMediaSrc = previewUrl || (videoMetadata?.thumbnail_url || null);

  return (
    <div className="center-viewer-container">
      <div className="viewer-toolbar">
        <div className="view-tabs">
          <button className={`view-tab ${activeView === 'original' ? 'active' : ''}`} onClick={() => onViewChange('original')}>Original</button>
          <button className={`view-tab ${activeView === 'mask' ? 'active' : ''}`} onClick={() => onViewChange('mask')}>Alpha / Mask</button>
          <button className={`view-tab ${activeView === 'checkerboard' ? 'active' : ''}`} onClick={() => onViewChange('checkerboard')}>Checkerboard</button>
          <button className={`view-tab ${activeView === 'composite' ? 'active' : ''}`} onClick={() => onViewChange('composite')}>Composite</button>
          <button className={`view-tab ${activeView === 'split' ? 'active' : ''}`} onClick={() => onViewChange('split')}>Split Compare</button>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <button className="btn" style={{ padding: '0 8px', height: '28px' }} onClick={() => setZoom(Math.max(50, zoom - 25))}><ZoomOut size={13} /></button>
          <span style={{ fontSize: '11px', fontFamily: 'var(--font-mono)', color: 'var(--text-secondary)' }}>{zoom}%</span>
          <button className="btn" style={{ padding: '0 8px', height: '28px' }} onClick={() => setZoom(Math.min(500, zoom + 25))}><ZoomIn size={13} /></button>
          <button className="btn" style={{ padding: '0 8px', height: '28px' }} onClick={() => { setZoom(100); setPan({ x: 0, y: 0 }); }}><RefreshCw size={13} /></button>
        </div>
      </div>

      <div
        className={`canvas-viewport ${activeView === 'checkerboard' ? 'checkerboard-bg' : ''}`}
        ref={viewportRef}
        onClick={handleCanvasClick}
        onWheel={handleWheel}
        onMouseDown={handleMouseDown}
        onMouseMove={handleMouseMove}
        onMouseUp={handleMouseUp}
        style={{ cursor: isPanning ? 'grabbing' : activeTool !== 'none' ? 'crosshair' : 'default' }}
      >
        {currentMediaSrc ? (
          <div style={{
            transform: `translate(${pan.x}px, ${pan.y}px) scale(${zoom / 100})`,
            transition: isPanning ? 'none' : 'transform 0.1s ease',
            position: 'relative',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center'
          }}>
            {previewUrl && (previewUrl.endsWith('.mp4') || previewUrl.endsWith('.mov')) ? (
              <video
                src={previewUrl}
                className="display-media"
                controls={false}
                autoPlay
                loop
                muted
              />
            ) : (
              <img src={currentMediaSrc} alt="Preview display" className="display-media" />
            )}

            {/* Glowing Prompt Markers overlay */}
            {positivePoints.map((pt, idx) => (
              <div
                key={`pos-${idx}`}
                title={`Keep Point (${pt[0]}, ${pt[1]})`}
                style={{
                  position: 'absolute',
                  left: `${(pt[0] / (videoMetadata?.probe?.width || 640)) * 100}%`,
                  top: `${(pt[1] / (videoMetadata?.probe?.height || 360)) * 100}%`,
                  width: '14px',
                  height: '14px',
                  borderRadius: '50%',
                  background: 'var(--accent-green)',
                  border: '2px solid #fff',
                  transform: 'translate(-50%, -50%)',
                  boxShadow: '0 0 14px rgba(0, 230, 118, 0.9)',
                  pointerEvents: 'auto',
                  cursor: 'pointer'
                }}
              />
            ))}

            {negativePoints.map((pt, idx) => (
              <div
                key={`neg-${idx}`}
                title={`Exclude Point (${pt[0]}, ${pt[1]})`}
                style={{
                  position: 'absolute',
                  left: `${(pt[0] / (videoMetadata?.probe?.width || 640)) * 100}%`,
                  top: `${(pt[1] / (videoMetadata?.probe?.height || 360)) * 100}%`,
                  width: '14px',
                  height: '14px',
                  borderRadius: '50%',
                  background: 'var(--accent-red)',
                  border: '2px solid #fff',
                  transform: 'translate(-50%, -50%)',
                  boxShadow: '0 0 14px rgba(255, 61, 0, 0.9)',
                  pointerEvents: 'auto',
                  cursor: 'pointer'
                }}
              />
            ))}
          </div>
        ) : (
          <div style={{ color: 'var(--text-muted)', fontSize: '13px', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '8px' }}>
            <Eye size={32} opacity={0.4} />
            <span>Import a video to begin interactive preview</span>
          </div>
        )}

        {isProcessing && (
          <div style={{ position: 'absolute', inset: 0, background: 'rgba(5, 6, 8, 0.7)', backdropFilter: 'blur(3px)', display: 'flex', alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: '12px' }}>
            <RefreshCw size={28} className="spin" style={{ color: 'var(--accent-cyan)' }} />
            <span style={{ fontSize: '13px', fontWeight: 600 }}>Processing Video Frames on M1 MPS...</span>
          </div>
        )}
      </div>
    </div>
  );
};
