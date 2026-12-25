import React from 'react';

const VARIANT_CLASSES = {
  cyan: 'border-cyanBrand/35 bg-cyanBrand/10 text-cyanBrand',
  amber: 'border-amberBrand/35 bg-amberBrand/10 text-amber-300',
  emerald: 'border-emeraldBrand/35 bg-emeraldBrand/10 text-emerald-300',
  coral: 'border-coralBrand/35 bg-coralBrand/10 text-orange-300',
  rose: 'border-roseBrand/35 bg-roseBrand/10 text-rose-300',
  slate: 'border-borderline bg-elevated text-slate-300',
};

export default function Badge({ children, variant = 'slate', mono = false, className = '', icon: Icon }) {
  const colors = VARIANT_CLASSES[variant] || VARIANT_CLASSES.slate;
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-[11px] font-medium tracking-wide ${
        mono ? 'font-mono' : ''
      } ${colors} ${className}`}
    >
      {Icon && <Icon className="h-3 w-3 shrink-0" />}
      {children}
    </span>
  );
}
