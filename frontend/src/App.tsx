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
  const [disruptions, setDisruptions] = useState<Disruption[]>([]);

  useEffect(() => {
    Promise.all([
      fetch(`${API}/routes/compare`).then((r) => r.json()),
      fetch(`${API}/disruptions`).then((r) => r.json()),
    ])
      .then(([r, d]) => {
        setRoutes(r);
        setDisruptions(d);
      })
      .catch(() => undefined);
  }, []);

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 p-6 space-y-6">
      <header className="border-b border-slate-800 pb-4 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-indigo-400">TransitFlow · Public Transport Optimizer</h1>
          <p className="text-xs text-slate-400">Timetable Adherence, Crowding Alerts & Route Comparison</p>
        </div>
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

      <section className="rounded-xl border border-slate-800 bg-slate-900 p-5 space-y-3">
        <h2 className="text-base font-semibold">Active Disruption Notices</h2>
        {disruptions.map((d) => (
          <div key={d.id} className="rounded-lg border border-slate-800 bg-slate-950 p-3">
            <span className="text-xs font-bold text-rose-400">{d.severity} · {d.route_code}</span>
            <h3 className="font-medium text-white">{d.title}</h3>
            <p className="text-xs text-slate-400">{d.message}</p>
          </div>
        ))}
      </section>
    </div>
  );
}
