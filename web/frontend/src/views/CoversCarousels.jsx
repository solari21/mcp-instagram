import React, { useEffect, useRef, useState } from 'react';
import {
  ImagePlus,
  Layers,
  ShieldCheck,
  Download,
  Plus,
  Trash2,
  ArrowUp,
  ArrowDown,
  Loader2,
  Eye,
  EyeOff,
  RefreshCw,
  CheckCircle2,
  AlertCircle,
} from 'lucide-react';
import Badge from '../components/Badge.jsx';
import BackgroundPicker from '../components/BackgroundPicker.jsx';
import ColorPickerPopover from '../components/ColorPickerPopover.jsx';
import { apiFetch, resolveMediaUrl, formatBytes, formatDateTime } from '../api.js';

const FORMAT_OPTIONS = [
  { id: 'reel', label: 'Reel 9:16', dims: '1080×1920', aspectClass: 'aspect-[9/16] max-w-[260px]' },
  { id: 'carousel', label: 'Carrusel 4:5', dims: '1080×1350', aspectClass: 'aspect-[4/5] max-w-[300px]' },
  { id: 'square', label: 'Feed 1:1', dims: '1080×1080', aspectClass: 'aspect-square max-w-[300px]' },
];

const BG_STYLES = [
  { id: 'dark_grid', label: 'Dark Grid' },
  { id: 'midnight_minimal', label: 'Midnight Minimal' },
  { id: 'bold_contrast', label: 'Bold Contrast' },
];

const CAROUSEL_THEMES = [
  { id: 'dark_editorial', label: 'Dark Editorial', bg: 'from-[#0B0F1A] to-[#182135]', text: 'text-white' },
  { id: 'clean_light', label: 'Clean Light', bg: 'from-slate-50 to-slate-200', text: 'text-slate-900' },
  { id: 'bold_gradient', label: 'Bold Gradient', bg: 'from-[#0F172A] via-[#1E1B4B] to-[#0E7490]', text: 'text-white' },
];

const INITIAL_SLIDES = [
  {
    id: 's1',
    type: 'cover',
    badge: 'GUÍA 2026',
    title: '5 claves para retener en los primeros 3 segundos',
    body: 'Desliza para guardar el sistema completo.',
    highlight: '3 segundos',
  },
  {
    id: 's2',
    type: 'content',
    badge: 'CLAVE 01',
    title: 'Empieza por la cifra, no por el saludo',
    body: 'Eliminar "hola chicos" recupera hasta un 24% de retención en frío.',
    highlight: '+24%',
  },
  {
    id: 's3',
    type: 'summary',
    badge: 'RESUMEN',
    title: 'Chuleta en 1 minuto',
    body: '1. Gancho concreto · 2. Corte cada 2.5s · 3. Subtítulos activos · 4. 1 sola CTA.',
    highlight: 'Guarda esto',
  },
  {
    id: 's4',
    type: 'cta',
    badge: 'SIGUIENTE PASO',
    title: '¿Quieres la plantilla editable?',
    body: 'Comenta PLANTILLA y te envío el enlace por DM.',
    highlight: 'PLANTILLA',
  },
];

export default function CoversCarousels({ onStartJob, jobs = [], toast }) {
  const [tab, setTab] = useState('cover');

  // Quick Cover (Pillow)
  const [format, setFormat] = useState('carousel');
  const [title, setTitle] = useState('Domina el gancho de 3 segundos');
  const [subtitle, setSubtitle] = useState('Framework visual probado en Reels y carruseles 4:5');
  const [badge, setBadge] = useState('CREATOR LAB');
  const [footer, setFooter] = useState('@tu_cuenta · MCP Instagram');
  const [accentColor, setAccentColor] = useState('#22D3EE');
  const [bgStyle, setBgStyle] = useState('dark_grid');
  const [coverBgUrl, setCoverBgUrl] = useState('');
  const [coverBgBlur, setCoverBgBlur] = useState(4);
  const [coverBgOpacity, setCoverBgOpacity] = useState(0.58);
  const [carouselBgUrl, setCarouselBgUrl] = useState('');
  const [carouselBgBlur, setCarouselBgBlur] = useState(6);
  const [carouselBgOpacity, setCarouselBgOpacity] = useState(0.62);
  const [showSafeZone, setShowSafeZone] = useState(true);
  const [genLoading, setGenLoading] = useState(false);
  const [generatedCover, setGeneratedCover] = useState(null);

  // Carousel Multi-Slide (Playwright + REA)
  const [theme, setTheme] = useState('dark_editorial');
  const [handle, setHandle] = useState('');
  const [carouselAccent, setCarouselAccent] = useState('#22D3EE');
  const [slides, setSlides] = useState(INITIAL_SLIDES);
  const [renderLoading, setRenderLoading] = useState(false);
  const [renderedSlides, setRenderedSlides] = useState([]);

  // Gallery
  const [gallery, setGallery] = useState([]);
  const [galleryLoading, setGalleryLoading] = useState(false);
  const processedCarouselJobs = useRef(new Set());

  const activeCarouselJob = jobs.find(
    (j) => String(j.kind || j.type || '').toLowerCase().includes('carousel') &&
      !['completed', 'done', 'success', 'succeeded', 'failed', 'error', 'cancelled'].includes(String(j.status || '').toLowerCase()),
  );

  // Capture rendered slides and refresh gallery ONCE per completed carousel job
  useEffect(() => {
    let shouldReload = false;
    jobs.forEach((j) => {
      const kind = String(j.kind || j.type || '').toLowerCase();
      const status = String(j.status || '').toLowerCase();
      if (!j.id || processedCarouselJobs.current.has(j.id)) return;
      if (
        kind.includes('carousel') &&
        ['completed', 'done', 'success', 'succeeded'].includes(status)
      ) {
        processedCarouselJobs.current.add(j.id);
        const slidesOut = j.result?.slides_media || j.result?.slides;
        if (Array.isArray(slidesOut) && slidesOut.length) {
          setRenderedSlides(slidesOut);
        }
        shouldReload = true;
      }
    });
    if (shouldReload) loadGallery();
  }, [jobs]);

  const loadGallery = async () => {
    setGalleryLoading(true);
    try {
      const data = await apiFetch('/covers/gallery');
      const items = Array.isArray(data)
        ? data
        : [...(data?.covers || data?.items || []), ...(data?.carousels || [])];
      setGallery(items);
    } catch {
      setGallery([]);
    } finally {
      setGalleryLoading(false);
    }
  };

  useEffect(() => {
    loadGallery();
  }, []);

  const handleGenerateCover = async () => {
    setGenLoading(true);
    try {
      const res = await apiFetch('/covers/generate', {
        method: 'POST',
        body: {
          format_type: format,
          title: title.trim(),
          subtitle: subtitle.trim(),
          badge: badge.trim(),
          footer: footer.trim(),
          accent_color: accentColor,
          bg_style: bgStyle,
          background_image: coverBgUrl || undefined,
          bg_blur: coverBgBlur,
          bg_overlay_opacity: coverBgOpacity,
        },
      });
      setGeneratedCover(res);
      toast?.success('Portada generada', res?.rea_certified ? 'PNG exportado y certificado con REA.' : 'PNG guardado en covers/.');
      loadGallery();
    } catch (err) {
      toast?.error('Error al generar portada', err.message);
    } finally {
      setGenLoading(false);
    }
  };

  const addSlide = () => {
    setSlides((prev) => [
      ...prev,
      {
        id: `s${Date.now()}`,
        type: 'content',
        badge: `CLAVE 0${prev.length}`,
        title: 'Nueva idea principal',
        body: 'Desarrolla un único concepto claro y accionable.',
        highlight: '',
      },
    ]);
  };

  const removeSlide = (idx) => {
    if (slides.length <= 1) return;
    setSlides((prev) => prev.filter((_, i) => i !== idx));
  };

  const moveSlide = (idx, dir) => {
    const target = idx + dir;
    if (target < 0 || target >= slides.length) return;
    setSlides((prev) => {
      const copy = [...prev];
      [copy[idx], copy[target]] = [copy[target], copy[idx]];
      return copy;
    });
  };

  const updateSlide = (idx, field, value) => {
    setSlides((prev) => prev.map((s, i) => (i === idx ? { ...s, [field]: value } : s)));
  };

  const handleRenderCarousel = async () => {
    setRenderLoading(true);
    try {
      const res = await apiFetch('/carousels/render', {
        method: 'POST',
        body: {
          theme,
          handle: handle.trim(),
          accent_color: carouselAccent,
          background_image: carouselBgUrl || undefined,
          bg_blur: carouselBgBlur,
          bg_overlay_opacity: carouselBgOpacity,
          slides: slides.map(({ id, ...rest }) => rest),
        },
      });
      if (res?.job_id) {
        onStartJob?.(res.job_id, {
          title: `Carrusel 4:5 (${slides.length} láminas)`,
          type: 'carousel_render',
          stage: 'Lanzando Playwright + certificación REA...',
        });
        toast?.info('Render de carrusel iniciado', 'Observa el progreso SSE por lámina.');
      } else if (Array.isArray(res?.slides)) {
        setRenderedSlides(res.slides);
        toast?.success('Carrusel renderizado', `${res.slides.length} láminas PNG generadas.`);
        loadGallery();
      }
    } catch (err) {
      toast?.error('Error al renderizar carrusel', err.message);
    } finally {
      setRenderLoading(false);
    }
  };

  const currentFmt = FORMAT_OPTIONS.find((f) => f.id === format) || FORMAT_OPTIONS[1];
  const generatedImgUrl = resolveMediaUrl(generatedCover);

  return (
    <div className="space-y-6">
      {/* Mode Tab Toggle */}
      <div className="inline-flex rounded-xl border border-borderline bg-surface p-1">
        <button
          type="button"
          onClick={() => setTab('cover')}
          className={`flex items-center gap-2 rounded-lg px-4 py-2 text-sm font-medium transition ${
            tab === 'cover' ? 'bg-elevated text-cyanBrand shadow-sm' : 'text-slate-400 hover:text-white'
          }`}
        >
          <ImagePlus className="h-4 w-4" />
          Portada Rápida (Pillow)
        </button>
        <button
          type="button"
          onClick={() => setTab('carousel')}
          className={`flex items-center gap-2 rounded-lg px-4 py-2 text-sm font-medium transition ${
            tab === 'carousel' ? 'bg-elevated text-amberBrand shadow-sm' : 'text-slate-400 hover:text-white'
          }`}
        >
          <Layers className="h-4 w-4" />
          Carrusel Multi-Lámina 4:5 (Playwright + REA)
        </button>
      </div>

      {tab === 'cover' ? (
        <div className="grid gap-6 xl:grid-cols-12">
          {/* Controls */}
          <section className="studio-card space-y-4 p-5 xl:col-span-6">
            <div className="flex items-center justify-between border-b border-borderline pb-3">
              <h2 className="text-base font-semibold text-white">Parámetros de Portada</h2>
              <Badge variant="cyan" mono>{currentFmt.dims}</Badge>
            </div>

            <div className="grid grid-cols-3 gap-2">
              {FORMAT_OPTIONS.map((opt) => (
                <button
                  key={opt.id}
                  type="button"
                  onClick={() => setFormat(opt.id)}
                  className={`rounded-xl border px-3 py-2.5 text-center transition ${
                    format === opt.id
                      ? 'border-cyanBrand/60 bg-cyanBrand/15 text-cyanBrand'
                      : 'border-borderline bg-canvas/70 text-slate-400 hover:text-white'
                  }`}
                >
                  <p className="text-xs font-semibold">{opt.label}</p>
                  <p className="font-mono text-[10px] opacity-80">{opt.dims}</p>
                </button>
              ))}
            </div>

            <div>
              <label className="studio-label">Título principal</label>
              <input type="text" value={title} onChange={(e) => setTitle(e.target.value)} className="studio-input" />
            </div>

            <div>
              <label className="studio-label">Subtítulo</label>
              <textarea rows={2} value={subtitle} onChange={(e) => setSubtitle(e.target.value)} className="studio-input resize-none" />
            </div>

            <div className="grid gap-3 sm:grid-cols-2">
              <div>
                <label className="studio-label">Badge</label>
                <input type="text" value={badge} onChange={(e) => setBadge(e.target.value)} className="studio-input font-mono uppercase" />
              </div>
              <div>
                <label className="studio-label">Footer / Handle</label>
                <input type="text" value={footer} onChange={(e) => setFooter(e.target.value)} className="studio-input" />
              </div>
            </div>

            <div className="grid gap-3 sm:grid-cols-2">
              <div>
                <label className="studio-label">Estilo de fondo</label>
                <select value={bgStyle} onChange={(e) => setBgStyle(e.target.value)} className="studio-input">
                  {BG_STYLES.map((b) => (
                    <option key={b.id} value={b.id}>{b.label}</option>
                  ))}
                </select>
              </div>
              <ColorPickerPopover value={accentColor} onChange={setAccentColor} label="Color de acento" />
            </div>

            <BackgroundPicker
              selectedUrl={coverBgUrl}
              onSelect={setCoverBgUrl}
              blur={coverBgBlur}
              onBlurChange={setCoverBgBlur}
              opacity={coverBgOpacity}
              onOpacityChange={setCoverBgOpacity}
              aspectRatio={format === 'reel' ? '9:16' : format === 'square' ? '1:1' : '4:5'}
              toast={toast}
            />

            <button
              type="button"
              onClick={handleGenerateCover}
              disabled={genLoading}
              className="studio-btn-primary w-full py-2.5"
            >
              {genLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : <ImagePlus className="h-4 w-4" />}
              Generar PNG
            </button>
          </section>

          {/* Live Preview & Generated PNG */}
          <section className="studio-card flex flex-col gap-4 p-5 xl:col-span-6">
            <div className="flex items-center justify-between border-b border-borderline pb-3">
              <h2 className="text-base font-semibold text-white">Previsualización en Vivo</h2>
              <button
                type="button"
                onClick={() => setShowSafeZone((v) => !v)}
                className={`inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1 text-xs font-medium transition ${
                  showSafeZone
                    ? 'border-amberBrand/50 bg-amberBrand/15 text-amber-200'
                    : 'border-borderline bg-canvas text-slate-400 hover:text-white'
                }`}
              >
                {showSafeZone ? <Eye className="h-3.5 w-3.5" /> : <EyeOff className="h-3.5 w-3.5" />}
                Zona Segura Grid IG
              </button>
            </div>

            <div className="grid flex-1 items-center gap-4 md:grid-cols-2">
              {/* CSS Exact-Ratio Frame */}
              <div className="flex flex-col items-center gap-2">
                <span className="font-mono text-[10px] uppercase tracking-wider text-slate-500">Maqueta CSS</span>
                <div
                  className={`relative flex w-full flex-col justify-between overflow-hidden rounded-xl border border-borderline p-5 shadow-2xl ${currentFmt.aspectClass} ${
                    bgStyle === 'dark_grid'
                      ? 'bg-editorial-grid bg-[#0B0F1A]'
                      : bgStyle === 'midnight_minimal'
                        ? 'bg-[#090D16]'
                        : 'bg-gradient-to-br from-[#0B0F1A] via-[#131C31] to-[#1E293B]'
                  }`}
                >
                  {coverBgUrl && (
                    <div className="pointer-events-none absolute inset-0 z-0 overflow-hidden">
                      <img
                        src={coverBgUrl}
                        alt=""
                        className="h-full w-full scale-105 object-cover"
                        style={{ filter: `blur(${coverBgBlur}px)` }}
                      />
                      <div
                        className="absolute inset-0"
                        style={{ backgroundColor: `rgba(6,10,20,${coverBgOpacity})` }}
                      />
                    </div>
                  )}
                  {/* Safe Zone Overlay */}
                  {showSafeZone && (
                    <div
                      className="pointer-events-none absolute inset-x-0 top-1/2 z-10 flex -translate-y-1/2 items-center justify-center border-y-2 border-dashed border-amberBrand/70 bg-amberBrand/[0.04]"
                      style={{ height: format === 'reel' ? '56.25%' : format === 'carousel' ? '80%' : '100%' }}
                    >
                      <span className="absolute right-2 top-1 rounded bg-canvas/80 px-1.5 py-0.5 font-mono text-[9px] text-amber-300">
                        Grid 1:1
                      </span>
                    </div>
                  )}

                  <div className="relative z-0 flex items-center justify-between">
                    <span
                      className="rounded-full px-2.5 py-0.5 font-mono text-[9px] font-bold uppercase tracking-widest text-canvas"
                      style={{ backgroundColor: accentColor }}
                    >
                      {badge || 'BADGE'}
                    </span>
                    <span className="font-mono text-[9px] text-slate-400">{currentFmt.dims}</span>
                  </div>

                  <div className="relative z-0 my-auto space-y-2.5 text-center">
                    <h3 className="text-lg font-extrabold leading-tight tracking-tight text-white">
                      {title || 'Título principal'}
                    </h3>
                    <p className="text-[11px] leading-snug text-slate-300">
                      {subtitle}
                    </p>
                  </div>

                  <div className="relative z-0 flex items-center justify-between border-t border-white/10 pt-2">
                    <span className="truncate font-mono text-[9px] text-slate-400">{footer}</span>
                    <span className="h-2 w-2 rounded-full" style={{ backgroundColor: accentColor }} />
                  </div>
                </div>
              </div>

              {/* Real Generated PNG */}
              <div className="flex flex-col items-center gap-2">
                <span className="font-mono text-[10px] uppercase tracking-wider text-slate-500">PNG Real (Pillow + REA)</span>
                {generatedImgUrl ? (
                  <div className="w-full space-y-2.5">
                    <div className={`mx-auto overflow-hidden rounded-xl border border-emeraldBrand/40 bg-[#070A12] ${currentFmt.aspectClass}`}>
                      <img src={generatedImgUrl} alt="Portada generada" className="h-full w-full object-contain" />
                    </div>
                    <div className="flex flex-wrap items-center justify-center gap-2">
                      <Badge variant={generatedCover?.rea_certified ? 'emerald' : 'amber'} icon={ShieldCheck}>
                        {generatedCover?.rea_certified ? 'REA Certified' : 'Verificación pendiente'}
                      </Badge>
                      <a href={generatedImgUrl} download className="studio-btn-secondary py-1.5 text-xs">
                        <Download className="h-3.5 w-3.5" />
                        Descargar PNG
                      </a>
                    </div>
                  </div>
                ) : (
                  <div
                    className={`flex w-full flex-col items-center justify-center rounded-xl border border-dashed border-borderline bg-canvas/50 p-4 text-center ${currentFmt.aspectClass}`}
                  >
                    <ImagePlus className="mb-2 h-7 w-7 text-slate-600" />
                    <p className="text-xs text-slate-400">Pulsa <span className="text-cyanBrand">Generar PNG</span> para renderizar la imagen real</p>
                  </div>
                )}
              </div>
            </div>
          </section>
        </div>
      ) : (
        /* Multi-Slide Carousel 4:5 Tab */
        <div className="space-y-6">
          <section className="studio-card space-y-4 p-5">
            <div className="flex flex-col gap-3 border-b border-borderline pb-4 lg:flex-row lg:items-center lg:justify-between">
              <div>
                <h2 className="text-base font-semibold text-white">Editor de Carrusel 4:5 (1080×1350)</h2>
                <p className="text-xs text-slate-400">Renderizado con Playwright + certificación binaria REA por lámina</p>
              </div>
              <div className="flex flex-wrap items-center gap-2">
                <button type="button" onClick={addSlide} className="studio-btn-secondary">
                  <Plus className="h-4 w-4" />
                  Añadir lámina
                </button>
                <button
                  type="button"
                  onClick={handleRenderCarousel}
                  disabled={renderLoading}
                  className="studio-btn-primary"
                >
                  {renderLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Layers className="h-4 w-4" />}
                  Renderizar Carrusel PNG + Certificar REA
                </button>
              </div>
            </div>

            {activeCarouselJob && (
              <div className="rounded-xl border border-amberBrand/40 bg-amberBrand/10 p-3.5">
                <div className="mb-1.5 flex items-center justify-between text-xs font-semibold text-amber-200">
                  <span className="flex items-center gap-2">
                    <Loader2 className="h-3.5 w-3.5 animate-spin" />
                    {activeCarouselJob.stage || 'Renderizando láminas...'}
                  </span>
                  <span className="font-mono">{Math.round(Number(activeCarouselJob.progress || 10))}%</span>
                </div>
                <div className="h-1.5 overflow-hidden rounded-full bg-canvas">
                  <div
                    className="h-full bg-amberBrand transition-all duration-300"
                    style={{ width: `${Math.max(5, Number(activeCarouselJob.progress || 10))}%` }}
                  />
                </div>
              </div>
            )}

            {/* Theme, Handle, Accent */}
            <div className="grid gap-4 sm:grid-cols-3">
              <div>
                <label className="studio-label">Tema visual</label>
                <select value={theme} onChange={(e) => setTheme(e.target.value)} className="studio-input">
                  {CAROUSEL_THEMES.map((t) => (
                    <option key={t.id} value={t.id}>{t.label}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="studio-label">Handle creador</label>
                <input type="text" value={handle} onChange={(e) => setHandle(e.target.value)} placeholder="@tu_cuenta" className="studio-input font-mono" />
              </div>
              <ColorPickerPopover value={carouselAccent} onChange={setCarouselAccent} label="Color de acento" />
            </div>

            <BackgroundPicker
              selectedUrl={carouselBgUrl}
              onSelect={setCarouselBgUrl}
              blur={carouselBgBlur}
              onBlurChange={setCarouselBgBlur}
              opacity={carouselBgOpacity}
              onOpacityChange={setCarouselBgOpacity}
              aspectRatio="4:5"
              toast={toast}
            />

            {/* Dynamic Slide Cards */}
            <div className="grid gap-4 md:grid-cols-2">
              {slides.map((s, idx) => (
                <div key={s.id} className="rounded-xl border border-borderline bg-canvas/70 p-4 space-y-3">
                  <div className="flex items-center justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <Badge variant="amber" mono>#{idx + 1}</Badge>
                      <select
                        value={s.type}
                        onChange={(e) => updateSlide(idx, 'type', e.target.value)}
                        className="rounded-md border border-borderline bg-surface px-2 py-1 text-xs font-medium text-slate-200 focus:border-cyanBrand focus:outline-none"
                      >
                        <option value="cover">cover (Portada)</option>
                        <option value="content">content (Idea)</option>
                        <option value="summary">summary (Resumen)</option>
                        <option value="cta">cta (Cierre)</option>
                      </select>
                    </div>
                    <div className="flex items-center gap-1">
                      <button type="button" onClick={() => moveSlide(idx, -1)} disabled={idx === 0} className="studio-btn-ghost p-1">
                        <ArrowUp className="h-3.5 w-3.5" />
                      </button>
                      <button type="button" onClick={() => moveSlide(idx, 1)} disabled={idx === slides.length - 1} className="studio-btn-ghost p-1">
                        <ArrowDown className="h-3.5 w-3.5" />
                      </button>
                      <button type="button" onClick={() => removeSlide(idx)} disabled={slides.length <= 1} className="studio-btn-ghost p-1 text-rose-400 hover:text-rose-300">
                        <Trash2 className="h-3.5 w-3.5" />
                      </button>
                    </div>
                  </div>

                  <div className="grid gap-2.5 sm:grid-cols-2">
                    <input
                      type="text"
                      value={s.badge}
                      onChange={(e) => updateSlide(idx, 'badge', e.target.value)}
                      placeholder="Badge"
                      className="studio-input py-1.5 font-mono text-xs uppercase"
                    />
                    <input
                      type="text"
                      value={s.highlight}
                      onChange={(e) => updateSlide(idx, 'highlight', e.target.value)}
                      placeholder="Palabra destacada"
                      className="studio-input py-1.5 text-xs"
                    />
                  </div>
                  <input
                    type="text"
                    value={s.title}
                    onChange={(e) => updateSlide(idx, 'title', e.target.value)}
                    placeholder="Titular de la lámina"
                    className="studio-input py-1.5 text-sm font-semibold"
                  />
                  <textarea
                    rows={2}
                    value={s.body}
                    onChange={(e) => updateSlide(idx, 'body', e.target.value)}
                    placeholder="Cuerpo conciso (1 idea por lámina)"
                    className="studio-input resize-none py-1.5 text-xs"
                  />
                </div>
              ))}
            </div>
          </section>

          {/* Rendered Carousel Thumbnails Grid */}
          {renderedSlides.length > 0 && (
            <section className="studio-card p-5">
              <h3 className="mb-4 text-sm font-semibold text-white">Láminas Renderizadas ({renderedSlides.length})</h3>
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
                {renderedSlides.map((sl, i) => {
                  const imgUrl = resolveMediaUrl(sl);
                  const ok = Boolean(sl?.rea_certified);
                  return (
                    <div key={i} className="overflow-hidden rounded-xl border border-borderline bg-canvas/80">
                      <div className="aspect-[4/5] bg-[#070A12]">
                        {imgUrl && <img src={imgUrl} alt={`Lámina ${i + 1}`} className="h-full w-full object-cover" />}
                      </div>
                      <div className="flex items-center justify-between gap-2 p-3">
                        <Badge variant={ok ? 'emerald' : 'amber'} icon={ok ? CheckCircle2 : AlertCircle} mono>
                          #{i + 1} · {ok ? 'REA OK' : 'CHECK'}
                        </Badge>
                        {imgUrl && (
                          <a href={imgUrl} download className="text-xs font-medium text-cyanBrand hover:underline">
                            <Download className="h-3.5 w-3.5" />
                          </a>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            </section>
          )}
        </div>
      )}

      {/* Saved Covers Gallery */}
      <section className="studio-card p-5">
        <div className="mb-4 flex items-center justify-between">
          <div>
            <h2 className="text-base font-semibold text-white">Galería de Portadas Guardadas</h2>
            <p className="text-xs text-slate-400">Archivos PNG en <span className="font-mono">video_studio/covers</span></p>
          </div>
          <button type="button" onClick={loadGallery} disabled={galleryLoading} className="studio-btn-ghost text-xs">
            <RefreshCw className={`h-3.5 w-3.5 ${galleryLoading ? 'animate-spin' : ''}`} />
            Actualizar
          </button>
        </div>

        {gallery.length === 0 ? (
          <p className="rounded-xl border border-dashed border-borderline py-8 text-center text-xs text-slate-500">
            No hay portadas guardadas todavía.
          </p>
        ) : (
          <div className="grid gap-4 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5">
            {gallery.map((item, idx) => {
              const name = item.filename || item.name || String(item.path || '').split(/[\\/]/).pop() || `cover-${idx + 1}.png`;
              const url = resolveMediaUrl(item);
              return (
                <div key={item.path || idx} className="overflow-hidden rounded-xl border border-borderline bg-canvas/70">
                  <div className="flex aspect-[4/5] items-center justify-center bg-[#070A12]">
                    {url && <img src={url} alt={name} className="h-full w-full object-contain" />}
                  </div>
                  <div className="space-y-1.5 p-2.5">
                    <p className="truncate font-mono text-[11px] text-slate-200" title={name}>{name}</p>
                    <div className="flex items-center justify-between text-[10px] text-slate-500">
                      <span>{formatBytes(item.size_bytes || item.size)}</span>
                      <span>{formatDateTime(item.modified_at || item.created_at)}</span>
                    </div>
                    {url && (
                      <a href={url} download={name} className="studio-btn-secondary w-full py-1 text-[11px]">
                        <Download className="h-3 w-3" />
                        PNG
                      </a>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </section>
    </div>
  );
}
