/**
 * API & SSE helper for MCP Instagram Studio (FastAPI backend on /api).
 */

const API_BASE = '/api';

export async function apiFetch(path, options = {}) {
  const url = path.startsWith('http') || path.startsWith('/api') ? path : `${API_BASE}${path}`;
  const isFormData = options.body instanceof FormData;
  const headers = {
    ...(isFormData ? {} : { 'Content-Type': 'application/json' }),
    ...(options.headers || {}),
  };

  const config = {
    ...options,
    headers,
  };

  if (options.body && typeof options.body === 'object' && !isFormData && !(options.body instanceof Blob)) {
    config.body = JSON.stringify(options.body);
  }

  const res = await fetch(url, config);
  const contentType = res.headers.get('content-type') || '';

  if (!res.ok) {
    let errMsg = `HTTP ${res.status}`;
    try {
      if (contentType.includes('application/json')) {
        const errJson = await res.json();
        errMsg = errJson.detail || errJson.error || errJson.message || errMsg;
      } else {
        const txt = await res.text();
        if (txt) errMsg = txt.slice(0, 300);
      }
    } catch {
      // ignore parse error
    }
    const err = new Error(typeof errMsg === 'string' ? errMsg : JSON.stringify(errMsg));
    err.status = res.status;
    throw err;
  }

  if (contentType.includes('application/json')) {
    return res.json();
  }
  return res.text();
}

/**
 * Subscribe to a backend SSE job stream (`/api/jobs/{jobId}/events` with fallback).
 * Calls `onUpdate(jobPayload)` on every message and returns a cleanup function.
 */
export function subscribeJobEvents(jobId, onUpdate, onDone, onError) {
  if (!jobId) return () => {};
  const es = new EventSource(`${API_BASE}/jobs/${encodeURIComponent(jobId)}/events`);
  let closed = false;

  const closeStream = () => {
    if (!closed) {
      closed = true;
      es.close();
    }
  };

  const parseChunk = (raw) => {
    if (!raw) return null;
    try {
      return typeof raw === 'string' ? JSON.parse(raw) : raw;
    } catch {
      return null;
    }
  };

  const handlePayload = (raw) => {
    const data = parseChunk(raw);
    if (!data) return;
    if (onUpdate) onUpdate(data);
    const status = String(data?.status || '').toLowerCase();
    if (['completed', 'done', 'succeeded', 'success', 'failed', 'error', 'cancelled'].includes(status)) {
      if (!closed) {
        closeStream();
        if (onDone) onDone(data);
      }
    }
  };

  const handleTerminalEvent = (raw, fallbackStatus) => {
    if (closed) return;
    const parsed = parseChunk(raw);
    const payload = parsed && typeof parsed === 'object'
      ? { ...parsed, status: parsed.status || fallbackStatus }
      : { status: fallbackStatus };
    if (onUpdate) onUpdate(payload);
    closeStream();
    if (onDone) onDone(payload);
  };

  es.onmessage = (ev) => handlePayload(ev.data);
  es.addEventListener('progress', (ev) => handlePayload(ev.data));
  es.addEventListener('log', (ev) => handlePayload(ev.data));
  es.addEventListener('done', (ev) => handleTerminalEvent(ev.data, 'completed'));
  es.addEventListener('completed', (ev) => handleTerminalEvent(ev.data, 'completed'));
  es.addEventListener('failed', (ev) => handleTerminalEvent(ev.data, 'failed'));
  es.addEventListener('error', (ev) => {
    if (closed) return;
    if (ev?.data) {
      handleTerminalEvent(ev.data, 'failed');
      return;
    }
    closeStream();
    if (onError) onError(new Error('Conexión SSE cerrada'));
  });

  return () => {
    closeStream();
  };
}

/**
 * Normalize a backend media/asset URL for <img>, <audio>, <video>, or <a download>.
 */
export function resolveMediaUrl(itemOrPath) {
  if (!itemOrPath) return null;
  const raw = typeof itemOrPath === 'string'
    ? itemOrPath
    : itemOrPath.media_url || itemOrPath.url || itemOrPath.download_url || itemOrPath.output_path || itemOrPath.path || '';
  if (!raw || typeof raw !== 'string') return null;
  if (
    raw.startsWith('http://') ||
    raw.startsWith('https://') ||
    raw.startsWith('/api/') ||
    raw.startsWith('data:') ||
    raw.startsWith('blob:')
  ) {
    return raw;
  }
  return null;
}

export function formatBytes(bytes) {
  const num = Number(bytes);
  if (!Number.isFinite(num) || num <= 0) return '—';
  if (num < 1024) return `${num} B`;
  if (num < 1024 * 1024) return `${(num / 1024).toFixed(1)} KB`;
  return `${(num / (1024 * 1024)).toFixed(2)} MB`;
}

export function formatNumber(val) {
  const num = Number(val);
  if (!Number.isFinite(num)) return '—';
  if (num >= 1_000_000) return `${(num / 1_000_000).toFixed(1)}M`;
  if (num >= 1_000) return `${(num / 1_000).toFixed(1)}K`;
  return new Intl.NumberFormat('es-ES').format(Math.round(num));
}

export function formatDateTime(iso) {
  if (!iso) return '—';
  try {
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return String(iso);
    return new Intl.DateTimeFormat('es-ES', {
      timeZone: 'Europe/Madrid',
      day: '2-digit',
      month: 'short',
      hour: '2-digit',
      minute: '2-digit',
    }).format(d);
  } catch {
    return String(iso);
  }
}

export async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    const ta = document.createElement('textarea');
    ta.value = text;
    document.body.appendChild(ta);
    ta.select();
    const ok = document.execCommand('copy');
    document.body.removeChild(ta);
    return ok;
  }
}
