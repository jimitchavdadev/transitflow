import { useEffect, useState } from 'react';

interface RouteMetric {
  route_code: string;
  route_name: string;
  corridor: string;
  on_time_pct: number;
  avg_load_pct: number;
  avg_delay_sec: number;
  crowding_alerts: number;
}

interface TelemetryPoint {
  id: number;
  route_code: string;
  vehicle_id: string;
  latitude: number;
  longitude: number;
  speed_kmh: number;
  passenger_count: number;
  capacity: number;
  crowding_alert: boolean;
  schedule_delay_sec: number;
  recorded_at: string;
}

interface Disruption {
  id: number;
  route_code: string;
  severity: string;
  title: string;
  message: string;
}

const API = 'http://127.0.0.1:14104/api/v1';

export function App() {
  const [routes, setRoutes] = useState<RouteMetric[]>([]);
  const [telemetry, setTelemetry] = useState<TelemetryPoint[]>([]);
  const [disruptions, setDisruptions] = useState<Disruption[]>([]);
  const [playbackIdx, setPlaybackIdx] = useState(0);
  const [statusMsg, setStatusMsg] = useState('');

  const [routeCode, setRouteCode] = useState('R-38');
  const [vehicleId, setVehicleId] = useState('BUS-3809');
  const [passengers, setPassengers] = useState(56);
  const [delaySec, setDelaySec] = useState(140);

  const [disTitle, setDisTitle] = useState('');
  const [disMsg, setDisMsg] = useState('');
  const [disSeverity, setDisSeverity] = useState('MODERATE');

  async function loadAll() {
    try {
      const [r, t, d] = await Promise.all([
        fetch(`${API}/routes/compare`).then((res) => res.json()),
        fetch(`${API}/telemetry`).then((res) => res.json()),
        fetch(`${API}/disruptions`).then((res) => res.json()),
      ]);
      setRoutes(r);
      setTelemetry(t);
      setDisruptions(d);
    } catch {
      // ignore initial offline state
    }
  }

  useEffect(() => {
    void loadAll();
  }, []);

  async function submitTelemetry(e: React.FormEvent) {
    e.preventDefault();
    const res = await fetch(`${API}/telemetry`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        route_code: routeCode,
        vehicle_id: vehicleId,
        latitude: 37.782,
        longitude: -122.425,
        passenger_count: Number(passengers),
        schedule_delay_sec: Number(delaySec),
      }),
    });
    const out = await res.json();
    setStatusMsg(out.crowding_alert ? `Crowding alert triggered for ${vehicleId}!` : `Telemetry recorded for ${vehicleId}`);
    await loadAll();
  }

  async function submitDisruption(e: React.FormEvent) {
    e.preventDefault();
    if (!disTitle.trim()) return;
    await fetch(`${API}/disruptions`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ route_code: routeCode, severity: disSeverity, title: disTitle, message: disMsg }),
    });
    setDisTitle('');
    setDisMsg('');
    setStatusMsg('Disruption notice published');
    await loadAll();
  }

  const activePoint = telemetry[playbackIdx] ?? null;

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 p-6 space-y-6">
      <header className="border-b border-slate-800 pb-4 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-indigo-400">TransitFlow · Public Transport Optimizer</h1>
          <p className="text-xs text-slate-400">Timetable Adherence, Crowding Alerts, Route Playback &amp; Disruption Notices</p>
        </div>
        {statusMsg && (
          <span className="rounded-full bg-indigo-950 border border-indigo-700 px-3 py-1 text-xs font-semibold text-indigo-300">
            {statusMsg}
          </span>
        )}
      </header>

      <section className="grid gap-4 md:grid-cols-3">
        {routes.map((r) => (
          <article key={r.route_code} className="rounded-xl border border-slate-800 bg-slate-900 p-4 space-y-2">
            <div className="flex items-center justify-between">
              <span className="font-mono text-xs font-bold text-indigo-300">{r.route_code}</span>
              <span className="text-xs text-emerald-400 font-semibold">{r.on_time_pct}% On-Time</span>
            </div>
            <h2 className="font-semibold text-white">{r.route_name}</h2>
            <p className="text-xs text-slate-400">{r.corridor}</p>
            <div className="grid grid-cols-3 gap-2 pt-2 border-t border-slate-800 text-xs">
              <div><span className="text-slate-400 block">Load</span><strong>{r.avg_load_pct}%</strong></div>
              <div><span className="text-slate-400 block">Delay</span><strong>{r.avg_delay_sec}s</strong></div>
              <div><span className="text-slate-400 block">Crowding</span><strong className="text-amber-400">{r.crowding_alerts}</strong></div>
            </div>
          </article>
        ))}
      </section>

      <div className="grid gap-4 md:grid-cols-2">
        <section className="rounded-xl border border-slate-800 bg-slate-900 p-5 space-y-3">
          <h2 className="text-base font-semibold">Vehicle Route Playback ({telemetry.length} samples)</h2>
          {telemetry.length > 0 && (
            <input
              type="range"
              min={0}
              max={telemetry.length - 1}
              value={playbackIdx}
              onChange={(e) => setPlaybackIdx(Number(e.target.value))}
              className="w-full"
            />
          )}
          {activePoint ? (
            <div className="rounded-lg border border-slate-800 bg-slate-950 p-3 text-xs space-y-1">
              <div className="flex justify-between font-bold">
                <span>{activePoint.vehicle_id} ({activePoint.route_code})</span>
                <span className={activePoint.crowding_alert ? 'text-rose-400' : 'text-emerald-400'}>
                  {activePoint.crowding_alert ? 'CROWDING ALERT' : 'NOMINAL'}
                </span>
              </div>
              <div className="text-slate-400">
                Coords: {activePoint.latitude.toFixed(4)}, {activePoint.longitude.toFixed(4)} · Speed: {activePoint.speed_kmh} km/h
              </div>
              <div>
                Load: {activePoint.passenger_count}/{activePoint.capacity} · Delay: {activePoint.schedule_delay_sec}s
              </div>
            </div>
          ) : (
            <p className="text-xs text-slate-400">No telemetry samples recorded yet.</p>
          )}

          <form onSubmit={submitTelemetry} className="pt-3 border-t border-slate-800 grid grid-cols-2 gap-2 text-xs">
            <select value={routeCode} onChange={(e) => setRouteCode(e.target.value)} className="bg-slate-950 border border-slate-700 rounded p-2">
              {routes.map((r) => (
                <option key={r.route_code} value={r.route_code}>{r.route_code} — {r.route_name}</option>
              ))}
            </select>
            <input value={vehicleId} onChange={(e) => setVehicleId(e.target.value)} placeholder="Vehicle ID" className="bg-slate-950 border border-slate-700 rounded p-2" />
            <input type="number" value={passengers} onChange={(e) => setPassengers(Number(e.target.value))} placeholder="Passengers" className="bg-slate-950 border border-slate-700 rounded p-2" />
            <input type="number" value={delaySec} onChange={(e) => setDelaySec(Number(e.target.value))} placeholder="Delay (s)" className="bg-slate-950 border border-slate-700 rounded p-2" />
            <button type="submit" className="col-span-2 bg-indigo-600 hover:bg-indigo-500 text-white rounded p-2 font-semibold">
              Ingest Vehicle Telemetry
            </button>
          </form>
        </section>

        <section className="rounded-xl border border-slate-800 bg-slate-900 p-5 space-y-3">
          <h2 className="text-base font-semibold">Active Disruption Notices ({disruptions.length})</h2>
          {disruptions.map((d) => (
            <div key={d.id} className="rounded-lg border border-slate-800 bg-slate-950 p-3">
              <span className="text-xs font-bold text-rose-400">{d.severity} · {d.route_code}</span>
              <h3 className="font-medium text-white">{d.title}</h3>
              <p className="text-xs text-slate-400">{d.message}</p>
            </div>
          ))}
          <form onSubmit={submitDisruption} className="pt-3 border-t border-slate-800 space-y-2 text-xs">
            <div className="flex gap-2">
              <select value={disSeverity} onChange={(e) => setDisSeverity(e.target.value)} className="bg-slate-950 border border-slate-700 rounded p-2">
                <option value="MODERATE">MODERATE</option>
                <option value="HIGH">HIGH</option>
                <option value="CRITICAL">CRITICAL</option>
              </select>
              <input value={disTitle} onChange={(e) => setDisTitle(e.target.value)} placeholder="Disruption title" className="flex-1 bg-slate-950 border border-slate-700 rounded p-2" />
            </div>
            <input value={disMsg} onChange={(e) => setDisMsg(e.target.value)} placeholder="Details" className="w-full bg-slate-950 border border-slate-700 rounded p-2" />
            <button type="submit" className="w-full bg-rose-600 hover:bg-rose-500 text-white rounded p-2 font-semibold">
              Publish Disruption Notice
            </button>
          </form>
        </section>
      </div>
    </div>
  );
}
