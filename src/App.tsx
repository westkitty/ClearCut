import React, { useState, useEffect, useRef } from 'react';
import { TopBar } from './components/TopBar';
import { SourcePanel } from './components/SourcePanel';
import { Viewer } from './components/Viewer';
import { RefinementPanel } from './components/RefinementPanel';
import { TimelineBar } from './components/TimelineBar';
import { ToastContainer, ToastMessage } from './components/Toast';
import { UploadCloud } from 'lucide-react';

export function App() {
  const [status, setStatus] = useState<any>(null);
  const [videoMetadata, setVideoMetadata] = useState<any>(null);
  const [mode, setMode] = useState<string>('human');
  const [activeTool, setActiveTool] = useState<string>('none');
  const [positivePoints, setPositivePoints] = useState<number[][]>([]);
  const [negativePoints, setNegativePoints] = useState<number[][]>([]);
  const [selectionBox, setSelectionBox] = useState<number[] | null>(null);

  const [maskSettings, setMaskSettings] = useState<any>({
    threshold: 0.0,
    contraction_expansion: 0,
    feather: 2,
    temporal_smoothing: 0.3,
    decontamination: 0.0,
    fill_holes: false,
    remove_isolated: false
  });

  const [bgSettings, setBgSettings] = useState<any>({
    mode: 'transparent',
    color: [0, 255, 0],
    image_path: null,
    blur_radius: 21
  });

  const [exportSettings, setExportSettings] = useState<any>({
    export_type: 'mp4',
    preserve_audio: true
  });

  const [activeView, setActiveView] = useState<string>('composite');
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [currentJobId, setCurrentJobId] = useState<string | null>(null);
  const [jobStatus, setJobStatus] = useState<any>(null);

  const [currentTime, setCurrentTime] = useState<number>(0.0);
  const [duration, setDuration] = useState<number>(5.0);
  const [inPoint, setInPoint] = useState<number>(0.0);
  const [outPoint, setOutPoint] = useState<number>(5.0);
  const [isPlaying, setIsPlaying] = useState<boolean>(false);

  const [toasts, setToasts] = useState<ToastMessage[]>([]);
  const [isDraggingFile, setIsDraggingFile] = useState<boolean>(false);

  const fileInputRef = useRef<HTMLInputElement>(null);

  const addToast = (type: 'success' | 'error' | 'info', title: string, message: string) => {
    const id = Math.random().toString(36).substring(2, 9);
    setToasts(prev => [...prev, { id, type, title, message }]);
    setTimeout(() => {
      setToasts(prev => prev.filter(t => t.id !== id));
    }, 4000);
  };

  // Global Keyboard Shortcuts (UX Improvement #1)
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.target instanceof HTMLInputElement || e.target instanceof HTMLSelectElement || e.target instanceof HTMLTextAreaElement) {
        return;
      }

      if (e.code === 'Space') {
        e.preventDefault();
        setIsPlaying(prev => !prev);
      } else if (e.code === 'KeyI') {
        e.preventDefault();
        setInPoint(currentTime);
        addToast('info', 'Preview Range', `In point set to ${currentTime.toFixed(2)}s`);
      } else if (e.code === 'KeyO') {
        e.preventDefault();
        setOutPoint(currentTime);
        addToast('info', 'Preview Range', `Out point set to ${currentTime.toFixed(2)}s`);
      } else if (e.code === 'ArrowLeft') {
        e.preventDefault();
        const fps = videoMetadata?.probe?.fps || 30;
        setCurrentTime(prev => Math.max(0, prev - (1.0 / fps)));
      } else if (e.code === 'ArrowRight') {
        e.preventDefault();
        const fps = videoMetadata?.probe?.fps || 30;
        setCurrentTime(prev => Math.min(duration, prev + (1.0 / fps)));
      } else if ((e.metaKey || e.ctrlKey) && e.code === 'KeyO') {
        e.preventDefault();
        fileInputRef.current?.click();
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [currentTime, duration, videoMetadata]);

  // Drag & Drop File Handler (UX Improvement #3)
  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDraggingFile(true);
  };

  const handleDragLeave = () => {
    setIsDraggingFile(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDraggingFile(false);
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      uploadFile(e.dataTransfer.files[0]);
    }
  };

  const uploadFile = (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    addToast('info', 'Importing Video', `Uploading ${file.name}...`);

    fetch('/api/upload', { method: 'POST', body: formData })
      .then(res => res.json())
      .then(data => {
        setVideoMetadata(data);
        setDuration(data.probe?.duration || 5.0);
        setOutPoint(Math.min(5.0, data.probe?.duration || 5.0));
        addToast('success', 'Video Imported', `Successfully loaded ${file.name}`);
      })
      .catch(err => addToast('error', 'Import Failed', String(err)));
  };

  // Fetch API Status
  useEffect(() => {
    fetch('/api/status')
      .then(res => res.json())
      .then(data => setStatus(data))
      .catch(err => console.error("API offline:", err));
  }, []);

  // Poll Job Status
  useEffect(() => {
    if (!currentJobId) return;
    const interval = setInterval(() => {
      fetch(`/api/job/${currentJobId}`)
        .then(res => res.json())
        .then(data => {
          setJobStatus(data);
          if (data.status === 'completed') {
            setPreviewUrl(data.output_url);
            setCurrentJobId(null);
            addToast('success', 'Processing Complete', 'Render finished and verified with FFprobe!');
          } else if (data.status === 'failed' || data.status === 'cancelled') {
            setCurrentJobId(null);
            addToast('error', 'Processing Stopped', data.error || 'Job was cancelled');
          }
        })
        .catch(err => console.error("Job status error:", err));
    }, 500);
    return () => clearInterval(interval);
  }, [currentJobId]);

  const handleStartRender = (isPreview: boolean) => {
    if (!videoMetadata) {
      addToast('error', 'No Video File', 'Please open a video clip first.');
      return;
    }

    const payload = {
      video_path: videoMetadata.video_path,
      mode: mode,
      start_sec: inPoint,
      duration_sec: isPreview ? (outPoint - inPoint) : duration,
      is_preview: isPreview,
      positive_points: positivePoints,
      negative_points: negativePoints,
      selection_box: selectionBox,
      mask_settings: maskSettings,
      bg_settings: bgSettings,
      export_settings: exportSettings
    };

    addToast('info', isPreview ? 'Rendering Preview' : 'Exporting Video', 'Starting video processing engine on M1 MPS...');

    fetch('/api/process', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    })
      .then(res => res.json())
      .then(data => {
        setCurrentJobId(data.job_id);
        setJobStatus({ status: 'running', processed_frames: 0, total_frames: 1 });
      })
      .catch(err => addToast('error', 'Render Error', String(err)));
  };

  return (
    <div
      className="app-container"
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
    >
      <input
        type="file"
        ref={fileInputRef}
        onChange={(e) => {
          if (e.target.files && e.target.files.length > 0) uploadFile(e.target.files[0]);
        }}
        accept="video/*"
        style={{ display: 'none' }}
      />

      <TopBar
        onOpenVideo={() => fileInputRef.current?.click()}
        onSaveProject={() => addToast('info', 'Save Project', 'Use Cmd+S or project menu.')}
        onLoadProject={() => fileInputRef.current?.click()}
        lanEnabled={status?.lan_enabled || false}
        onToggleLan={() => setStatus((prev: any) => ({ ...prev, lan_enabled: !prev?.lan_enabled }))}
        deviceInfo={status?.device || 'M1 MPS'}
        isProcessing={!!currentJobId}
      />

      <div className="main-workspace">
        <SourcePanel
          videoMetadata={videoMetadata}
          mode={mode}
          onModeChange={setMode}
          activeTool={activeTool}
          onToolChange={setActiveTool}
          positivePoints={positivePoints}
          negativePoints={negativePoints}
          selectionBox={selectionBox}
          onClearSelection={() => {
            setPositivePoints([]);
            setNegativePoints([]);
            setSelectionBox(null);
            addToast('info', 'Selection Reset', 'Cleared all prompt points.');
          }}
        />

        <Viewer
          videoMetadata={videoMetadata}
          previewUrl={previewUrl}
          activeView={activeView}
          onViewChange={setActiveView}
          activeTool={activeTool}
          onAddPoint={(pt, isPos) => {
            if (isPos) setPositivePoints(prev => [...prev, pt]);
            else setNegativePoints(prev => [...prev, pt]);
          }}
          positivePoints={positivePoints}
          negativePoints={negativePoints}
          isPlaying={isPlaying}
          onTogglePlay={() => setIsPlaying(!isPlaying)}
          currentTime={currentTime}
          duration={duration}
          onSeek={setCurrentTime}
          isProcessing={!!currentJobId}
        />

        <RefinementPanel
          maskSettings={maskSettings}
          onMaskChange={(k, v) => setMaskSettings((prev: any) => ({ ...prev, [k]: v }))}
          bgSettings={bgSettings}
          onBgChange={(k, v) => setBgSettings((prev: any) => ({ ...prev, [k]: v }))}
          exportSettings={exportSettings}
          onExportChange={(k, v) => setExportSettings((prev: any) => ({ ...prev, [k]: v }))}
          onRenderPreview={() => handleStartRender(true)}
          onRenderExport={() => handleStartRender(false)}
          isProcessing={!!currentJobId}
          verificationResult={jobStatus?.verification}
        />
      </div>

      <TimelineBar
        currentTime={currentTime}
        duration={duration}
        currentFrame={Math.round(currentTime * (videoMetadata?.probe?.fps || 30))}
        totalFrames={videoMetadata?.probe?.total_frames || 150}
        inPoint={inPoint}
        outPoint={outPoint}
        onInPointChange={setInPoint}
        onOutPointChange={setOutPoint}
        onSeek={setCurrentTime}
        isPlaying={isPlaying}
        onTogglePlay={() => setIsPlaying(!isPlaying)}
        jobStatus={jobStatus}
        onCancelJob={() => fetch(`/api/cancel/${currentJobId}`, { method: 'POST' })}
      />

      <ToastContainer toasts={toasts} onDismiss={(id) => setToasts(prev => prev.filter(t => t.id !== id))} />

      {isDraggingFile && (
        <div className="drop-overlay">
          <UploadCloud size={48} />
          <span style={{ fontSize: '18px', fontWeight: 700 }}>Drop Video File Here to Import</span>
        </div>
      )}
    </div>
  );
}
