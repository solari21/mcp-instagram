import React from 'react';
import {
  Clapperboard,
  ImagePlus,
  Radar,
  Sparkles,
  BarChart3,
  Users,
  Stethoscope,
  PanelLeftClose,
  PanelLeftOpen,
  Instagram,
} from 'lucide-react';

export const NAV_ITEMS = [
  { id: 'reels', label: 'Estudio de Reels', short: 'Reels', icon: Clapperboard, accent: 'text-cyanBrand' },
  { id: 'covers', label: 'Portadas & Carruseles', short: 'Portadas', icon: ImagePlus, accent: 'text-amberBrand' },
  { id: 'radar', label: 'Radar & Outliers', short: 'Radar', icon: Radar, accent: 'text-coralBrand' },
  { id: 'strategy', label: 'Estrategia & Copy', short: 'Copy', icon: Sparkles, accent: 'text-emeraldBrand' },
  { id: 'analytics', label: 'Analíticas Históricas', short: 'Analíticas', icon: BarChart3, accent: 'text-sky-400' },
  { id: 'accounts', label: 'Cuentas & Voz', short: 'Cuentas', icon: Users, accent: 'text-violet-400' },
  { id: 'doctor', label: 'Ajustes / Doctor', short: 'Doctor', icon: Stethoscope, accent: 'text-rose-400' },
];

export default function Sidebar({ activeView, onSelect, collapsed, onToggleCollapse }) {
  return (
    <aside
      className={`flex shrink-0 flex-col border-r border-borderline bg-surface/95 transition-all duration-200 ${
        collapsed ? 'w-[72px]' : 'w-64'
      }`}
    >
      {/* Brand Header */}
      <div className="flex h-14 items-center justify-between border-b border-borderline px-3.5">
        <div className="flex min-w-0 items-center gap-2.5">
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-cyanBrand via-sky-500 to-coralBrand p-[1px] shadow-glowCyan">
            <div className="flex h-full w-full items-center justify-center rounded-[11px] bg-canvas">
              <Instagram className="h-4.5 w-4.5 text-cyanBrand" />
            </div>
          </div>
          {!collapsed && (
            <div className="min-w-0">
              <p className="truncate text-sm font-bold tracking-tight text-white">MCP Instagram</p>
              <p className="truncate font-mono text-[10px] uppercase tracking-wider text-cyanBrand">
                Creator Studio
              </p>
            </div>
          )}
        </div>
        {!collapsed && (
          <button
            type="button"
            onClick={onToggleCollapse}
            className="rounded-lg p-1.5 text-slate-400 transition hover:bg-elevated hover:text-white"
            title="Colapsar menú"
          >
            <PanelLeftClose className="h-4 w-4" />
          </button>
        )}
      </div>

      {/* Navigation */}
      <nav className="flex-1 space-y-1 overflow-y-auto px-2.5 py-3">
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          const isActive = activeView === item.id;
          return (
            <button
              key={item.id}
              type="button"
              onClick={() => onSelect(item.id)}
              title={collapsed ? item.label : undefined}
              className={`group flex w-full items-center gap-2.5 rounded-xl px-2.5 py-2.5 text-left text-[13px] font-medium transition ${
                isActive
                  ? 'border border-cyanBrand/30 bg-elevated text-white shadow-sm'
                  : 'border border-transparent text-slate-400 hover:bg-elevated/60 hover:text-slate-100'
              } ${collapsed ? 'justify-center' : ''}`}
            >
              <Icon
                className={`h-4.5 w-4.5 shrink-0 transition ${
                  isActive ? item.accent : 'text-slate-500 group-hover:text-slate-300'
                }`}
              />
              {!collapsed && <span className="whitespace-nowrap">{item.label}</span>}
              {!collapsed && isActive && (
                <span className="ml-auto h-1.5 w-1.5 rounded-full bg-cyanBrand shadow-[0_0_8px_#22D3EE]" />
              )}
            </button>
          );
        })}
      </nav>

      {/* Footer / Collapse Trigger */}
      <div className="border-t border-borderline p-2.5">
        {collapsed ? (
          <button
            type="button"
            onClick={onToggleCollapse}
            className="flex w-full items-center justify-center rounded-lg p-2 text-slate-400 transition hover:bg-elevated hover:text-white"
            title="Expandir menú"
          >
            <PanelLeftOpen className="h-4 w-4" />
          </button>
        ) : (
          <div className="rounded-xl border border-borderline/80 bg-canvas/70 px-3 py-2.5">
            <div className="flex items-center justify-between">
              <span className="font-mono text-[10px] font-semibold uppercase tracking-wider text-slate-400">
                Fase 2A · Local
              </span>
              <span className="rounded bg-cyanBrand/15 px-1.5 py-0.5 font-mono text-[10px] font-semibold text-cyanBrand">
                v1.2
              </span>
            </div>
            <p className="mt-1 text-[11px] leading-snug text-slate-500">
              FastAPI + FFmpeg + Playwright + Obscura + REA
            </p>
          </div>
        )}
      </div>
    </aside>
  );
}
