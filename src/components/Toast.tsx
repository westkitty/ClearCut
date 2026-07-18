import React from 'react';
import { CheckCircle, AlertCircle, Info, X } from 'lucide-react';

export interface ToastMessage {
  id: string;
  type: 'success' | 'error' | 'info';
  title: string;
  message: string;
}

interface ToastProps {
  toasts: ToastMessage[];
  onDismiss: (id: string) => void;
}

export const ToastContainer: React.FC<ToastProps> = ({ toasts, onDismiss }) => {
  return (
    <div style={{
      position: 'fixed',
      bottom: '20px',
      right: '20px',
      display: 'flex',
      flexDirection: 'column',
      gap: '10px',
      zIndex: 2000,
      pointerEvents: 'none'
    }}>
      {toasts.map((toast) => (
        <div
          key={toast.id}
          style={{
            pointerEvents: 'auto',
            minWidth: '280px',
            maxWidth: '360px',
            background: 'rgba(24, 28, 36, 0.9)',
            backdropFilter: 'blur(12px)',
            border: `1px solid ${
              toast.type === 'success'
                ? 'var(--accent-green)'
                : toast.type === 'error'
                ? 'var(--accent-red)'
                : 'var(--accent-cyan)'
            }`,
            borderRadius: '8px',
            padding: '12px 16px',
            boxShadow: '0 10px 30px rgba(0,0,0,0.6)',
            display: 'flex',
            alignItems: 'flex-start',
            gap: '12px',
            color: 'var(--text-primary)',
            animation: 'slideIn 0.25s cubic-bezier(0.16, 1, 0.3, 1)'
          }}
        >
          {toast.type === 'success' && <CheckCircle size={18} color="var(--accent-green)" style={{ flexShrink: 0, marginTop: '2px' }} />}
          {toast.type === 'error' && <AlertCircle size={18} color="var(--accent-red)" style={{ flexShrink: 0, marginTop: '2px' }} />}
          {toast.type === 'info' && <Info size={18} color="var(--accent-cyan)" style={{ flexShrink: 0, marginTop: '2px' }} />}
          
          <div style={{ flex: 1 }}>
            <div style={{ fontWeight: 600, fontSize: '13px', marginBottom: '2px' }}>{toast.title}</div>
            <div style={{ fontSize: '12px', color: 'var(--text-secondary)' }}>{toast.message}</div>
          </div>

          <button
            onClick={() => onDismiss(toast.id)}
            style={{ background: 'none', border: 'none', color: 'var(--text-muted)', cursor: 'pointer', padding: '2px' }}
          >
            <X size={14} />
          </button>
        </div>
      ))}
    </div>
  );
};
