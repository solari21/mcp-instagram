import React, { useEffect, useRef, useState } from 'react';
import { Image as ImageIcon, Loader2, Sparkles, Trash2, Upload, X } from 'lucide-react';
import { apiFetch } from '../api.js';

export default function BackgroundPicker({
  selectedUrl,
  onSelect,
  blur,
  onBlurChange,
  opacity,
  onOpacityChange,
  aspectRatio = '4:5',
  toast,
}) {
  const [backgrounds, setBackgrounds] = useState([]);
  const [geminiConfigured, setGeminiConfigured] = useState(false);
  const [loadingList, setLoadingList] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [prompt, setPrompt] = useState('');
  const fileRef = useRef(null);

  const loadBackgrounds = async () => {
    setLoadingList(true);
    try {
      const data = await apiFetch('/backgrounds');
      setBackgrounds(Array.isArray(data?.backgrounds) ? data.backgrounds : []);
      setGeminiConfigured(Boolean(data?.gemini_configured));
    } catch {
      // silent fallback
    } finally {
      setLoadingList(false);
    }
  };

  useEffect(() => {
    loadBackgrounds();
  }, []);

  const handleUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    try {
      const form = new FormData();
      form.append('file', file);
      const resp = await fetch('/api/backgrounds/upload', { method: 'POST', body: form });
      const data = await resp.json();
      if (!resp.ok) throw new Error(data?.detail || `HTTP ${resp.status}`);
      await loadBackgrounds();
      onSelect(data.media_url);
      toast?.success('Fondo subido', data.filename);
    } catch (err) {
      toast?.error('Error subiendo fondo', err.message);
    } finally {
      setUploading(false);
      if (fileRef.current) fileRef.current.value = '';
    }
  };

  const handleGenerateGemini = async () => {
    if (prompt.trim().length < 3) {
      toast?.error('Prompt muy corto', 'Describe el fondo en al menos 3 caracteres.');
      return;
    }
    setGenerating(true);
    try {
      const data = await apiFetch('/backgrounds/generate-gemini', {
        method: 'POST',
        body: { prompt: prompt.trim(), aspect_ratio: aspectRatio },
      });
      await loadBackgrounds();
      onSelect(data.media_url);
      setPrompt('');
      toast?.success('Fondo generado con Gemini', data.filename);
    } catch (err) {
      toast?.error('Gemini Imagen', err.message);
    } finally {
      setGenerating(false);
    }
  };

  const handleDelete = async (e, filename, url) => {
    e.stopPropagation();
    try {
      await apiFetch(`/backgrounds/${encodeURIComponent(filename)}`, { method: 'DELETE' });
      if (selectedUrl === url) onSelect('');
      await loadBackgrounds();
    } catch (err) {
      toast?.error('Error eliminando fondo', err.message);
    }
  };

  return (
    <div className="space-y-3 rounded-xl border border-borderline bg-canvas/60 p-3.5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <span className="flex items-center gap-1.5 text-xs font-semibold text-slate-200">
          <ImageIcon className="h-3.5 w-3.5 text-accent" />
          Imagen de fondo (opcional)
        </span>
        <div className="flex items-center gap-2">
          {selectedUrl && (
            <button
              type="button"
              onClick={() => onSelect('')}
              className="inline-flex items-center gap-1 rounded-md border border-borderline px-2 py-1 text-[11px] text-slate-300 hover:border-roseBrand/60 hover:text-rose-300"
            >
              <X className="h-3 w-3" />
              Quitar
            </button>
          )}
          <input
            ref={fileRef}
            type="file"
            accept="image/png,image/jpeg,image/webp"
            onChange={handleUpload}
            className="hidden"
          />
          <button
            type="button"
            onClick={() => fileRef.current?.click()}
            disabled={uploading}
            className="inline-flex items-center gap-1.5 rounded-lg border border-borderline bg-panel px-2.5 py-1 text-[11px] font-medium text-slate-200 transition hover:border-accent"
          >
            {uploading ? <Loader2 className="h-3 w-3 animate-spin" /> : <Upload className="h-3 w-3" />}
            Subir imagen
          </button>
        </div>
      </div>

      {/* Gemini prompt generator */}
      <div className="flex flex-col gap-2 sm:flex-row">
        <input
          type="text"
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          placeholder="Ej: escritorio dark minimalista con luz cian y teclado mecánico..."
          className="studio-input flex-1 text-xs"
          onKeyDown={(e) => {
            if (e.key === 'Enter') {
              e.preventDefault();
              handleGenerateGemini();
            }
          }}
        />
        <button
          type="button"
          onClick={handleGenerateGemini}
          disabled={generating}
          className="inline-flex shrink-0 items-center justify-center gap-1.5 rounded-lg border border-accent/40 bg-accent/15 px-3 py-1.5 text-xs font-semibold text-cyan-200 transition hover:bg-accent/25 disabled:opacity-50"
        >
          {generating ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Sparkles className="h-3.5 w-3.5" />}
          Generar con Gemini
        </button>
      </div>
      {!geminiConfigured && (
        <p className="text-[10px] text-amber-300/90">
          Para generar con Gemini Imagen añade <code className="font-mono">GEMINI_API_KEY</code> en el archivo <code className="font-mono">.env</code> del proyecto (la subida de imágenes propias funciona ya mismo).
        </p>
      )}

      {/* Thumbnails */}
      {loadingList && backgrounds.length === 0 ? (
        <p className="text-[11px] text-slate-500">Cargando fondos…</p>
      ) : backgrounds.length > 0 ? (
        <div className="grid grid-cols-4 gap-2 sm:grid-cols-6">
          {backgrounds.map((bg) => {
            const active = selectedUrl === bg.media_url;
            return (
              <div
                key={bg.filename}
                role="button"
                tabIndex={0}
                onClick={() => onSelect(active ? '' : bg.media_url)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' || e.key === ' ') onSelect(active ? '' : bg.media_url);
                }}
                className={`group relative aspect-square overflow-hidden rounded-lg border-2 transition ${
                  active ? 'border-accent ring-2 ring-accent/30' : 'border-borderline hover:border-slate-500'
                }`}
                title={bg.filename}
              >
                <img src={bg.media_url} alt={bg.filename} className="h-full w-full object-cover" />
                <button
                  type="button"
                  onClick={(e) => handleDelete(e, bg.filename, bg.media_url)}
                  aria-label="Eliminar fondo"
                  className="absolute right-1 top-1 hidden rounded bg-black/75 p-0.5 text-slate-200 hover:text-rose-400 group-hover:flex"
                >
                  <Trash2 className="h-3 w-3" />
                </button>
                {bg.source === 'gemini' && (
                  <span className="absolute bottom-1 left-1 rounded bg-cyan-500/85 px-1 font-mono text-[8px] font-bold text-slate-950">
                    AI
                  </span>
                )}
              </div>
            );
          })}
        </div>
      ) : (
        <p className="text-[11px] text-slate-500">Aún no hay fondos guardados. Sube una imagen o genera una con Gemini.</p>
      )}

      {/* Blur & scrim controls when a background is active */}
      {selectedUrl && (
        <div className="grid gap-3 border-t border-borderline pt-2.5 sm:grid-cols-2">
          <div>
            <div className="mb-1 flex justify-between text-[11px] text-slate-400">
              <span>Desenfoque (blur)</span>
              <span className="font-mono text-slate-200">{blur} px</span>
            </div>
            <input
              type="range"
              min="0"
              max="24"
              value={blur}
              onChange={(e) => onBlurChange(Number(e.target.value))}
              className="w-full accent-cyan-400"
            />
          </div>
          <div>
            <div className="mb-1 flex justify-between text-[11px] text-slate-400">
              <span>Oscurecido de contraste</span>
              <span className="font-mono text-slate-200">{Math.round(opacity * 100)}%</span>
            </div>
            <input
              type="range"
              min="0"
              max="90"
              value={Math.round(opacity * 100)}
              onChange={(e) => onOpacityChange(Number(e.target.value) / 100)}
              className="w-full accent-cyan-400"
            />
          </div>
        </div>
      )}
    </div>
  );
}
