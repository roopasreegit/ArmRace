import { useState, useEffect, useCallback, useRef } from "react";
import { startBatch, getStatus, getBanditState, getMetrics, getAuditLog } from "./api";
import RunControls from "./components/RunControls";
import StatCards from "./components/StatCards";
import BanditChart from "./components/BanditChart";
import CaseFeed from "./components/CaseFeed";
import AuditTable from "./components/AuditTable";

const POLL_INTERVAL_MS = 1200;

export default function App() {
  const [status, setStatus] = useState({ status: "idle", processed: 0, total: 0, error: null });
  const [banditState, setBanditState] = useState({});
  const [metrics, setMetrics] = useState(null);
  const [auditLog, setAuditLog] = useState([]);
  const [errorMsg, setErrorMsg] = useState(null);
  const pollRef = useRef(null);

  const pollOnce = useCallback(async () => {
    try {
      const [s, b, m, a] = await Promise.all([
        getStatus(),
        getBanditState(),
        getMetrics(),
        getAuditLog(),
      ]);
      setStatus(s);
      setBanditState(b);
      setMetrics(m);
      setAuditLog(a);
    } catch (e) {
      // Backend likely not running yet — surface it once, don't spam.
      setErrorMsg("Can't reach the backend at http://127.0.0.1:8000 — is it running?");
    }
  }, []);

  useEffect(() => {
    pollOnce();
    pollRef.current = setInterval(pollOnce, POLL_INTERVAL_MS);
    return () => clearInterval(pollRef.current);
  }, [pollOnce]);

  const handleRun = async (limit, maxRealLinks) => {
    setErrorMsg(null);
    try {
      await startBatch(limit, maxRealLinks);
      pollOnce();
    } catch (e) {
      setErrorMsg(e.message);
    }
  };

  return (
    <div className="min-h-screen px-6 py-8 max-w-6xl mx-auto">
      <RunControls
        status={status.status}
        processed={status.processed}
        total={status.total}
        running={status.status === "running"}
        onRun={handleRun}
      />

      {errorMsg && (
        <div className="mb-6 px-4 py-3 rounded-md border border-[var(--color-voice)] text-[var(--color-voice)] text-sm">
          {errorMsg}
        </div>
      )}

      <div className="mb-6">
        <StatCards metrics={metrics} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-6">
        <div className="lg:col-span-2">
          <BanditChart banditState={banditState} />
        </div>
        <div>
          <CaseFeed auditLog={auditLog} />
        </div>
      </div>

      <AuditTable auditLog={auditLog} />
    </div>
  );
}
