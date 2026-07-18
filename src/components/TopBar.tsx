import React from 'react';
import { Upload, Save, FolderOpen, Shield, Globe, Cpu, Trash2 } from 'lucide-react';

interface TopBarProps {
  onOpenVideo: () => void;
  onSaveProject: () => void;
  onLoadProject: () => void;
  lanEnabled: boolean;
  onToggleLan: () => void;
  deviceInfo: string;
  isProcessing: boolean;
}

export const TopBar: React.FC<TopBarProps> = ({
  onOpenVideo,
  onSaveProject,
  onLoadProject,
  lanEnabled,
  onToggleLan,
  deviceInfo,
  isProcessing
}) => {
  return (
    <header className="top-bar">
      <div className="logo-area">
        <div className="logo-icon">CC</div>
        <span>ClearCut Local</span>
        <span className="badge-local">Localhost M1</span>
        {deviceInfo && (
          <span style={{ fontSize: '11px', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '4px' }}>
            <Cpu size={12} /> {deviceInfo}
          </span>
        )}
      </div>

      <div className="top-controls">
        <button className="btn" onClick={onOpenVideo} disabled={isProcessing}>
          <Upload size={15} /> Open Video
        </button>
        <button className="btn" onClick={onSaveProject} disabled={isProcessing}>
          <Save size={15} /> Save Project
        </button>
        <button className="btn" onClick={onLoadProject} disabled={isProcessing}>
          <FolderOpen size={15} /> Open Project
        </button>

        <button
          className="btn"
          onClick={() => {
            fetch('/api/clean', { method: 'POST' });
          }}
          disabled={isProcessing}
          title="Clean preview frame cache"
        >
          <Trash2 size={15} /> Clean Cache
        </button>
        
        <button 
          className={`btn ${lanEnabled ? 'btn-active' : ''}`} 
          onClick={onToggleLan}
          title={lanEnabled ? "LAN Sharing Active (Local Network)" : "Localhost Bound Only"}
        >
          <Globe size={15} /> {lanEnabled ? "LAN Active" : "Local Only"}
        </button>
      </div>
    </header>
  );
};

