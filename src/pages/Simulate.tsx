import { useState } from 'react';
import type { FormEvent } from 'react';
import { Plane, Utensils, Zap, Car, ArrowRight } from 'lucide-react';
import { simulateApi } from '../api/client';
import type { SimulationResult } from '../types';
import styles from './Simulate.module.css';

type Tab = 'flight' | 'diet' | 'energy' | 'transport';

const TABS: { id: Tab; label: string; icon: typeof Plane }[] = [
  { id: 'flight',    label: 'Flight swap',    icon: Plane },
  { id: 'diet',      label: 'Diet change',    icon: Utensils },
  { id: 'energy',    label: 'Energy cut',     icon: Zap },
  { id: 'transport', label: 'Transport swap', icon: Car },
];

function ResultPanel({ r }: { r: SimulationResult }) {
  const saved = r.savings_kg >= 0;
  return (
    <div className={styles.resultPanel}>
      <div className={styles.resultRow}>
        <div>
          <p className="section-label">Before</p>
          <div className={styles.rVal} style={{ color: 'var(--danger)' }}>{r.current_co2_kg.toFixed(1)} kg</div>
        </div>
        <ArrowRight size={20} style={{ color: 'var(--text-3)', marginTop: '1.3rem' }} />
        <div>
          <p className="section-label">After</p>
          <div className={styles.rVal} style={{ color: 'var(--leaf)' }}>{r.projected_co2_kg.toFixed(1)} kg</div>
        </div>
        <div>
          <p className="section-label">{saved ? 'Saved' : 'Added'}</p>
          <div className={styles.rVal} style={{ color: saved ? 'var(--leaf)' : 'var(--danger)' }}>
            {saved ? '-' : '+'}{Math.abs(r.savings_kg).toFixed(1)} kg
          </div>
        </div>
        <div>
          <p className="section-label">Reduction</p>
          <div className={styles.rVal} style={{ color: 'var(--sky)' }}>
            {r.savings_pct.toFixed(1)}%
          </div>
        </div>
      </div>
    </div>
  );
}

export default function Simulate() {
  const [tab, setTab] = useState<Tab>('flight');
  const [result, setResult] = useState<SimulationResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  // flight state
  const [fFlights, setFFlights] = useState('4');
  const [fDist, setFDist] = useState('3000');
  const [fFromHaul, setFFromHaul] = useState('long');
  const [fTo, setFTo] = useState('train');

  // diet state (simple)
  const [dCurrent, setDCurrent] = useState('{"beef": 2, "chicken": 3}');
  const [dNew, setDNew] = useState('{"beef": 0, "chicken": 3, "legumes": 2}');

  // energy state
  const [eKwh, setEKwh] = useState('300');
  const [ePct, setEPct] = useState('0.2');

  // transport state
  const [tDist, setTDist] = useState('80');
  const [tFrom, setTFrom] = useState('car');
  const [tTo, setTTo] = useState('metro');

  const run = async (e: FormEvent, payload: unknown, fn: (p: unknown) => ReturnType<typeof simulateApi.flightSwap>) => {
    e.preventDefault(); setError(''); setLoading(true); setResult(null);
    try {
      const { data } = await fn(payload);
      setResult(data);
    } catch { setError('Simulation failed. Check your inputs.'); }
    finally { setLoading(false); }
  };

  const submitBtn = <button className="btn btn-primary" disabled={loading}>{loading ? 'Simulating…' : 'Run simulation'}</button>;

  return (
    <div className="page-wrapper">
      <p className="section-label">Impact Simulator</p>
      <h2 className={styles.title}>What if…?</h2>
      <p className={styles.sub}>Model the CO₂ impact of lifestyle changes before committing to them.</p>

      <div className={styles.tabRow}>
        {TABS.map(({ id, icon: Icon, label }) => (
          <button
            key={id}
            className={`${styles.tabBtn} ${tab === id ? styles.tabActive : ''}`}
            onClick={() => { setTab(id); setResult(null); setError(''); }}
          >
            <Icon size={14} />{label}
          </button>
        ))}
      </div>

      <div className={`card ${styles.formCard}`}>
        {tab === 'flight' && (
          <form onSubmit={e => run(e, { n_flights: +fFlights, distance_km: +fDist, from_haul: fFromHaul, to_alternative: fTo }, simulateApi.flightSwap)}>
            <div className="field-row" style={{ marginBottom: '1rem' }}>
              <div className="field"><label>Number of flights</label><input type="number" min="0" value={fFlights} onChange={e => setFFlights(e.target.value)} /></div>
              <div className="field"><label>Avg distance (km)</label><input type="number" min="0" value={fDist} onChange={e => setFDist(e.target.value)} /></div>
            </div>
            <div className="field-row" style={{ marginBottom: '1.25rem' }}>
              <div className="field"><label>Current haul</label>
                <select value={fFromHaul} onChange={e => setFFromHaul(e.target.value)}>
                  <option value="short">Short</option><option value="medium">Medium</option><option value="long">Long</option>
                </select>
              </div>
              <div className="field"><label>Switch to</label>
                <select value={fTo} onChange={e => setFTo(e.target.value)}>
                  {['train','fewer_flights','short','medium','long'].map(v => <option key={v} value={v}>{v}</option>)}
                </select>
              </div>
            </div>
            {submitBtn}
          </form>
        )}

        {tab === 'diet' && (
          <form onSubmit={e => run(e, { current_food_kg: JSON.parse(dCurrent), new_food_kg: JSON.parse(dNew) }, simulateApi.dietChange)}>
            <div className="field" style={{ marginBottom: '1rem' }}>
              <label>Current weekly diet (JSON kg)</label>
              <textarea rows={3} value={dCurrent} onChange={e => setDCurrent(e.target.value)} style={{ fontFamily: 'var(--font-mono)', fontSize: '0.82rem' }} />
            </div>
            <div className="field" style={{ marginBottom: '1.25rem' }}>
              <label>New weekly diet (JSON kg)</label>
              <textarea rows={3} value={dNew} onChange={e => setDNew(e.target.value)} style={{ fontFamily: 'var(--font-mono)', fontSize: '0.82rem' }} />
            </div>
            {submitBtn}
          </form>
        )}

        {tab === 'energy' && (
          <form onSubmit={e => run(e, { current_kwh: +eKwh, reduction_pct: +ePct }, simulateApi.energyReduction)}>
            <div className="field-row" style={{ marginBottom: '1.25rem' }}>
              <div className="field"><label>Current monthly kWh</label><input type="number" min="0" value={eKwh} onChange={e => setEKwh(e.target.value)} /></div>
              <div className="field"><label>Reduction % (0–1)</label><input type="number" min="0" max="1" step="0.05" value={ePct} onChange={e => setEPct(e.target.value)} /></div>
            </div>
            {submitBtn}
          </form>
        )}

        {tab === 'transport' && (
          <form onSubmit={e => run(e, { distance_km_week: +tDist, from_mode: tFrom, to_mode: tTo }, simulateApi.transportSwap)}>
            <div className="field-row" style={{ marginBottom: '1.25rem' }}>
              <div className="field"><label>Weekly distance (km)</label><input type="number" min="0" value={tDist} onChange={e => setTDist(e.target.value)} /></div>
              <div className="field"><label>From mode</label>
                <select value={tFrom} onChange={e => setTFrom(e.target.value)}>
                  {['car','motorbike','bus','train','metro'].map(m => <option key={m} value={m}>{m.charAt(0).toUpperCase()+m.slice(1)}</option>)}
                </select>
              </div>
              <div className="field"><label>To mode</label>
                <select value={tTo} onChange={e => setTTo(e.target.value)}>
                  {['car','motorbike','bus','train','metro'].map(m => <option key={m} value={m}>{m.charAt(0).toUpperCase()+m.slice(1)}</option>)}
                </select>
              </div>
            </div>
            {submitBtn}
          </form>
        )}

        {error && <p className={styles.err}>{error}</p>}
      </div>

      {result && <ResultPanel r={result} />}
    </div>
  );
}