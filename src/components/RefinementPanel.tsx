import React from 'react';
import { Sliders, Layers, Download, CheckCircle, AlertCircle, Share2, Palette } from 'lucide-react';

interface RefinementPanelProps {
  maskSettings: any;
  onMaskChange: (key: string, val: any) => void;
  bgSettings: any;
  onBgChange: (key: string, val: any) => void;
  exportSettings: any;
  onExportChange: (key: string, val: any) => void;
  onRenderPreview: () => void;
  onRenderExport: () => void;
  isProcessing: boolean;
  verificationResult: any;
}

export const RefinementPanel: React.FC<RefinementPanelProps> = ({
  maskSettings,
  onMaskChange,
  bgSettings,
  onBgChange,
  exportSettings,
  onExportChange,
  onRenderPreview,
  onRenderExport,
  isProcessing,
  verificationResult
}) => {
  return (
    <aside className="right-panel">
      {/* Mask Refinement Controls */}
      <div className="panel-section">
        <div className="section-title">
          <span>Mask Refinement & Presets</span>
          <Sliders size={14} />
        </div>

        <div className="control-group">
          <label className="label-row" style={{ marginBottom: '4px' }}>Quick Refinement Preset:</label>
          <select
            className="btn"
            style={{ width: '100%' }}
            defaultValue="custom"
            onChange={(e) => {
              const p = e.target.value;
              if (p === 'hair') {
                onMaskChange("feather", 1);
                onMaskChange("temporal_smoothing", 0.4);
                onMaskChange("decontamination", 0.6);
              } else if (p === 'green') {
                onMaskChange("threshold", 0.1);
                onMaskChange("contraction_expansion", -1);
                onMaskChange("feather", 2);
                onMaskChange("decontamination", 0.8);
              } else if (p === 'motion') {
                onMaskChange("temporal_smoothing", 0.2);
                onMaskChange("feather", 3);
                onMaskChange("decontamination", 0.3);
              } else if (p === 'contrast') {
                onMaskChange("threshold", 0.4);
                onMaskChange("feather", 1);
                onMaskChange("fill_holes", true);
              }
            }}
          >
            <option value="custom">-- Select Preset --</option>
            <option value="hair">Hair & Fine Detail Matting</option>
            <option value="green">Studio Green Screen Cleanup</option>
            <option value="motion">Fast Motion Blur Cutout</option>
            <option value="contrast">High Contrast Object</option>
          </select>
        </div>

        <div className="control-group">
          <div className="label-row">
            <span>Color Decontamination (Spill Reduction):</span>
            <span className="val-badge">{((maskSettings.decontamination || 0) * 100).toFixed(0)}%</span>
          </div>
          <input
            type="range"
            min="0"
            max="1"
            step="0.05"
            value={maskSettings.decontamination || 0}
            onChange={(e) => onMaskChange("decontamination", parseFloat(e.target.value))}
          />
        </div>

        <div className="control-group">
          <div className="label-row">
            <span>Threshold Cutoff:</span>
            <span className="val-badge">{maskSettings.threshold.toFixed(2)}</span>
          </div>
          <input
            type="range"
            min="0"
            max="1"
            step="0.05"
            value={maskSettings.threshold}
            onChange={(e) => onMaskChange("threshold", parseFloat(e.target.value))}
          />
        </div>

        <div className="control-group">
          <div className="label-row">
            <span>Contraction / Expansion:</span>
            <span className="val-badge">{maskSettings.contraction_expansion}px</span>
          </div>
          <input
            type="range"
            min="-20"
            max="20"
            step="1"
            value={maskSettings.contraction_expansion}
            onChange={(e) => onMaskChange("contraction_expansion", parseInt(e.target.value))}
          />
        </div>

        <div className="control-group">
          <div className="label-row">
            <span>Soft Gaussian Feathering:</span>
            <span className="val-badge">{maskSettings.feather}px</span>
          </div>
          <input
            type="range"
            min="0"
            max="30"
            step="1"
            value={maskSettings.feather}
            onChange={(e) => onMaskChange("feather", parseInt(e.target.value))}
          />
        </div>

        <div className="control-group">
          <div className="label-row">
            <span>Temporal Smoothing Filter:</span>
            <span className="val-badge">{maskSettings.temporal_smoothing.toFixed(2)}</span>
          </div>
          <input
            type="range"
            min="0.0"
            max="0.9"
            step="0.05"
            value={maskSettings.temporal_smoothing || 0}
            onChange={(e) => onMaskChange("temporal_smoothing", parseFloat(e.target.value))}
          />
        </div>
        <div className="control-group" style={{ marginTop: '4px' }}>
          <button
            className={`btn ${maskSettings.invert_mask ? 'btn-active' : ''}`}
            style={{ width: '100%', justifyContent: 'center' }}
            onClick={() => onMaskChange("invert_mask", !maskSettings.invert_mask)}
          >
            {maskSettings.invert_mask ? "✓ Mask Inverted" : "Invert Mask (Remove Subject)"}
          </button>
        </div>
      </div>

      {/* Social Platform Export Presets */}
      <div className="panel-section">
        <div className="section-title">
          <span>Social Aspect Ratio Preset</span>
          <Share2 size={14} />
        </div>

        <div className="radio-grid">
          <button
            className={`btn ${exportSettings.aspect_ratio === '16:9' || !exportSettings.aspect_ratio ? 'btn-active' : ''}`}
            onClick={() => onExportChange('aspect_ratio', '16:9')}
          >
            16:9 Landscape
          </button>
          <button
            className={`btn ${exportSettings.aspect_ratio === '9:16' ? 'btn-active' : ''}`}
            onClick={() => onExportChange('aspect_ratio', '9:16')}
          >
            9:16 Shorts/TikTok
          </button>
          <button
            className={`btn ${exportSettings.aspect_ratio === '1:1' ? 'btn-active' : ''}`}
            onClick={() => onExportChange('aspect_ratio', '1:1')}
          >
            1:1 Square
          </button>
          <button
            className={`btn ${exportSettings.aspect_ratio === '4:5' ? 'btn-active' : ''}`}
            onClick={() => onExportChange('aspect_ratio', '4:5')}
          >
            4:5 Portrait
          </button>
        </div>
      </div>

      {/* Background Replacement Setup */}
      <div className="panel-section">
        <div className="section-title">
          <span>Background Replacement</span>
          <Layers size={14} />
        </div>

        <div className="control-group">
          <label className="label-row" style={{ marginBottom: '4px' }}>Replacement Mode:</label>
          <select
            className="btn"
            style={{ width: '100%' }}
            value={bgSettings.mode}
            onChange={(e) => onBgChange("mode", e.target.value)}
          >
            <option value="transparent">Transparent (ProRes 4444 MOV / PNG)</option>
            <option value="color">Solid Color (Green/Custom)</option>
            <option value="blur">Blurred Original Background</option>
            <option value="matte">Grayscale Matte Video</option>
          </select>
        </div>

        {bgSettings.mode === 'color' && (
          <div className="control-group">
            <div className="label-row" style={{ marginBottom: '6px' }}>
              <span>Color Swatches:</span>
              <Palette size={13} color="var(--text-secondary)" />
            </div>
            <div style={{ display: 'flex', gap: '8px', marginBottom: '8px' }}>
              <button
                style={{ width: '28px', height: '28px', borderRadius: '4px', background: '#00FF00', border: '1px solid #fff', cursor: 'pointer' }}
                title="Studio Green (#00FF00)"
                onClick={() => onBgChange("color", [0, 255, 0])}
              />
              <button
                style={{ width: '28px', height: '28px', borderRadius: '4px', background: '#0000FF', border: '1px solid #fff', cursor: 'pointer' }}
                title="Studio Blue (#0000FF)"
                onClick={() => onBgChange("color", [0, 0, 255])}
              />
              <button
                style={{ width: '28px', height: '28px', borderRadius: '4px', background: '#FFFFFF', border: '1px solid #ccc', cursor: 'pointer' }}
                title="Studio White (#FFFFFF)"
                onClick={() => onBgChange("color", [255, 255, 255])}
              />
              <button
                style={{ width: '28px', height: '28px', borderRadius: '4px', background: '#000000', border: '1px solid #444', cursor: 'pointer' }}
                title="Void Black (#000000)"
                onClick={() => onBgChange("color", [0, 0, 0])}
              />
            </div>

            <input
              type="color"
              value={`#${bgSettings.color.map((x: number) => x.toString(16).padStart(2, '0')).join('')}`}
              onChange={(e) => {
                const hex = e.target.value;
                const r = parseInt(hex.slice(1, 3), 16);
                const g = parseInt(hex.slice(3, 5), 16);
                const b = parseInt(hex.slice(5, 7), 16);
                onBgChange("color", [r, g, b]);
              }}
              style={{ width: '100%', height: '32px', borderRadius: '4px', border: 'none', cursor: 'pointer' }}
            />
          </div>
        )}

        {bgSettings.mode === 'blur' && (
          <div className="control-group">
            <div className="label-row">
              <span>Blur Radius:</span>
              <span className="val-badge">{bgSettings.blur_radius}px</span>
            </div>
            <input
              type="range"
              min="3"
              max="51"
              step="2"
              value={bgSettings.blur_radius}
              onChange={(e) => onBgChange("blur_radius", parseInt(e.target.value))}
            />
          </div>
        )}
      </div>

      {/* Render Actions & Verification Report */}
      <div className="panel-section" style={{ marginTop: 'auto' }}>
        <button className="btn btn-primary" onClick={onRenderPreview} disabled={isProcessing} style={{ width: '100%', justifyContent: 'center' }}>
          Render 5s Preview Loop
        </button>

        <button className="btn" onClick={onRenderExport} disabled={isProcessing} style={{ width: '100%', justifyContent: 'center', borderColor: 'var(--accent-green)', color: 'var(--accent-green)' }}>
          <Download size={15} /> Export Final Video
        </button>

        {verificationResult && (
          <div style={{ background: verificationResult.verified ? 'rgba(0, 230, 118, 0.1)' : 'rgba(255, 61, 0, 0.1)', border: `1px solid ${verificationResult.verified ? 'var(--accent-green)' : 'var(--accent-red)'}`, padding: '10px', borderRadius: '6px', fontSize: '11px', display: 'flex', flexDirection: 'column', gap: '4px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontWeight: 600, color: verificationResult.verified ? 'var(--accent-green)' : 'var(--accent-red)' }}>
              {verificationResult.verified ? <CheckCircle size={14} /> : <AlertCircle size={14} />}
              {verificationResult.verified ? "FFprobe Verification Passed" : "Verification Warning"}
            </div>
            {verificationResult.verified ? (
              <>
                <div>Format: {verificationResult.format} ({verificationResult.width}x{verificationResult.height} @ {verificationResult.fps} FPS)</div>
                <div>Duration: {verificationResult.duration}s | Alpha: {verificationResult.has_alpha ? 'Verified Alpha' : 'N/A'}</div>
              </>
            ) : (
              <div>{verificationResult.error}</div>
            )}
          </div>
        )}
      </div>
    </aside>
  );
};
