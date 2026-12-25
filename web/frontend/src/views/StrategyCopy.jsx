import React, { useState } from 'react';
import {
  Sparkles,
  Zap,
  ShieldCheck,
  Wand2,
  Copy,
  Check,
  CalendarDays,
  Clock,
  Hash,
  Loader2,
  AlertTriangle,
  CheckCircle2,
  XCircle,
} from 'lucide-react';
import Badge from '../components/Badge.jsx';
import { apiFetch, copyText } from '../api.js';

const HOOK_METRIC_LABELS = {
  duracion_3s: 'Duración 3s',
  especificidad: 'Especificidad',
  apuesta_conflicto: 'Apuesta / Conflicto',
  carga_frontal: 'Carga frontal',
  audiencia_direccion: 'Audiencia / Dirección',
  curiosidad: 'Curiosidad',
  claridad: 'Claridad',
  urgencia: 'Urgencia',
  contraste: 'Contraste',
  emocion: 'Emoción',
};

const AI_METRIC_LABELS = {
  variacion_frases_burstiness: 'Variación de frases',
  especificidad_concrecion: 'Especificidad y concreción',
  densidad_cliches_slop: 'Densidad de clichés',
  huella_tipografica: 'Huella tipográfica',
  voz_y_pronombres: 'Voz y pronombres',
};

function formatMetricLabel(key, map) {
  if (map[key]) return map[key];
  return String(key || '').replace(/_/g, ' ');
}

function ScoreGauge({ score = 0, label = 'SCORE' }) {
  const safe = Math.max(0, Math.min(100, Number(score) || 0));
  const r = 42;
  const circ = 2 * Math.PI * r;
  const offset = circ - (safe / 100) * circ;
  const color = safe >= 80 ? '#10B981' : safe >= 55 ? '#F59E0B' : '#F43F5E';

  return (
    <div className="relative flex h-28 w-28 shrink-0 items-center justify-center">
      <svg className="h-full w-full -rotate-90" viewBox="0 0 100 100">
        <circle cx="50" cy="50" r={r} fill="none" stroke="#182135" strokeWidth="9" />
        <circle
          cx="50"
          cy="50"
          r={r}
          fill="none"
          stroke={color}
          strokeWidth="9"
          strokeLinecap="round"
          strokeDasharray={circ}
          strokeDashoffset={offset}
          className="transition-all duration-500"
        />
      </svg>
      <div className="absolute flex flex-col items-center">
        <span className="font-mono text-2xl font-bold text-white">{Math.round(safe)}</span>
        <span className="font-mono text-[9px] uppercase tracking-widest text-slate-400">{label}</span>
      </div>
    </div>
  );
}

export default function StrategyCopy({ toast }) {
  const [tab, setTab] = useState('hooks');

  // Hook scorer
  const [hookText, setHookText] = useState('Perdí 42% de alcance en 14 días por cometer este único error en el segundo 1.');
  const [hookRes, setHookRes] = useState(null);
  const [hookLoading, setHookLoading] = useState(false);

  // Humanizer & AI detector
  const [copyInput, setCopyInput] = useState(
    'En el vertiginoso mundo de hoy, es fundamental desbloquear el verdadero potencial de tu marca personal — sin duda alguna, este método revolucionario cambiará las reglas del juego.',
  );
  const [humanRes, setHumanRes] = useState(null);
  const [aiRes, setAiRes] = useState(null);
  const [humanLoading, setHumanLoading] = useState(false);
  const [copiedKey, setCopiedKey] = useState('');

  // Feed Linter
  const [caption, setCaption] = useState(
    'El 80% corta el vídeo antes del segundo 3 por abrir saludando.\n\nCambia tu primera línea a una cifra concreta y verás subir el tiempo medio.\n\nComenta GUÍA si quieres la plantilla.\n\n#marketingdigital #reels #creaciondecontenido #estrategiadigital',
  );
  const [keywords, setKeywords] = useState('retención, reels, plantilla');
  const [lintRes, setLintRes] = useState(null);
  const [lintLoading, setLintLoading] = useState(false);

  // Week Planner & Beat Sheet
  const [niche, setNiche] = useState('Guía práctica de IA y Reels');
  const [goal, setGoal] = useState('Creadores y marcas personales');
  const [topicsInput, setTopicsInput] = useState('ganchos virales, retención, edición rápida');
  const [weekRes, setWeekRes] = useState(null);
  const [weekLoading, setWeekLoading] = useState(false);

  const [beatScript, setBeatScript] = useState(
    'Perdí 3000€ en campañas antes de entender esto.\nNadie lee tu copy si tu primera frase es un saludo.\nUsa una cifra, un contraste y un corte cada 2 segundos.\nAsí duplicamos la retención en 14 días.\nComenta GUÍA y te envío la plantilla.',
  );
  const [targetSeconds, setTargetSeconds] = useState(30);
  const [beatRes, setBeatRes] = useState(null);
  const [beatLoading, setBeatLoading] = useState(false);

  const handleCopy = async (text, key) => {
    const ok = await copyText(text);
    if (ok) {
      setCopiedKey(key);
      toast?.success('Copiado', 'Texto copiado al portapapeles.');
      setTimeout(() => setCopiedKey(''), 1800);
    }
  };

  const runHookScore = async () => {
    setHookLoading(true);
    try {
      const data = await apiFetch('/strategy/hook-score', { method: 'POST', body: { hook: hookText } });
      setHookRes(data);
    } catch (err) {
      toast?.error('Error al puntuar gancho', err.message);
    } finally {
      setHookLoading(false);
    }
  };

  const runHumanizeAndDetect = async () => {
    setHumanLoading(true);
    try {
      const [h, d] = await Promise.all([
        apiFetch('/strategy/humanize', { method: 'POST', body: { text: copyInput } }),
        apiFetch('/strategy/detect-ai', { method: 'POST', body: { text: copyInput } }),
      ]);
      setHumanRes(h);
      setAiRes(d);
    } catch (err) {
      toast?.error('Error en análisis anti-IA', err.message);
    } finally {
      setHumanLoading(false);
    }
  };

  const runDetectOnly = async (textToCheck) => {
    setHumanLoading(true);
    try {
      const d = await apiFetch('/strategy/detect-ai', { method: 'POST', body: { text: textToCheck } });
      setAiRes(d);
    } catch (err) {
      toast?.error('Error en detector IA', err.message);
    } finally {
      setHumanLoading(false);
    }
  };

  const runLint = async () => {
    setLintLoading(true);
    try {
      const kws = keywords.split(',').map((k) => k.trim()).filter(Boolean);
      const data = await apiFetch('/strategy/caption-lint', {
        method: 'POST',
        body: { caption, target_keywords: kws },
      });
      setLintRes(data);
    } catch (err) {
      toast?.error('Error al auditar caption', err.message);
    } finally {
      setLintLoading(false);
    }
  };

  const runPlanWeek = async () => {
    setWeekLoading(true);
    try {
      const coreTopics = topicsInput.split(',').map((t) => t.trim()).filter(Boolean);
      const data = await apiFetch('/strategy/plan-week', {
        method: 'POST',
        body: {
          offer: niche.trim(),
          target_audience: goal.trim(),
          core_topics: coreTopics,
          weekly_event: '',
        },
      });
      setWeekRes(data);
    } catch (err) {
      toast?.error('Error al generar plan', err.message);
    } finally {
      setWeekLoading(false);
    }
  };

  const runBeats = async () => {
    setBeatLoading(true);
    try {
      const data = await apiFetch('/strategy/beats-sheet', {
        method: 'POST',
        body: { script_text: beatScript, target_seconds: Number(targetSeconds) || 30, wpm: 165 },
      });
      setBeatRes(data);
    } catch (err) {
      toast?.error('Error al calcular Beat Sheet', err.message);
    } finally {
      setBeatLoading(false);
    }
  };

  // Live Feed preview calculations
  const cleanedCaption = caption.trim();
  const isTruncated = cleanedCaption.length > 125;
  const visibleFeedSnippet = isTruncated ? cleanedCaption.slice(0, 125) : cleanedCaption;
  const liveHashtags = caption.match(/(?:^|\s)(#[A-Za-z0-9_Á-ú]+)/g)?.map((s) => s.trim()) || [];
  const hashtagCount = liveHashtags.length;
  const hashtagOverLimit = hashtagCount > 5;

  const hookScore = hookRes?.nota_final ?? hookRes?.score ?? hookRes?.overall_score ?? null;
  const hookBreakdown = hookRes?.desglose || hookRes?.breakdown || {};
  const hookFormula = hookRes?.formula_identificada || hookRes?.formula || null;

  const aiScore = aiRes?.puntuacion_humana ?? aiRes?.score ?? null;
  const aiBreakdown = aiRes?.desglose || aiRes?.breakdown || {};

  return (
    <div className="space-y-6">
      {/* Sub-navigation Tabs */}
      <div className="inline-flex flex-wrap rounded-xl border border-borderline bg-surface p-1">
        {[
          { id: 'hooks', label: 'Ganchos & Anti-IA', icon: Zap, tone: 'text-emeraldBrand' },
          { id: 'linter', label: 'Feed Linter (125 car / 5 #)', icon: Hash, tone: 'text-cyanBrand' },
          { id: 'planner', label: 'Plan Semanal & Beat Sheet', icon: CalendarDays, tone: 'text-amberBrand' },
        ].map((t) => {
          const Icon = t.icon;
          const active = tab === t.id;
          return (
            <button
              key={t.id}
              type="button"
              onClick={() => setTab(t.id)}
              className={`flex items-center gap-2 rounded-lg px-4 py-2 text-sm font-medium transition ${
                active ? `bg-elevated ${t.tone} shadow-sm` : 'text-slate-400 hover:text-white'
              }`}
            >
              <Icon className="h-4 w-4" />
              {t.label}
            </button>
          );
        })}
      </div>

      {/* TAB 1: HOOKS & ANTI-IA */}
      {tab === 'hooks' && (
        <div className="grid gap-6 xl:grid-cols-2">
          {/* Hook Scorer */}
          <section className="studio-card space-y-4 p-5">
            <div className="flex items-center justify-between border-b border-borderline pb-3">
              <div className="flex items-center gap-2">
                <Zap className="h-5 w-5 text-amberBrand" />
                <h2 className="text-base font-semibold text-white">Evaluador de Ganchos (26 Fórmulas)</h2>
              </div>
              <Badge variant="amber" mono>0–100 pts</Badge>
            </div>

            <textarea
              rows={3}
              value={hookText}
              onChange={(e) => setHookText(e.target.value)}
              placeholder="Escribe la primera frase hablada o titular de tu Reel..."
              className="studio-input resize-none"
            />
            <button type="button" onClick={runHookScore} disabled={hookLoading} className="studio-btn-primary w-full">
              {hookLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
              Evaluar gancho
            </button>

            {hookRes && (
              <div className="space-y-4 rounded-xl border border-borderline bg-canvas/70 p-4">
                <div className="flex flex-col items-center gap-4 sm:flex-row">
                  <ScoreGauge score={hookScore} label="/100" />
                  <div className="min-w-0 flex-1 space-y-2 text-center sm:text-left">
                    <div className="flex flex-wrap items-center justify-center gap-2 sm:justify-start">
                      <Badge variant={hookScore >= 80 ? 'emerald' : hookScore >= 55 ? 'amber' : 'rose'}>
                        {hookRes.veredicto || hookRes.verdict || 'EVALUADO'}
                      </Badge>
                      {hookFormula?.name && (
                        <Badge variant="cyan" mono>{hookFormula.name}</Badge>
                      )}
                    </div>
                    {hookFormula?.template && (
                      <p className="text-xs text-slate-300">
                        <span className="text-slate-500">Fórmula:</span> {hookFormula.template}
                      </p>
                    )}
                    {Array.isArray(hookRes.dealbreakers) && hookRes.dealbreakers.length > 0 && (
                      <div className="rounded-lg border border-roseBrand/30 bg-roseBrand/10 p-2 text-xs text-rose-200">
                        {hookRes.dealbreakers.map((d, i) => (
                          <p key={i}>• {d}</p>
                        ))}
                      </div>
                    )}
                  </div>
                </div>

                {/* Breakdown bars */}
                <div className="space-y-2.5 border-t border-borderline pt-3">
                  {Object.entries(hookBreakdown).map(([k, v]) => {
                    const sc = Number(v?.score ?? v?.puntos ?? v ?? 0);
                    const detail = v?.detalle || v?.detail || '';
                    return (
                      <div key={k}>
                        <div className="mb-1 flex items-center justify-between text-xs">
                          <span className="text-slate-300">{formatMetricLabel(k, HOOK_METRIC_LABELS)}</span>
                          <span className="font-mono text-slate-200">{Math.round(sc)}</span>
                        </div>
                        <div className="h-1.5 overflow-hidden rounded-full bg-elevated">
                          <div
                            className={`h-full rounded-full ${
                              sc >= 80 ? 'bg-emeraldBrand' : sc >= 55 ? 'bg-amberBrand' : 'bg-roseBrand'
                            }`}
                            style={{ width: `${Math.max(4, Math.min(100, sc))}%` }}
                          />
                        </div>
                        {detail && <p className="mt-0.5 text-[11px] text-slate-500">{detail}</p>}
                      </div>
                    );
                  })}
                </div>
              </div>
            )}
          </section>

          {/* Humanizer & 5-Check AI Detector */}
          <section className="studio-card space-y-4 p-5">
            <div className="flex items-center justify-between border-b border-borderline pb-3">
              <div className="flex items-center gap-2">
                <Wand2 className="h-5 w-5 text-emeraldBrand" />
                <h2 className="text-base font-semibold text-white">Humanizador & Detector IA (5 Pruebas)</h2>
              </div>
              <Badge variant="emerald" mono>ES / EN</Badge>
            </div>

            <textarea
              rows={4}
              value={copyInput}
              onChange={(e) => setCopyInput(e.target.value)}
              className="studio-input resize-y"
              placeholder="Pega tu guion o caption para limpiar clichés de IA..."
            />

            <div className="grid gap-2.5 sm:grid-cols-2">
              <button type="button" onClick={runHumanizeAndDetect} disabled={humanLoading} className="studio-btn-primary">
                {humanLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Wand2 className="h-4 w-4" />}
                Humanizar + Detectar IA
              </button>
              <button
                type="button"
                onClick={() => runDetectOnly(humanRes?.texto_limpio || copyInput)}
                disabled={humanLoading}
                className="studio-btn-secondary"
              >
                <ShieldCheck className="h-4 w-4 text-emeraldBrand" />
                Auditar texto limpio
              </button>
            </div>

            {humanRes && (
              <div className="space-y-2.5 rounded-xl border border-emeraldBrand/30 bg-emeraldBrand/5 p-3.5">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold text-emerald-300">
                    Resultado humanizado ({humanRes.total_cambios ?? humanRes.cambios_aplicados?.length ?? 0} cambios)
                  </span>
                  <button
                    type="button"
                    onClick={() => handleCopy(humanRes.texto_limpio || '', 'human')}
                    className="studio-btn-ghost px-2 py-1 text-xs text-emerald-200"
                  >
                    {copiedKey === 'human' ? <Check className="h-3.5 w-3.5" /> : <Copy className="h-3.5 w-3.5" />}
                    Copiar
                  </button>
                </div>
                <p className="rounded-lg border border-borderline bg-canvas/80 p-3 text-xs leading-relaxed text-slate-100">
                  {humanRes.texto_limpio || humanRes.cleaned_text}
                </p>
              </div>
            )}

            {aiRes && (
              <div className="space-y-3 rounded-xl border border-borderline bg-canvas/70 p-4">
                <div className="flex items-center gap-4">
                  <ScoreGauge score={aiScore} label="HUMANO" />
                  <div className="space-y-1.5">
                    <Badge variant={aiScore >= 70 ? 'emerald' : 'rose'}>
                      {aiRes.estado || aiRes.status || 'AUDITADO'}
                    </Badge>
                    <p className="text-xs text-slate-400">
                      {aiRes.total_palabras || 0} palabras · {aiRes.total_frases || 0} frases
                    </p>
                  </div>
                </div>
                <div className="grid gap-2 sm:grid-cols-2">
                  {Object.entries(aiBreakdown).map(([k, v]) => {
                    const pts = Number(v?.puntos ?? v?.score ?? 0);
                    return (
                      <div key={k} className="rounded-lg border border-borderline bg-surface/80 p-2.5">
                        <div className="flex items-center justify-between text-[11px]">
                          <span className="truncate text-slate-300">{formatMetricLabel(k, AI_METRIC_LABELS)}</span>
                          <span className={`font-mono font-bold ${pts >= 70 ? 'text-emerald-300' : pts >= 50 ? 'text-amber-300' : 'text-rose-300'}`}>
                            {Math.round(pts)}
                          </span>
                        </div>
                        <p className="mt-0.5 text-[10px] text-slate-500">{v?.detalle || ''}</p>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}
          </section>
        </div>
      )}

      {/* TAB 2: FEED LINTER */}
      {tab === 'linter' && (
        <div className="grid gap-6 xl:grid-cols-12">
          <section className="studio-card space-y-4 p-5 xl:col-span-7">
            <div className="flex items-center justify-between border-b border-borderline pb-3">
              <div className="flex items-center gap-2">
                <Hash className="h-5 w-5 text-cyanBrand" />
                <h2 className="text-base font-semibold text-white">Editor & Auditor de Caption</h2>
              </div>
              <div className="flex items-center gap-2">
                <Badge variant={hashtagOverLimit ? 'rose' : 'emerald'} mono>
                  {hashtagCount} / 5 #
                </Badge>
                <Badge variant={cleanedCaption.length > 2200 ? 'rose' : 'slate'} mono>
                  {cleanedCaption.length} / 2200
                </Badge>
              </div>
            </div>

            <textarea
              rows={8}
              value={caption}
              onChange={(e) => setCaption(e.target.value)}
              className="studio-input resize-y leading-relaxed"
              placeholder="Escribe tu caption para Instagram..."
            />

            <div>
              <label className="studio-label">Palabras clave SEO (separadas por coma)</label>
              <input
                type="text"
                value={keywords}
                onChange={(e) => setKeywords(e.target.value)}
                className="studio-input"
                placeholder="marketing, ia, productividad"
              />
            </div>

            <div className="flex flex-wrap gap-2">
              {liveHashtags.map((tag, i) => (
                <Badge key={`${tag}-${i}`} variant={i < 5 ? 'emerald' : 'rose'} mono>
                  {tag}
                </Badge>
              ))}
            </div>

            <button type="button" onClick={runLint} disabled={lintLoading} className="studio-btn-primary w-full">
              {lintLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : <ShieldCheck className="h-4 w-4" />}
              Auditar Caption en el Backend
            </button>

            {Array.isArray(lintRes?.comprobaciones) && (
              <div className="space-y-2 rounded-xl border border-borderline bg-canvas/70 p-4">
                {lintRes.comprobaciones.map((c, i) => {
                  const Icon = c.status === 'PASS' ? CheckCircle2 : c.status === 'WARN' ? AlertTriangle : XCircle;
                  const tone = c.status === 'PASS' ? 'text-emerald-300' : c.status === 'WARN' ? 'text-amber-300' : 'text-rose-300';
                  return (
                    <div key={i} className="flex items-start gap-2.5 text-xs">
                      <Icon className={`mt-0.5 h-4 w-4 shrink-0 ${tone}`} />
                      <div>
                        <span className="font-mono font-semibold text-slate-200">{c.item}: </span>
                        <span className="text-slate-300">{c.msg}</span>
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </section>

          {/* Realistic Instagram Mobile Feed Preview Box */}
          <section className="studio-card flex flex-col items-center justify-start gap-4 p-5 xl:col-span-5">
            <div className="flex w-full items-center justify-between border-b border-borderline pb-3">
              <h2 className="text-sm font-semibold text-white">Vista Previa Móvil Instagram</h2>
              <Badge variant={isTruncated ? 'amber' : 'emerald'} mono>Corte 125 car</Badge>
            </div>

            <div className="w-full max-w-[330px] overflow-hidden rounded-[26px] border-2 border-slate-700/80 bg-[#000000] shadow-2xl">
              {/* Mock Phone Header */}
              <div className="flex items-center gap-2.5 px-3.5 py-2.5">
                <div className="h-7 w-7 rounded-full bg-gradient-to-tr from-amberBrand via-roseBrand to-cyanBrand p-[1.5px]">
                  <div className="h-full w-full rounded-full bg-[#0B0F1A]" />
                </div>
                <div>
                  <p className="text-xs font-semibold text-white">tu_cuenta</p>
                  <p className="text-[10px] text-slate-400">Audio original</p>
                </div>
              </div>

              {/* Mock Image Frame */}
              <div className="bg-editorial-grid flex aspect-[4/3] items-center justify-center border-y border-slate-800 bg-[#0B0F1A]">
                <span className="rounded-full border border-cyanBrand/30 bg-cyanBrand/10 px-3 py-1 font-mono text-[10px] text-cyanBrand">
                  POST / REEL PREVIEW
                </span>
              </div>

              {/* Caption Box cutting at 125 chars */}
              <div className="space-y-2 p-3.5 text-[12.5px] leading-snug text-slate-100">
                <p className="whitespace-pre-line break-words">
                  <span className="mr-1.5 font-semibold text-white">tu_cuenta</span>
                  <span>{visibleFeedSnippet}</span>
                  {isTruncated && <span className="ml-1 font-medium text-slate-400">...más</span>}
                </p>
                <div className="flex items-center justify-between border-t border-slate-800 pt-2 text-[10px] text-slate-500">
                  <span>{cleanedCaption.length} caracteres totales</span>
                  <span className={hashtagOverLimit ? 'font-bold text-rose-400' : 'text-emerald-400'}>
                    {hashtagCount}/5 hashtags
                  </span>
                </div>
              </div>
            </div>
          </section>
        </div>
      )}

      {/* TAB 3: WEEK PLANNER & BEAT SHEET */}
      {tab === 'planner' && (
        <div className="grid gap-6 xl:grid-cols-2">
          {/* Week Planner */}
          <section className="studio-card space-y-4 p-5">
            <div className="flex items-center gap-2 border-b border-borderline pb-3">
              <CalendarDays className="h-5 w-5 text-amberBrand" />
              <h2 className="text-base font-semibold text-white">Plan Semanal de Contenido</h2>
            </div>
            <div className="grid gap-3 sm:grid-cols-2">
              <div>
                <label className="studio-label">Oferta central</label>
                <input type="text" value={niche} onChange={(e) => setNiche(e.target.value)} className="studio-input" />
              </div>
              <div>
                <label className="studio-label">Audiencia objetivo</label>
                <input type="text" value={goal} onChange={(e) => setGoal(e.target.value)} className="studio-input" />
              </div>
            </div>
            <div>
              <label className="studio-label">Temas pilar (separados por coma)</label>
              <input type="text" value={topicsInput} onChange={(e) => setTopicsInput(e.target.value)} className="studio-input" />
            </div>
            <button type="button" onClick={runPlanWeek} disabled={weekLoading} className="studio-btn-primary w-full">
              {weekLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : <CalendarDays className="h-4 w-4" />}
              Generar calendario semanal
            </button>

            {weekRes && (
              <div className="max-h-96 space-y-2.5 overflow-y-auto rounded-xl border border-borderline bg-canvas/70 p-4">
                {Array.isArray(weekRes.calendario_semanal || weekRes.dias || weekRes.days || weekRes.plan) ? (
                  (weekRes.calendario_semanal || weekRes.dias || weekRes.days || weekRes.plan).map((d, i) => (
                    <div key={i} className="rounded-lg border border-borderline bg-surface p-3 text-xs">
                      <div className="flex items-center justify-between gap-2">
                        <span className="font-semibold text-amber-300">{d.dia || d.day || `Día ${i + 1}`}</span>
                        <Badge variant="cyan" mono>{d.formato || d.format || 'Post'}</Badge>
                      </div>
                      <p className="mt-1 text-slate-200">{d.tema || d.idea || d.topic || d.titulo || JSON.stringify(d)}</p>
                      {(d.pilar || d.gancho_formula) && (
                        <p className="mt-1 text-[11px] text-slate-400">
                          {d.pilar ? `${d.pilar}` : ''}{d.gancho_formula ? ` · Gancho: ${d.gancho_formula}` : ''}
                        </p>
                      )}
                    </div>
                  ))
                ) : (
                  <pre className="whitespace-pre-wrap font-mono text-[11px] text-slate-300">
                    {JSON.stringify(weekRes, null, 2)}
                  </pre>
                )}
              </div>
            )}
          </section>

          {/* Beat Sheet */}
          <section className="studio-card space-y-4 p-5">
            <div className="flex items-center justify-between border-b border-borderline pb-3">
              <div className="flex items-center gap-2">
                <Clock className="h-5 w-5 text-cyanBrand" />
                <h2 className="text-base font-semibold text-white">Beat Sheet (Ritmo WPM)</h2>
              </div>
              <div className="flex items-center gap-2">
                <label className="text-[11px] text-slate-400">Obj (s):</label>
                <input
                  type="number"
                  min={10}
                  max={120}
                  value={targetSeconds}
                  onChange={(e) => setTargetSeconds(e.target.value)}
                  className="w-16 rounded-lg border border-borderline bg-canvas px-2 py-1 text-center font-mono text-xs text-white"
                />
              </div>
            </div>

            <textarea
              rows={5}
              value={beatScript}
              onChange={(e) => setBeatScript(e.target.value)}
              className="studio-input resize-y"
            />
            <button type="button" onClick={runBeats} disabled={beatLoading} className="studio-btn-secondary w-full">
              {beatLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Clock className="h-4 w-4 text-cyanBrand" />}
              Calcular marcas de tiempo y alertas
            </button>

            {beatRes && (
              <div className="max-h-96 space-y-2.5 overflow-y-auto rounded-xl border border-borderline bg-canvas/70 p-4">
                <div className="flex flex-wrap gap-2">
                  <Badge variant="cyan" mono>{beatRes.palabras_totales || 0} palabras</Badge>
                  <Badge variant="amber" mono>~{beatRes.duracion_total_segundos || 0}s</Badge>
                  {beatRes.tiene_bucle && <Badge variant="emerald">Bucle detectado</Badge>}
                </div>
                {Array.isArray(beatRes.beats) &&
                  beatRes.beats.map((b, i) => (
                    <div key={i} className="rounded-lg border border-borderline bg-surface p-2.5 text-xs">
                      <div className="flex items-center justify-between gap-2">
                        <span className="font-mono text-cyanBrand">
                          {b.timestamp} · {b.duracion_segundos}s
                        </span>
                        <Badge variant={b.tipo === 'HOOK' ? 'amber' : b.tipo === 'CTA' ? 'emerald' : 'slate'} mono>
                          {b.tipo}
                        </Badge>
                      </div>
                      <p className="mt-1 text-slate-200">{b.texto}</p>
                      {b.texto_pantalla_sugerido && (
                        <p className="mt-1 font-mono text-[10px] text-slate-400">
                          PANTALLA: {b.texto_pantalla_sugerido}
                        </p>
                      )}
                    </div>
                  ))}
                {Array.isArray(beatRes.alertas) && beatRes.alertas.length > 0 && (
                  <div className="rounded-lg border border-amberBrand/30 bg-amberBrand/10 p-2.5 text-[11px] text-amber-200">
                    {beatRes.alertas.map((a, i) => (
                      <p key={i}>• {a}</p>
                    ))}
                  </div>
                )}
              </div>
            )}
          </section>
        </div>
      )}
    </div>
  );
}
