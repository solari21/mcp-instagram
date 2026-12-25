import React, { useEffect, useState } from 'react';
import {
  Users,
  Plus,
  CheckCircle2,
  Trash2,
  Save,
  Loader2,
  Folder,
  FileText,
} from 'lucide-react';
import Badge from '../components/Badge.jsx';
import { apiFetch } from '../api.js';

export default function AccountsView({ accounts = [], activeAccount, onRefreshAccounts, onActivateAccount, toast }) {
  const [slug, setSlug] = useState('');
  const [displayName, setDisplayName] = useState('');
  const [handle, setHandle] = useState('');
  const [creating, setCreating] = useState(false);

  // Active account files
  const [voiceContent, setVoiceContent] = useState('');
  const [styleGuide, setStyleGuide] = useState('');
  const [paths, setPaths] = useState({});
  const [filesLoading, setFilesLoading] = useState(false);
  const [savingVoice, setSavingVoice] = useState(false);

  const loadFiles = async (targetSlug) => {
    if (!targetSlug) return;
    setFilesLoading(true);
    try {
      const data = await apiFetch(`/accounts/${encodeURIComponent(targetSlug)}/files`);
      setVoiceContent(data?.voice_md ?? data?.voice ?? '');
      setStyleGuide(data?.style_guide_md ?? data?.style_guide ?? '');
      setPaths(data?.paths || {});
    } catch {
      setVoiceContent('');
      setStyleGuide('');
      setPaths({});
    } finally {
      setFilesLoading(false);
    }
  };

  useEffect(() => {
    if (activeAccount?.slug) {
      loadFiles(activeAccount.slug);
    }
  }, [activeAccount?.slug]);

  const handleCreate = async (e) => {
    e.preventDefault();
    const cleanSlug = slug.trim().toLowerCase().replace(/[^a-z0-9_-]/g, '-');
    if (!cleanSlug) {
      toast?.warning('Slug requerido', 'Usa minúsculas, números o guiones (ej. marca-personal).');
      return;
    }
    setCreating(true);
    try {
      await apiFetch('/accounts', {
        method: 'POST',
        body: {
          slug: cleanSlug,
          display_name: displayName.trim() || cleanSlug,
          handle: handle.trim().replace(/^@/, ''),
        },
      });
      setSlug('');
      setDisplayName('');
      setHandle('');
      toast?.success('Perfil creado', `Cuenta aislada "${cleanSlug}" lista.`);
      await onRefreshAccounts?.();
    } catch (err) {
      toast?.error('Error al crear cuenta', err.message);
    } finally {
      setCreating(false);
    }
  };

  const handleDelete = async (targetSlug) => {
    if (accounts.length <= 1) return;
    try {
      await apiFetch(`/accounts/${encodeURIComponent(targetSlug)}`, { method: 'DELETE' });
      toast?.success('Cuenta eliminada', `Perfil "${targetSlug}" borrado.`);
      await onRefreshAccounts?.();
    } catch (err) {
      toast?.error('Error al eliminar', err.message);
    }
  };

  const handleSaveVoice = async () => {
    if (!activeAccount?.slug) return;
    setSavingVoice(true);
    try {
      await apiFetch(`/accounts/${encodeURIComponent(activeAccount.slug)}/voice`, {
        method: 'PUT',
        body: { content: voiceContent, voice_md: voiceContent },
      });
      toast?.success('voice.md guardado', `Voz de marca actualizada para "${activeAccount.slug}".`);
    } catch (err) {
      toast?.error('Error al guardar voice.md', err.message);
    } finally {
      setSavingVoice(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Create Account Bar */}
      <form onSubmit={handleCreate} className="studio-card grid gap-3 p-4 md:grid-cols-12 md:items-end">
        <div className="md:col-span-2">
          <label className="studio-label">Slug único</label>
          <input type="text" value={slug} onChange={(e) => setSlug(e.target.value)} placeholder="mi-marca" className="studio-input font-mono" />
        </div>
        <div className="md:col-span-4">
          <label className="studio-label">Nombre visible</label>
          <input type="text" value={displayName} onChange={(e) => setDisplayName(e.target.value)} placeholder="Mi Marca Personal" className="studio-input" />
        </div>
        <div className="md:col-span-3">
          <label className="studio-label">Handle IG</label>
          <input type="text" value={handle} onChange={(e) => setHandle(e.target.value)} placeholder="@mimarca" className="studio-input font-mono" />
        </div>
        <div className="md:col-span-3">
          <button type="submit" disabled={creating} className="studio-btn-primary w-full whitespace-nowrap shrink-0">
            {creating ? <Loader2 className="h-4 w-4 animate-spin shrink-0" /> : <Plus className="h-4 w-4 shrink-0" />}
            Crear perfil
          </button>
        </div>
      </form>

      {/* Isolated Accounts Grid */}
      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        {accounts.map((acc) => {
          const isAct = acc.is_active !== undefined ? Boolean(acc.is_active) : Boolean(acc.active || acc.slug === activeAccount?.slug);
          return (
            <article
              key={acc.slug}
              className={`studio-card flex flex-col justify-between gap-4 p-5 transition ${
                isAct ? 'border-cyanBrand/60 shadow-glowCyan' : 'hover:border-slate-600'
              }`}
            >
              <div className="space-y-2">
                <div className="flex items-start justify-between gap-2">
                  <div className="flex items-center gap-2.5">
                    <div className={`flex h-9 w-9 items-center justify-center rounded-lg border ${isAct ? 'border-cyanBrand/40 bg-cyanBrand/15 text-cyanBrand' : 'border-borderline bg-canvas text-slate-400'}`}>
                      <Users className="h-4 w-4" />
                    </div>
                    <div>
                      <h3 className="text-sm font-semibold text-white">{acc.display_name || acc.slug}</h3>
                      <p className="font-mono text-[11px] text-slate-400">
                        {acc.handle ? `@${String(acc.handle).replace(/^@/, '')}` : acc.slug}
                      </p>
                    </div>
                  </div>
                  {isAct && <Badge variant="cyan" icon={CheckCircle2}>ACTIVA</Badge>}
                </div>
                <p className="font-mono text-[11px] text-slate-500">slug: {acc.slug}</p>
              </div>

              <div className="flex items-center gap-2">
                {!isAct && (
                  <button
                    type="button"
                    onClick={() => onActivateAccount?.(acc.slug)}
                    className="studio-btn-secondary flex-1 py-1.5 text-xs"
                  >
                    Activar
                  </button>
                )}
                {accounts.length > 1 && (
                  <button
                    type="button"
                    onClick={() => handleDelete(acc.slug)}
                    className="studio-btn-danger py-1.5 text-xs"
                    title="Eliminar cuenta"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                )}
              </div>
            </article>
          );
        })}
      </section>

      {/* Active Account Voice Editor + Style Guide Preview */}
      {activeAccount && (
        <div className="grid gap-6 xl:grid-cols-12">
          <section className="studio-card space-y-3 p-5 xl:col-span-7">
            <div className="flex items-center justify-between border-b border-borderline pb-3">
              <div className="flex items-center gap-2">
                <FileText className="h-4 w-4 text-emeraldBrand" />
                <h2 className="text-base font-semibold text-white">
                  Editor <span className="font-mono text-cyanBrand">voice.md</span> ({activeAccount.slug})
                </h2>
              </div>
              <button type="button" onClick={handleSaveVoice} disabled={savingVoice || filesLoading} className="studio-btn-primary py-1.5 text-xs">
                {savingVoice ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Save className="h-3.5 w-3.5" />}
                Guardar cambios
              </button>
            </div>
            {filesLoading ? (
              <div className="flex h-64 items-center justify-center text-slate-400">
                <Loader2 className="mr-2 h-5 w-5 animate-spin text-cyanBrand" /> Cargando perfil...
              </div>
            ) : (
              <textarea
                rows={13}
                value={voiceContent}
                onChange={(e) => setVoiceContent(e.target.value)}
                className="studio-input resize-y font-mono text-xs leading-relaxed"
                placeholder="# Voz de marca..."
              />
            )}
          </section>

          <section className="studio-card space-y-4 p-5 xl:col-span-5">
            <div className="flex items-center gap-2 border-b border-borderline pb-3">
              <Folder className="h-4 w-4 text-amberBrand" />
              <h2 className="text-base font-semibold text-white">Rutas Aisladas & <span className="font-mono text-amber-300">style_guide.md</span></h2>
            </div>

            {Object.keys(paths).length > 0 && (
              <div className="space-y-1.5 rounded-xl border border-borderline bg-canvas/70 p-3 font-mono text-[11px]">
                {Object.entries(paths).map(([k, v]) => (
                  <div key={k} className="flex flex-col gap-0.5 border-b border-borderline/40 pb-1.5 last:border-0 last:pb-0">
                    <span className="text-slate-500">{k}</span>
                    <span className="break-all text-slate-200">{String(v)}</span>
                  </div>
                ))}
              </div>
            )}

            <div>
              <p className="studio-label">Vista previa style_guide.md (solo lectura)</p>
              <pre className="max-h-60 overflow-auto whitespace-pre-wrap rounded-xl border border-borderline bg-canvas/70 p-3 font-mono text-[11px] leading-relaxed text-slate-300">
                {styleGuide || 'Sin style_guide.md definido para esta cuenta.'}
              </pre>
            </div>
          </section>
        </div>
      )}
    </div>
  );
}
