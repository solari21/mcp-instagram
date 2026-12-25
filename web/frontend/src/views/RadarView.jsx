import React, { useEffect, useRef, useState } from 'react';
import {
  Radar,
  Plus,
  Trash2,
  RefreshCw,
  Loader2,
  Flame,
  Download,
  ExternalLink,
  Search,
} from 'lucide-react';
import Badge from '../components/Badge.jsx';
import { apiFetch, formatNumber, formatDateTime } from '../api.js';

export default function RadarView({ onStartJob, jobs = [], toast }) {
  const [accounts, setAccounts] = useState([]);
  const [outliers, setOutliers] = useState([]);
  const [loading, setLoading] = useState(false);

  const [handle, setHandle] = useState('');
  const [category, setCategory] = useState('marketing');
  const [notes, setNotes] = useState('');
  const [adding, setAdding] = useState(false);
  const [scanningHandle, setScanningHandle] = useState(null);
  const [downloadingUrl, setDownloadingUrl] = useState(null);
  const processedRadarJobs = useRef(new Set());

  const activeScanJob = jobs.find(
    (j) =>
      String(j.kind || j.type || '').toLowerCase().includes('radar') &&
      !['completed', 'done', 'success', 'succeeded', 'failed', 'error', 'cancelled'].includes(String(j.status || '').toLowerCase()),
  );

  // Auto-refresh radar ONCE per completed scan job
  useEffect(() => {
    let shouldReload = false;
    jobs.forEach((j) => {
      if (
        String(j.kind || j.type || '').toLowerCase().includes('radar') &&
        ['completed', 'done', 'success', 'succeeded'].includes(String(j.status || '').toLowerCase()) &&
        j.id &&
        !processedRadarJobs.current.has(j.id)
      ) {
        processedRadarJobs.current.add(j.id);
        shouldReload = true;
      }
    });
    if (shouldReload) loadRadar();
  }, [jobs]);

  const loadRadar = async () => {
    setLoading(true);
    try {
      const data = await apiFetch('/radar');
      const accs = Array.isArray(data) ? data : data?.accounts || data?.items || [];
      setAccounts(accs);
      const top = data?.outliers || data?.top_outliers || [];
      if (Array.isArray(top) && top.length > 0) {
        setOutliers(top);
      } else {
        // Aggregate outliers embedded inside accounts (supporting acc.last_scan.top_outliers)
        const aggregated = [];
        accs.forEach((a) => {
          const list = a.last_scan?.top_outliers || a.outliers || a.top_outliers || [];
          list.forEach((o) => aggregated.push({ ...o, handle: o.handle || a.handle }));
        });
        aggregated.sort(
          (a, b) =>
            Number(b.multiplo_outlier ?? b.multiple ?? b.outlier_multiple ?? 0) -
            Number(a.multiplo_outlier ?? a.multiple ?? a.outlier_multiple ?? 0),
        );
        setOutliers(aggregated);
      }
    } catch (err) {
      toast?.error('Error al cargar Radar', err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadRadar();
  }, []);

  const handleAdd = async (e) => {
    e.preventDefault();
    const clean = handle.trim().replace(/^@/, '');
    if (!clean) {
      toast?.warning('Handle requerido', 'Introduce un usuario de Instagram sin espacios.');
      return;
    }
    setAdding(true);
    try {
      await apiFetch('/radar', {
        method: 'POST',
        body: { handle: clean, category: category.trim(), notes: notes.trim() },
      });
      setHandle('');
      setNotes('');
      toast?.success('Cuenta añadida al Radar', `@${clean} registrada correctamente.`);
      loadRadar();
    } catch (err) {
      toast?.error('No se pudo añadir', err.message);
    } finally {
      setAdding(false);
    }
  };

  const handleRemove = async (targetHandle) => {
    const clean = String(targetHandle || '').replace(/^@/, '');
    try {
      await apiFetch(`/radar/${encodeURIComponent(clean)}`, { method: 'DELETE' });
      toast?.success('Eliminada del Radar', `@${clean} fue quitada de la lista.`);
      loadRadar();
    } catch (err) {
      toast?.error('Error al eliminar', err.message);
    }
  };

  const handleScan = async (targetHandle = null) => {
    const clean = targetHandle ? String(targetHandle).replace(/^@/, '') : null;
    setScanningHandle(clean || '__ALL__');
    try {
      const res = await apiFetch('/radar/scan', {
        method: 'POST',
        body: clean ? { handle: clean } : {},
      });
      if (res?.job_id) {
        onStartJob?.(res.job_id, {
          title: clean ? `Escaneo Radar @${clean}` : 'Escaneo Radar completo',
          type: 'radar_scan',
          stage: 'Obscura Stealth escaneando reels...',
        });
        toast?.info('Escaneo iniciado', 'Sigue el progreso SSE en tiempo real.');
      } else {
        toast?.success('Escaneo completado', 'Métricas y outliers actualizados.');
        loadRadar();
      }
    } catch (err) {
      toast?.error('Error al escanear', err.message);
    } finally {
      setScanningHandle(null);
    }
  };

  const handleDownloadOutlier = async (url) => {
    if (!url) return;
    setDownloadingUrl(url);
    try {
      const res = await apiFetch('/video/download-reference', {
        method: 'POST',
        body: { url, use_session_cookies: true },
      });
      if (res?.job_id) {
        onStartJob?.(res.job_id, {
          title: 'Descarga Outlier (yt-dlp)',
          type: 'download_reference',
          stage: 'Descargando referencia viral...',
        });
        toast?.info('Descargando referencia', 'El vídeo se guardará en style_reference/.');
      } else {
        toast?.success('Referencia descargada', res?.output_path || 'Guardada en style_reference/.');
      }
    } catch (err) {
      toast?.error('Error al descargar', err.message);
    } finally {
      setDownloadingUrl(null);
    }
  };

  return (
    <div className="space-y-6">
      {/* Add Account Form */}
      <form onSubmit={handleAdd} className="studio-card grid gap-3 p-4 md:grid-cols-12 md:items-end">
        <div className="md:col-span-3">
          <label className="studio-label">Cuenta referente</label>
          <input
            type="text"
            value={handle}
            onChange={(e) => setHandle(e.target.value)}
            placeholder="@creador"
            className="studio-input font-mono"
          />
        </div>
        <div className="md:col-span-2">
          <label className="studio-label">Categoría</label>
          <input
            type="text"
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            placeholder="IA, diseño..."
            className="studio-input"
          />
        </div>
        <div className="md:col-span-4">
          <label className="studio-label">Notas</label>
          <input
            type="text"
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
            placeholder="Qué formato o gancho estudiar"
            className="studio-input"
          />
        </div>
        <div className="flex gap-2 md:col-span-3">
          <button type="submit" disabled={adding} className="studio-btn-primary flex-1">
            {adding ? <Loader2 className="h-4 w-4 animate-spin" /> : <Plus className="h-4 w-4" />}
            Añadir
          </button>
          <button
            type="button"
            onClick={() => handleScan(null)}
            disabled={scanningHandle !== null}
            className="studio-btn-secondary"
            title="Escanear todas las cuentas"
          >
            {scanningHandle === '__ALL__' ? <Loader2 className="h-4 w-4 animate-spin" /> : <Search className="h-4 w-4" />}
          </button>
        </div>
      </form>

      {activeScanJob && (
        <div className="rounded-xl border border-coralBrand/40 bg-coralBrand/10 p-3.5">
          <div className="mb-1.5 flex items-center justify-between text-xs font-semibold text-orange-200">
            <span className="flex items-center gap-2">
              <Loader2 className="h-3.5 w-3.5 animate-spin" />
              {activeScanJob.stage || 'Escaneando cuentas con Obscura Stealth...'}
            </span>
            <span className="font-mono">{Math.round(Number(activeScanJob.progress || 15))}%</span>
          </div>
          <div className="h-1.5 overflow-hidden rounded-full bg-canvas">
            <div className="h-full bg-coralBrand transition-all duration-300" style={{ width: `${Math.max(8, Number(activeScanJob.progress || 15))}%` }} />
          </div>
        </div>
      )}

      {/* Tracked Accounts Table */}
      <section className="studio-card overflow-hidden">
        <div className="flex items-center justify-between border-b border-borderline px-5 py-4">
          <div className="flex items-center gap-2.5">
            <Radar className="h-5 w-5 text-coralBrand" />
            <div>
              <h2 className="text-base font-semibold text-white">Cuentas Vigiladas ({accounts.length})</h2>
              <p className="text-xs text-slate-400">Mediana histórica y detección automática de <span className="text-amber-300">HIT &gt;2.5×</span></p>
            </div>
          </div>
          <button type="button" onClick={loadRadar} disabled={loading} className="studio-btn-ghost text-xs">
            <RefreshCw className={`h-3.5 w-3.5 ${loading ? 'animate-spin' : ''}`} />
            Refrescar
          </button>
        </div>

        {accounts.length === 0 ? (
          <div className="px-6 py-12 text-center">
            <Radar className="mx-auto mb-2 h-8 w-8 text-slate-600" />
            <p className="text-sm text-slate-300">No hay referentes en tu Radar todavía.</p>
            <p className="mt-1 text-xs text-slate-500">Añade un <span className="font-mono">@handle</span> arriba para empezar a detectar outliers.</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-borderline bg-canvas/50 text-[11px] uppercase tracking-wider text-slate-400">
                <tr>
                  <th className="px-5 py-3">Cuenta</th>
                  <th className="px-4 py-3">Categoría</th>
                  <th className="px-4 py-3 text-right">Mediana views</th>
                  <th className="px-4 py-3 text-center">Outliers</th>
                  <th className="px-4 py-3">Último escaneo</th>
                  <th className="px-5 py-3 text-right">Acciones</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-borderline/70">
                {accounts.map((acc) => {
                  const h = String(acc.handle || '').replace(/^@/, '');
                  const scan = acc.last_scan || {};
                  const outlierCount = Number(scan.outliers_count ?? acc.outliers_count ?? (Array.isArray(acc.outliers) ? acc.outliers.length : 0));
                  const topOut = Array.isArray(scan.top_outliers) ? scan.top_outliers : [];
                  const maxMultiple = Number(
                    acc.max_multiple ??
                      (topOut.length ? Math.max(...topOut.map((x) => Number(x.multiplo_outlier ?? x.multiple ?? 0))) : 0),
                  );
                  const hasHit = outlierCount > 0 || maxMultiple >= 2.5;
                  return (
                    <tr key={h} className="transition hover:bg-elevated/40">
                      <td className="px-5 py-3.5">
                        <div className="flex items-center gap-2">
                          <span className="font-mono font-semibold text-white">@{h}</span>
                          {hasHit && (
                            <Badge variant="amber" icon={Flame} mono>
                              HIT {maxMultiple >= 2.5 ? `${maxMultiple.toFixed(1)}×` : '>2.5×'}
                            </Badge>
                          )}
                        </div>
                        {acc.notes && <p className="mt-0.5 text-xs text-slate-400">{acc.notes}</p>}
                      </td>
                      <td className="px-4 py-3.5">
                        <Badge variant="slate">{acc.category || 'general'}</Badge>
                      </td>
                      <td className="px-4 py-3.5 text-right font-mono text-slate-200">
                        {formatNumber(scan.median_views ?? acc.median_views ?? acc.last_median_views)}
                      </td>
                      <td className="px-4 py-3.5 text-center font-mono">
                        <span className={outlierCount > 0 ? 'font-bold text-amber-300' : 'text-slate-500'}>
                          {outlierCount}
                        </span>
                      </td>
                      <td className="px-4 py-3.5 text-xs text-slate-400">
                        {formatDateTime(scan.scanned_at || acc.last_scan_at || acc.last_scanned)}
                      </td>
                      <td className="px-5 py-3.5">
                        <div className="flex items-center justify-end gap-2">
                          <button
                            type="button"
                            onClick={() => handleScan(h)}
                            disabled={scanningHandle === h}
                            className="studio-btn-secondary px-2.5 py-1 text-xs"
                          >
                            {scanningHandle === h ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Radar className="h-3.5 w-3.5 text-coralBrand" />}
                            Escanear en vivo
                          </button>
                          <button
                            type="button"
                            onClick={() => handleRemove(h)}
                            className="studio-btn-danger px-2.5 py-1 text-xs"
                            title="Eliminar del radar"
                          >
                            <Trash2 className="h-3.5 w-3.5" />
                          </button>
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {/* Top Outliers List */}
      <section className="studio-card p-5">
        <div className="mb-4 flex items-center gap-2.5">
          <Flame className="h-5 w-5 text-amberBrand" />
          <h2 className="text-base font-semibold text-white">Top Outliers Detectados ({outliers.length})</h2>
        </div>

        {outliers.length === 0 ? (
          <p className="rounded-xl border border-dashed border-borderline py-8 text-center text-xs text-slate-500">
            Ejecuta <span className="text-coralBrand">Escanear en vivo</span> sobre un referente para poblar los vídeos con múltiplo &gt;2.5×.
          </p>
        ) : (
          <div className="grid gap-3 md:grid-cols-2">
            {outliers.slice(0, 12).map((o, idx) => {
              const mult = Number(o.multiplo_outlier ?? o.multiple ?? o.outlier_multiple ?? 0);
              const url = o.url || o.reel_url || '';
              return (
                <article
                  key={o.id || url || idx}
                  className="flex flex-col justify-between gap-3 rounded-xl border border-borderline bg-canvas/70 p-4 transition hover:border-amberBrand/40"
                >
                  <div className="space-y-1.5">
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-mono text-xs text-cyanBrand">@{String(o.handle || 'creator').replace(/^@/, '')}</span>
                      <Badge variant={mult >= 2.5 ? 'amber' : 'slate'} icon={Flame} mono>
                        {mult ? `${mult.toFixed(2)}×` : 'OUTLIER'}
                      </Badge>
                    </div>
                    <p className="line-clamp-2 text-sm text-slate-100">
                      {o.caption || o.hook || o.title || 'Reel viral detectado'}
                    </p>
                    <p className="font-mono text-[11px] text-slate-400">
                      {formatNumber(o.views)} views
                      {o.likes ? ` · ${formatNumber(o.likes)} likes` : ''}
                    </p>
                  </div>

                  <div className="flex items-center gap-2">
                    {url && (
                      <>
                        <button
                          type="button"
                          onClick={() => handleDownloadOutlier(url)}
                          disabled={downloadingUrl === url}
                          className="studio-btn-secondary flex-1 py-1.5 text-xs"
                        >
                          {downloadingUrl === url ? (
                            <Loader2 className="h-3.5 w-3.5 animate-spin" />
                          ) : (
                            <Download className="h-3.5 w-3.5 text-cyanBrand" />
                          )}
                          Descargar referencia
                        </button>
                        <a
                          href={url}
                          target="_blank"
                          rel="noreferrer"
                          className="studio-btn-ghost border border-borderline py-1.5 text-xs"
                          title="Abrir en Instagram"
                        >
                          <ExternalLink className="h-3.5 w-3.5" />
                        </a>
                      </>
                    )}
                  </div>
                </article>
              );
            })}
          </div>
        )}
      </section>
    </div>
  );
}
