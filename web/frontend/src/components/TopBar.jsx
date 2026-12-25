import React, { useState, useRef, useEffect } from 'react';
import {
  ChevronDown,
  Activity,
  Check,
  UserCircle2,
  Loader2,
  Stethoscope,
} from 'lucide-react';
import { NAV_ITEMS } from './Sidebar.jsx';

export default function TopBar({
  activeView,
  accounts = [],
  activeAccount,
  onActivateAccount,
  runningJobsCount = 0,
  totalJobsCount = 0,
  onOpenJobs,
  doctorHealthy,
  onOpenDoctor,
}) {
  const [dropdownOpen, setDropdownOpen] = useState(false);
  const [switching, setSwitching] = useState(false);
  const ref = useRef(null);

  const currentNav = NAV_ITEMS.find((n) => n.id === activeView) || NAV_ITEMS[0];

  useEffect(() => {
    function handleOutside(e) {
      if (ref.current && !ref.current.contains(e.target)) {
        setDropdownOpen(false);
      }
    }
    document.addEventListener('mousedown', handleOutside);
    return () => document.removeEventListener('mousedown', handleOutside);
  }, []);

  const handleSelect = async (slug) => {
    setDropdownOpen(false);
    if (!slug || slug === activeAccount?.slug) return;
    setSwitching(true);
    try {
      await onActivateAccount(slug);
    } finally {
      setSwitching(false);
    }
  };

  return (
    <header className="flex h-14 shrink-0 items-center justify-between gap-4 border-b border-borderline bg-surface/80 px-5 backdrop-blur-md">
      {/* Left: Current View Title */}
      <div className="flex min-w-0 items-center gap-2.5">
        <span className="truncate text-sm font-semibold text-white">{currentNav.label}</span>
        <span className="hidden rounded border border-borderline bg-canvas px-1.5 py-0.5 font-mono text-[10px] text-slate-400 sm:inline">
          127.0.0.1:8765
        </span>
      </div>

      {/* Right: Account Switcher, Live Jobs Pill, Doctor Status Dot */}
      <div className="flex items-center gap-2.5">
        {/* Account Switcher */}
        <div className="relative" ref={ref}>
          <button
            type="button"
            onClick={() => setDropdownOpen((v) => !v)}
            className="flex items-center gap-2 rounded-lg border border-borderline bg-elevated/90 px-3 py-1.5 text-xs font-medium text-slate-200 transition hover:border-cyanBrand/50 hover:text-white"
            title="Cambiar cuenta activa"
          >
            {switching ? (
              <Loader2 className="h-3.5 w-3.5 animate-spin text-cyanBrand" />
            ) : (
              <UserCircle2 className="h-3.5 w-3.5 text-cyanBrand" />
            )}
            <span className="max-w-[130px] truncate">
              {activeAccount?.display_name || activeAccount?.handle || activeAccount?.slug || 'Cuenta default'}
            </span>
            <ChevronDown className="h-3.5 w-3.5 text-slate-400" />
          </button>

          {dropdownOpen && (
            <div className="animate-fade-in-up absolute right-0 top-full z-30 mt-2 w-64 overflow-hidden rounded-xl border border-borderline bg-elevated shadow-2xl">
              <div className="border-b border-borderline px-3 py-2">
                <p className="font-mono text-[10px] uppercase tracking-wider text-slate-400">
                  Cuentas Aisladas ({accounts.length})
                </p>
              </div>
              <div className="max-h-60 overflow-y-auto p-1.5">
                {accounts.length === 0 ? (
                  <p className="px-2.5 py-2 text-xs text-slate-500">Sin cuentas cargadas aún</p>
                ) : (
                  accounts.map((acc) => {
                    const isAct = acc.is_active !== undefined ? Boolean(acc.is_active) : Boolean(acc.active || acc.slug === activeAccount?.slug);
                    return (
                      <button
                        key={acc.slug}
                        type="button"
                        onClick={() => handleSelect(acc.slug)}
                        className={`flex w-full items-center justify-between gap-2 rounded-lg px-2.5 py-2 text-left text-xs transition ${
                          isAct
                            ? 'bg-cyanBrand/15 text-cyanBrand'
                            : 'text-slate-200 hover:bg-surface'
                        }`}
                      >
                        <div className="min-w-0">
                          <p className="truncate font-semibold">{acc.display_name || acc.slug}</p>
                          <p className="truncate font-mono text-[10px] text-slate-400">
                            {acc.handle ? `@${String(acc.handle).replace(/^@/, '')}` : acc.slug}
                          </p>
                        </div>
                        {isAct && <Check className="h-3.5 w-3.5 shrink-0 text-cyanBrand" />}
                      </button>
                    );
                  })
                )}
              </div>
            </div>
          )}
        </div>

        {/* Live Jobs Pill */}
        <button
          type="button"
          onClick={onOpenJobs}
          className={`flex items-center gap-2 rounded-full border px-3 py-1.5 text-xs font-medium transition ${
            runningJobsCount > 0
              ? 'border-cyanBrand/50 bg-cyanBrand/15 text-cyanBrand shadow-glowCyan'
              : 'border-borderline bg-elevated/90 text-slate-300 hover:border-slate-500 hover:text-white'
          }`}
        >
          <span
            className={`h-2 w-2 rounded-full ${
              runningJobsCount > 0 ? 'animate-pulse bg-cyanBrand' : 'bg-slate-500'
            }`}
          />
          <Activity className="h-3.5 w-3.5" />
          <span className="hidden sm:inline">Jobs</span>
          <span className="font-mono text-[11px] font-semibold">
            {runningJobsCount > 0 ? runningJobsCount : totalJobsCount}
          </span>
        </button>

        {/* Doctor Quick Status Dot */}
        <button
          type="button"
          onClick={onOpenDoctor}
          title={
            doctorHealthy === null
              ? 'Comprobando estado del sistema...'
              : doctorHealthy
                ? 'Doctor OK: dependencias principales listas'
                : 'Doctor: revisa herramientas o sesión de Instagram'
          }
          className="flex items-center gap-1.5 rounded-full border border-borderline bg-elevated/90 px-2.5 py-1.5 text-xs text-slate-300 transition hover:border-slate-500 hover:text-white"
        >
          <span
            className={`h-2 w-2 rounded-full ${
              doctorHealthy === null
                ? 'bg-slate-500'
                : doctorHealthy
                  ? 'bg-emeraldBrand shadow-[0_0_8px_#10B981]'
                  : 'bg-amberBrand shadow-[0_0_8px_#F59E0B]'
            }`}
          />
          <Stethoscope className="h-3.5 w-3.5" />
        </button>
      </div>
    </header>
  );
}
