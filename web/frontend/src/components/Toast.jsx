import React from 'react';
import { CheckCircle2, AlertTriangle, XCircle, Info, X } from 'lucide-react';

const STYLES = {
  success: {
    border: 'border-emeraldBrand/40 bg-[#0D1E1D]',
    icon: CheckCircle2,
    iconColor: 'text-emeraldBrand',
  },
  error: {
    border: 'border-roseBrand/40 bg-[#1F1219]',
    icon: XCircle,
    iconColor: 'text-roseBrand',
  },
  warning: {
    border: 'border-amberBrand/40 bg-[#1F1A11]',
    icon: AlertTriangle,
    iconColor: 'text-amberBrand',
  },
  info: {
    border: 'border-cyanBrand/40 bg-[#0F1B2B]',
    icon: Info,
    iconColor: 'text-cyanBrand',
  },
};

export default function ToastContainer({ toasts = [], onDismiss }) {
  if (!toasts.length) return null;
  return (
    <div className="pointer-events-none fixed bottom-5 right-5 z-50 flex w-full max-w-sm flex-col gap-2.5">
      {toasts.map((t) => {
        const cfg = STYLES[t.type] || STYLES.info;
        const Icon = cfg.icon;
        return (
          <div
            key={t.id}
            className={`pointer-events-auto animate-fade-in-up flex items-start gap-3 rounded-xl border px-4 py-3 shadow-card backdrop-blur-md ${cfg.border}`}
          >
            <Icon className={`mt-0.5 h-4 w-4 shrink-0 ${cfg.iconColor}`} />
            <div className="min-w-0 flex-1">
              {t.title && <p className="text-sm font-semibold text-white">{t.title}</p>}
              {t.message && <p className="mt-0.5 text-xs leading-relaxed text-slate-300">{t.message}</p>}
            </div>
            <button
              type="button"
              onClick={() => onDismiss(t.id)}
              className="rounded p-0.5 text-slate-400 transition hover:bg-white/10 hover:text-white"
              aria-label="Cerrar notificación"
            >
              <X className="h-3.5 w-3.5" />
            </button>
          </div>
        );
      })}
    </div>
  );
}
