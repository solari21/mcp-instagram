import React, { useState, useEffect, useCallback, useRef } from 'react';
import Sidebar from './components/Sidebar.jsx';
import TopBar from './components/TopBar.jsx';
import JobDrawer from './components/JobDrawer.jsx';
import ToastContainer from './components/Toast.jsx';

import ReelsStudio from './views/ReelsStudio.jsx';
import CoversCarousels from './views/CoversCarousels.jsx';
import RadarView from './views/RadarView.jsx';
import StrategyCopy from './views/StrategyCopy.jsx';
import AnalyticsView from './views/AnalyticsView.jsx';
import AccountsView from './views/AccountsView.jsx';
import DoctorView from './views/DoctorView.jsx';

import { apiFetch, subscribeJobEvents } from './api.js';

function isTerminal(status) {
  return ['completed', 'done', 'succeeded', 'success', 'failed', 'error', 'cancelled'].includes(
    String(status || '').toLowerCase(),
  );
}

export default function App() {
  const [activeView, setActiveView] = useState('reels');
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);

  const [accounts, setAccounts] = useState([]);
  const [activeAccount, setActiveAccount] = useState(null);

  const [jobs, setJobs] = useState([]);
  const [jobDrawerOpen, setJobDrawerOpen] = useState(false);
  const sseCleanups = useRef({});

  const [doctorHealthy, setDoctorHealthy] = useState(null);
  const [toasts, setToasts] = useState([]);
  const mainRef = useRef(null);

  useEffect(() => {
    mainRef.current?.scrollTo({ top: 0, behavior: 'auto' });
    window.scrollTo(0, 0);
  }, [activeView]);

  const dismissToast = useCallback((id) => {
    setToasts((prev) => prev.filter((t) => t.id !== id));
  }, []);

  const pushToast = useCallback(
    (type, title, message) => {
      const id = `${Date.now()}-${Math.random().toString(36).slice(2, 7)}`;
      setToasts((prev) => [...prev.slice(-3), { id, type, title, message }]);
      setTimeout(() => dismissToast(id), 4500);
    },
    [dismissToast],
  );

  const toast = {
    success: (title, message) => pushToast('success', title, message),
    error: (title, message) => pushToast('error', title, message),
    warning: (title, message) => pushToast('warning', title, message),
    info: (title, message) => pushToast('info', title, message),
  };

  const evaluateDoctorHealth = useCallback((doc) => {
    if (!doc || typeof doc !== 'object') {
      setDoctorHealthy(false);
      return;
    }
    const tools = doc.tools || doc.checks || doc.dependencies || {};
    const isToolOk = (entry) => {
      if (entry === true) return true;
      if (entry && typeof entry === 'object') {
        if (typeof entry.available === 'boolean') return entry.available;
        if (typeof entry.ok === 'boolean') return entry.ok;
      }
      return false;
    };
    const requiredReady =
      typeof doc.all_ready === 'boolean'
        ? doc.all_ready && (doc.playwright === undefined ? true : isToolOk(doc.playwright))
        : ['ffmpeg', 'ffprobe', 'hyperframes', 'playwright'].every((key) => {
            const val = tools[key] ?? doc[key];
            return val !== undefined ? isToolOk(val) : false;
          });
    setDoctorHealthy(Boolean(requiredReady && doc.session_exists === true));
  }, []);

  const loadAccounts = useCallback(async () => {
    try {
      const data = await apiFetch('/accounts');
      const list = Array.isArray(data) ? data : data?.accounts || data?.items || [];
      setAccounts(list);
      const active =
        list.find((a) => a.is_active || a.active) ||
        (data?.active_slug ? list.find((a) => a.slug === data.active_slug) : null) ||
        list[0] ||
        null;
      setActiveAccount(active);
    } catch {
      // Backend might be booting
    }
  }, []);

  useEffect(() => {
    loadAccounts();
    apiFetch('/doctor')
      .then(evaluateDoctorHealth)
      .catch(() => setDoctorHealthy(false));

    return () => {
      Object.values(sseCleanups.current).forEach((fn) => fn && fn());
    };
  }, [loadAccounts, evaluateDoctorHealth]);

  const handleActivateAccount = async (slug) => {
    try {
      await apiFetch(`/accounts/${encodeURIComponent(slug)}/activate`, { method: 'POST' });
      await loadAccounts();
      toast.success('Cuenta activada', `Espacio aislado "${slug}" en uso.`);
    } catch (err) {
      toast.error('No se pudo activar la cuenta', err.message);
    }
  };

  const handleStartJob = useCallback(
    (jobId, meta = {}) => {
      if (!jobId) return;
      const now = new Date().toISOString();
      setJobs((prev) => {
        const exists = prev.some((j) => j.id === jobId);
        if (exists) return prev;
        return [
          {
            id: jobId,
            title: meta.title || `Job ${String(jobId).slice(0, 8)}`,
            kind: meta.kind || meta.type || 'task',
            type: meta.type || meta.kind || 'task',
            status: 'running',
            progress: 5,
            stage: meta.stage || 'Iniciando...',
            logs: [],
            created_at: now,
            updated_at: now,
          },
          ...prev,
        ];
      });
      setJobDrawerOpen(true);

      if (sseCleanups.current[jobId]) {
        sseCleanups.current[jobId]();
      }
      sseCleanups.current[jobId] = subscribeJobEvents(
        jobId,
        (payload) => {
          setJobs((prev) =>
            prev.map((j) => {
              if (j.id !== jobId) return j;
              const incomingLogs = Array.isArray(payload.logs)
                ? payload.logs
                : payload.log || payload.message
                  ? [...(j.logs || []), payload.log || payload.message]
                  : j.logs || [];
              return {
                ...j,
                ...payload,
                id: jobId,
                logs: incomingLogs,
                updated_at: new Date().toISOString(),
              };
            }),
          );
        },
        (finalPayload) => {
          delete sseCleanups.current[jobId];
          const ok = !['failed', 'error', 'cancelled'].includes(String(finalPayload?.status || '').toLowerCase());
          if (ok) {
            toast.success('Trabajo completado', meta.title || jobId);
          } else {
            toast.error('Trabajo fallido', finalPayload?.error || meta.title || jobId);
          }
        },
        () => {
          delete sseCleanups.current[jobId];
        },
      );
    },
    [pushToast],
  );

  const handleClearCompletedJobs = () => {
    setJobs((prev) => prev.filter((j) => !isTerminal(j.status)));
  };

  const runningJobsCount = jobs.filter((j) => !isTerminal(j.status)).length;

  return (
    <div className="flex h-screen overflow-hidden bg-canvas text-slate-100">
      <Sidebar
        activeView={activeView}
        onSelect={setActiveView}
        collapsed={sidebarCollapsed}
        onToggleCollapse={() => setSidebarCollapsed((c) => !c)}
      />

      <div className="flex min-w-0 flex-1 flex-col overflow-hidden">
        <TopBar
          activeView={activeView}
          accounts={accounts}
          activeAccount={activeAccount}
          onActivateAccount={handleActivateAccount}
          runningJobsCount={runningJobsCount}
          totalJobsCount={jobs.length}
          onOpenJobs={() => setJobDrawerOpen(true)}
          doctorHealthy={doctorHealthy}
          onOpenDoctor={() => setActiveView('doctor')}
        />

        <main ref={mainRef} className="flex-1 overflow-y-auto px-5 py-6 lg:px-7">
          <div className="mx-auto max-w-[1440px]">
            {activeView === 'reels' && (
              <ReelsStudio onStartJob={handleStartJob} jobs={jobs} toast={toast} />
            )}
            {activeView === 'covers' && (
              <CoversCarousels onStartJob={handleStartJob} jobs={jobs} toast={toast} />
            )}
            {activeView === 'radar' && (
              <RadarView onStartJob={handleStartJob} jobs={jobs} toast={toast} />
            )}
            {activeView === 'strategy' && <StrategyCopy toast={toast} />}
            {activeView === 'analytics' && <AnalyticsView toast={toast} />}
            {activeView === 'accounts' && (
              <AccountsView
                accounts={accounts}
                activeAccount={activeAccount}
                onRefreshAccounts={loadAccounts}
                onActivateAccount={handleActivateAccount}
                toast={toast}
              />
            )}
            {activeView === 'doctor' && (
              <DoctorView onDoctorLoaded={evaluateDoctorHealth} toast={toast} />
            )}
          </div>
        </main>
      </div>

      <JobDrawer
        open={jobDrawerOpen}
        onClose={() => setJobDrawerOpen(false)}
        jobs={jobs}
        onClearCompleted={handleClearCompletedJobs}
      />
      <ToastContainer toasts={toasts} onDismiss={dismissToast} />
    </div>
  );
}
