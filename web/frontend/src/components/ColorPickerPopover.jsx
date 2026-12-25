import React, { useEffect, useMemo, useRef, useState } from 'react';
import { Check, Pipette } from 'lucide-react';

const BRAND_SWATCHES = [
  { hex: '#22D3EE', name: 'Cian' },
  { hex: '#3B82F6', name: 'Azul' },
  { hex: '#8B5CF6', name: 'Violeta' },
  { hex: '#10B981', name: 'Esmeralda' },
  { hex: '#F59E0B', name: 'Ámbar' },
  { hex: '#F97316', name: 'Coral' },
  { hex: '#F43F5E', name: 'Rosa' },
  { hex: '#F8FAFC', name: 'Blanco' },
];

const HEX_RE = /^#[0-9A-Fa-f]{6}$/;

function clamp(val, min, max) {
  return Math.max(min, Math.min(max, val));
}

function hexToHsv(hex) {
  const clean = HEX_RE.test(hex || '') ? hex.slice(1) : '22D3EE';
  const r = parseInt(clean.slice(0, 2), 16) / 255;
  const g = parseInt(clean.slice(2, 4), 16) / 255;
  const b = parseInt(clean.slice(4, 6), 16) / 255;
  const max = Math.max(r, g, b);
  const min = Math.min(r, g, b);
  const d = max - min;

  let h = 0;
  if (d !== 0) {
    if (max === r) h = ((g - b) / d) % 6;
    else if (max === g) h = (b - r) / d + 2;
    else h = (r - g) / d + 4;
    h *= 60;
    if (h < 0) h += 360;
  }
  const s = max === 0 ? 0 : d / max;
  const v = max;
  return { h, s, v };
}

function hsvToHex(h, s, v) {
  const c = v * s;
  const x = c * (1 - Math.abs(((h / 60) % 2) - 1));
  const m = v - c;
  let r1 = 0;
  let g1 = 0;
  let b1 = 0;
  if (h < 60) [r1, g1, b1] = [c, x, 0];
  else if (h < 120) [r1, g1, b1] = [x, c, 0];
  else if (h < 180) [r1, g1, b1] = [0, c, x];
  else if (h < 240) [r1, g1, b1] = [0, x, c];
  else if (h < 300) [r1, g1, b1] = [x, 0, c];
  else [r1, g1, b1] = [c, 0, x];
  const toHex = (n) => Math.round((n + m) * 255).toString(16).padStart(2, '0').toUpperCase();
  return `#${toHex(r1)}${toHex(g1)}${toHex(b1)}`;
}

export default function ColorPickerPopover({ value, onChange, label = 'Color de acento' }) {
  const [open, setOpen] = useState(false);
  const [draftHex, setDraftHex] = useState((value || '#22D3EE').toUpperCase());
  const [hsv, setHsv] = useState(() => hexToHsv(value));
  const containerRef = useRef(null);
  const mapRef = useRef(null);
  const draggingRef = useRef(false);

  const safeValue = HEX_RE.test(value || '') ? value.toUpperCase() : '#22D3EE';

  useEffect(() => {
    setDraftHex((value || '#22D3EE').toUpperCase());
    if (HEX_RE.test(value || '')) {
      setHsv(hexToHsv(value));
    }
  }, [value]);

  useEffect(() => {
    if (!open) return undefined;
    const handleOutside = (e) => {
      if (containerRef.current && !containerRef.current.contains(e.target)) {
        setOpen(false);
      }
    };
    const handleKey = (e) => {
      if (e.key === 'Escape') setOpen(false);
    };
    document.addEventListener('mousedown', handleOutside);
    document.addEventListener('keydown', handleKey);
    return () => {
      document.removeEventListener('mousedown', handleOutside);
      document.removeEventListener('keydown', handleKey);
    };
  }, [open]);

  const updateFromMapEvent = (e) => {
    const rect = mapRef.current?.getBoundingClientRect();
    if (!rect || rect.width === 0 || rect.height === 0) return;
    const s = clamp((e.clientX - rect.left) / rect.width, 0, 1);
    const v = clamp(1 - (e.clientY - rect.top) / rect.height, 0, 1);
    const next = { h: hsv.h, s, v };
    setHsv(next);
    const hex = hsvToHex(next.h, next.s, next.v);
    setDraftHex(hex);
    onChange(hex);
  };

  const handleMapPointerDown = (e) => {
    draggingRef.current = true;
    e.currentTarget.setPointerCapture?.(e.pointerId);
    updateFromMapEvent(e);
  };

  const handleMapPointerMove = (e) => {
    if (!draggingRef.current) return;
    updateFromMapEvent(e);
  };

  const handleMapPointerUp = (e) => {
    draggingRef.current = false;
    e.currentTarget.releasePointerCapture?.(e.pointerId);
  };

  const handleHueChange = (e) => {
    const h = Number(e.target.value);
    const next = { h, s: hsv.s, v: hsv.v };
    setHsv(next);
    const hex = hsvToHex(next.h, next.s, next.v);
    setDraftHex(hex);
    onChange(hex);
  };

  const handleHexInput = (e) => {
    let raw = e.target.value.toUpperCase();
    if (raw && !raw.startsWith('#')) raw = `#${raw}`;
    raw = raw.slice(0, 7);
    setDraftHex(raw);
    if (HEX_RE.test(raw)) {
      setHsv(hexToHsv(raw));
      onChange(raw);
    }
  };

  const pickSwatch = (hex) => {
    const up = hex.toUpperCase();
    setDraftHex(up);
    setHsv(hexToHsv(up));
    onChange(up);
  };

  const pureHueHex = useMemo(() => hsvToHex(hsv.h, 1, 1), [hsv.h]);

  return (
    <div ref={containerRef} className="relative">
      <label className="studio-label">{label}</label>
      <div className="flex items-center gap-2">
        <button
          type="button"
          onClick={() => setOpen((o) => !o)}
          aria-label="Abrir mapa de color"
          title="Abrir selector visual de color"
          className="flex h-9 w-12 shrink-0 items-center justify-center rounded-lg border border-borderline bg-canvas p-0.5 transition hover:border-accent"
        >
          <span
            className="h-full w-full rounded-[6px] border border-white/10"
            style={{ backgroundColor: safeValue }}
          />
        </button>
        <input
          type="text"
          value={draftHex}
          onChange={handleHexInput}
          onFocus={() => setOpen(true)}
          placeholder="#22D3EE"
          className="studio-input font-mono uppercase"
        />
      </div>

      {open && (
        <div
          role="dialog"
          aria-label="Selector visual de color"
          className="absolute right-0 bottom-full z-50 mb-2 w-64 rounded-xl border border-borderline bg-panel p-3 shadow-2xl shadow-black/60"
        >
          <div className="mb-2 flex items-center justify-between text-[11px] text-slate-400">
            <span className="flex items-center gap-1.5 font-medium text-slate-200">
              <Pipette className="h-3.5 w-3.5 text-accent" />
              Mapa de color
            </span>
            <span className="font-mono text-[11px] text-slate-300">{safeValue}</span>
          </div>

          {/* 2D Saturation / Value Map */}
          <div
            ref={mapRef}
            onPointerDown={handleMapPointerDown}
            onPointerMove={handleMapPointerMove}
            onPointerUp={handleMapPointerUp}
            onPointerCancel={handleMapPointerUp}
            className="relative h-36 w-full cursor-crosshair select-none overflow-hidden rounded-lg border border-borderline"
            style={{ backgroundColor: pureHueHex, touchAction: 'none' }}
          >
            <div
              className="pointer-events-none absolute inset-0"
              style={{ background: 'linear-gradient(to right, #ffffff, rgba(255,255,255,0))' }}
            />
            <div
              className="pointer-events-none absolute inset-0"
              style={{ background: 'linear-gradient(to top, #000000, rgba(0,0,0,0))' }}
            />
            <span
              className="pointer-events-none absolute h-4 w-4 -translate-x-1/2 -translate-y-1/2 rounded-full border-2 border-white shadow-[0_0_0_1px_rgba(0,0,0,0.65)]"
              style={{
                left: `${hsv.s * 100}%`,
                top: `${(1 - hsv.v) * 100}%`,
                backgroundColor: safeValue,
              }}
            />
          </div>

          {/* Hue slider */}
          <div className="mt-3">
            <input
              type="range"
              min="0"
              max="360"
              value={Math.round(hsv.h)}
              onChange={handleHueChange}
              aria-label="Tono"
              className="h-3 w-full cursor-pointer appearance-none rounded-full border border-borderline"
              style={{
                background:
                  'linear-gradient(to right, #ff0000, #ffff00, #00ff00, #00ffff, #0000ff, #ff00ff, #ff0000)',
              }}
            />
          </div>

          {/* Brand swatches */}
          <div className="mt-3 grid grid-cols-8 gap-1.5">
            {BRAND_SWATCHES.map((sw) => {
              const selected = safeValue === sw.hex;
              return (
                <button
                  key={sw.hex}
                  type="button"
                  title={`${sw.name} (${sw.hex})`}
                  onClick={() => pickSwatch(sw.hex)}
                  className="flex h-6 w-6 items-center justify-center rounded-md border border-white/15 transition hover:scale-110"
                  style={{ backgroundColor: sw.hex }}
                >
                  {selected && (
                    <Check
                      className={`h-3.5 w-3.5 ${
                        sw.hex === '#F8FAFC' || sw.hex === '#F59E0B' || sw.hex === '#22D3EE'
                          ? 'text-slate-950'
                          : 'text-white'
                      }`}
                    />
                  )}
                </button>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
