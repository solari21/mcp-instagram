"""
web/backend/jobs.py - Gestor en memoria thread-safe de trabajos en segundo plano con SSE.

Soporta tareas largas (yt-dlp, edge-tts, faster-whisper, mezcla FFmpeg con ducking,
build/render HyperFrames, renderizado de carruseles PNG y escaneo en vivo del radar).
Emite eventos SSE limpios: `progress`, `done`, `error` y heartbeat de keepalive.
"""

from __future__ import annotations

import asyncio
import json
import threading
import traceback
import uuid
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, AsyncIterator, Callable, Deque, Dict, List, Optional, Tuple
from zoneinfo import ZoneInfo

try:
    _MADRID_TZ = ZoneInfo("Europe/Madrid")
except Exception:
    _MADRID_TZ = None

VALID_STATUSES = ("queued", "running", "completed", "failed")
TERMINAL_STATUSES = ("completed", "failed")


def now_madrid_iso() -> str:
    """Devuelve timestamp ISO 8601 en zona horaria Europe/Madrid con fallback seguro."""
    if _MADRID_TZ is not None:
        return datetime.now(_MADRID_TZ).isoformat(timespec="seconds")
    return datetime.now().isoformat(timespec="seconds")


def format_sse_event(event_name: str, payload: Dict[str, Any]) -> str:
    """Serializa un evento SSE conforme a text/event-stream."""
    data = json.dumps(payload, ensure_ascii=False, default=str)
    return f"event: {event_name}\ndata: {data}\n\n"


@dataclass
class JobRecord:
    """Estado mutable de un trabajo asíncrono."""

    id: str
    kind: str
    title: str
    status: str = "queued"
    progress: int = 0
    message: str = "En cola"
    logs: Deque[str] = field(default_factory=lambda: deque(maxlen=200))
    result: Any = None
    error: Optional[str] = None
    created_at: str = field(default_factory=now_madrid_iso)
    updated_at: str = field(default_factory=now_madrid_iso)
    _seq: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "kind": self.kind,
            "title": self.title,
            "status": self.status,
            "progress": max(0, min(100, int(self.progress))),
            "message": self.message,
            "logs": list(self.logs),
            "result": self.result,
            "error": self.error,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }


class JobReporter:
    """Interfaz liviana entregada al worker para reportar progreso y logs."""

    def __init__(self, manager: "JobManager", job_id: str) -> None:
        self._manager = manager
        self.job_id = job_id

    def update(self, progress: int, message: str = "", log: Optional[str] = None) -> None:
        self._manager.update_job(self.job_id, progress=progress, message=message, log=log)

    def log(self, line: str) -> None:
        self._manager.append_log(self.job_id, line)


class JobManager:
    """Gestor thread-safe de trabajos y suscriptores SSE con límite de retención."""

    def __init__(
        self,
        max_finished_jobs: int = 100,
        max_log_lines: int = 200,
        max_workers: int = 4,
    ) -> None:
        self._lock = threading.RLock()
        self._max_finished_jobs = max(10, int(max_finished_jobs))
        self._max_log_lines = max(20, int(max_log_lines))
        self._seq_counter = 0
        self._executor = ThreadPoolExecutor(
            max_workers=max(1, int(max_workers)),
            thread_name_prefix="ig_studio_job",
        )
        self._jobs: Dict[str, JobRecord] = {}
        self._subscribers: Dict[str, List[Tuple[asyncio.AbstractEventLoop, asyncio.Queue[Dict[str, Any]]]]] = {}

    def _prune_finished_locked(self) -> None:
        finished = [j for j in self._jobs.values() if j.status in TERMINAL_STATUSES]
        if len(finished) <= self._max_finished_jobs:
            return
        finished.sort(key=lambda rec: rec._seq)
        overflow = len(finished) - self._max_finished_jobs
        for rec in finished[:overflow]:
            if not self._subscribers.get(rec.id):
                self._jobs.pop(rec.id, None)
                self._subscribers.pop(rec.id, None)

    def _publish_locked(self, job_id: str, event_name: str, snapshot: Dict[str, Any]) -> None:
        subs = self._subscribers.get(job_id)
        if not subs:
            return
        packet = {"event": event_name, "data": snapshot}
        alive: List[Tuple[asyncio.AbstractEventLoop, asyncio.Queue[Dict[str, Any]]]] = []
        for loop, queue in subs:
            if loop.is_closed():
                continue
            try:
                def _enqueue(q: asyncio.Queue[Dict[str, Any]] = queue, p: Dict[str, Any] = packet) -> None:
                    if q.full():
                        try:
                            q.get_nowait()
                        except asyncio.QueueEmpty:
                            pass
                    try:
                        q.put_nowait(p)
                    except asyncio.QueueFull:
                        pass

                loop.call_soon_threadsafe(_enqueue)
                alive.append((loop, queue))
            except RuntimeError:
                continue
        if alive:
            self._subscribers[job_id] = alive
        else:
            self._subscribers.pop(job_id, None)

    def create_job(self, kind: str, title: str, initial_message: str = "En cola") -> JobRecord:
        job_id = uuid.uuid4().hex[:12]
        now = now_madrid_iso()
        rec = JobRecord(
            id=job_id,
            kind=kind,
            title=title,
            status="queued",
            progress=0,
            message=initial_message,
            logs=deque(maxlen=self._max_log_lines),
            created_at=now,
            updated_at=now,
        )
        rec.logs.append(f"[{now}] Trabajo creado: {title}")
        with self._lock:
            self._seq_counter += 1
            rec._seq = self._seq_counter
            self._jobs[job_id] = rec
            self._prune_finished_locked()
        return rec

    def get_job(self, job_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            rec = self._jobs.get(job_id)
            return rec.to_dict() if rec is not None else None

    def list_jobs(self, limit: int = 50, kind: Optional[str] = None) -> List[Dict[str, Any]]:
        with self._lock:
            items = list(self._jobs.values())
            if kind:
                items = [j for j in items if j.kind == kind]
            items.sort(key=lambda rec: rec._seq, reverse=True)
            return [j.to_dict() for j in items[: max(1, min(limit, 200))]]

    def append_log(self, job_id: str, line: str) -> None:
        text = str(line or "").strip()
        if not text:
            return
        with self._lock:
            rec = self._jobs.get(job_id)
            if rec is None:
                return
            ts = now_madrid_iso()
            rec.logs.append(f"[{ts}] {text}")
            rec.updated_at = ts
            if rec.status in TERMINAL_STATUSES:
                return
            snap = rec.to_dict()
            self._publish_locked(job_id, "progress", snap)

    def update_job(
        self,
        job_id: str,
        *,
        status: Optional[str] = None,
        progress: Optional[int] = None,
        message: Optional[str] = None,
        log: Optional[str] = None,
        result: Any = None,
        error: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        with self._lock:
            rec = self._jobs.get(job_id)
            if rec is None:
                return None
            if rec.status in TERMINAL_STATUSES:
                return rec.to_dict()
            if status in VALID_STATUSES:
                rec.status = status
            if progress is not None:
                rec.progress = max(0, min(100, int(progress)))
            if message:
                rec.message = str(message)
            ts = now_madrid_iso()
            rec.updated_at = ts
            if log:
                rec.logs.append(f"[{ts}] {log}")
            elif message and rec.status != "queued":
                rec.logs.append(f"[{ts}] {message}")
            if result is not None:
                rec.result = result
            if error is not None:
                rec.error = str(error)
            snap = rec.to_dict()
            if rec.status == "completed":
                event_name = "done"
                self._prune_finished_locked()
            elif rec.status == "failed":
                event_name = "error"
                self._prune_finished_locked()
            else:
                event_name = "progress"
            self._publish_locked(job_id, event_name, snap)
            return snap

    def submit(
        self,
        kind: str,
        title: str,
        worker_fn: Callable[[JobReporter], Any],
    ) -> Dict[str, Any]:
        """Crea un trabajo y lo ejecuta en un hilo daemon reportando eventos SSE."""
        rec = self.create_job(kind=kind, title=title)
        reporter = JobReporter(self, rec.id)

        def _runner() -> None:
            self.update_job(rec.id, status="running", progress=5, message="Iniciando tarea...")
            try:
                outcome = worker_fn(reporter)
                if isinstance(outcome, dict) and outcome.get("ok") is False:
                    err_msg = str(outcome.get("error") or "La tarea devolvió un error.")
                    self.update_job(
                        rec.id,
                        status="failed",
                        progress=100,
                        message=err_msg,
                        error=err_msg,
                        result=outcome,
                        log=f"ERROR: {err_msg}",
                    )
                    return
                self.update_job(
                    rec.id,
                    status="completed",
                    progress=100,
                    message="Completado",
                    result=outcome,
                    log="Tarea completada correctamente.",
                )
            except Exception as exc:
                err_text = str(exc) or exc.__class__.__name__
                tb_tail = traceback.format_exc().splitlines()[-3:]
                self.update_job(
                    rec.id,
                    status="failed",
                    progress=100,
                    message=f"Error: {err_text}",
                    error=err_text,
                    log=" | ".join(tb_tail),
                )

        self._executor.submit(_runner)
        return rec.to_dict()

    async def subscribe_sse(
        self,
        job_id: str,
        heartbeat_seconds: float = 15.0,
    ) -> AsyncIterator[str]:
        """Generador asíncrono de eventos SSE para `/api/jobs/{job_id}/events`."""
        loop = asyncio.get_running_loop()
        queue: asyncio.Queue[Dict[str, Any]] = asyncio.Queue(maxsize=256)

        with self._lock:
            rec = self._jobs.get(job_id)
            if rec is None:
                yield format_sse_event("error", {"id": job_id, "status": "failed", "error": "Trabajo no encontrado."})
                return
            initial = rec.to_dict()
            if rec.status == "completed":
                yield format_sse_event("done", initial)
                return
            if rec.status == "failed":
                yield format_sse_event("error", initial)
                return
            self._subscribers.setdefault(job_id, []).append((loop, queue))

        yield format_sse_event("progress", initial)
        try:
            while True:
                try:
                    packet = await asyncio.wait_for(queue.get(), timeout=heartbeat_seconds)
                except asyncio.TimeoutError:
                    yield ": heartbeat\n\n"
                    continue
                event_name = packet["event"]
                data = packet["data"]
                yield format_sse_event(event_name, data)
                if event_name in ("done", "error"):
                    break
        finally:
            with self._lock:
                subs = self._subscribers.get(job_id, [])
                filtered = [(lp, q) for lp, q in subs if q is not queue]
                if filtered:
                    self._subscribers[job_id] = filtered
                else:
                    self._subscribers.pop(job_id, None)


job_manager = JobManager(max_finished_jobs=100, max_log_lines=200)
