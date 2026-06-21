import { useState } from 'react';
import type { FormEvent } from 'react';
import { BarChart2 } from 'lucide-react';
import { predictApi } from '../api/client';
import type { DietType, TransportMode } from '../types';
import styles from './Predict.module.css';

export default function Predict() {
  const [form, setForm] = useState({
    n_flights_year: 2,
    avg_flight_distance: 1500,
    monthly_kwh: 200,
    transport_km_week: 50,
    diet_type: 'mixed' as DietType,
    transport_mode: 'bus' as TransportMode,
  });
  const [result, setResult] = useState<number | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const set = (k: string, v: unknown) => setForm(f => ({ ...f, [k]: v }));

  const submit = async (e: FormEvent) => {
    e.preventDefault(); setError(''); setLoading(true);
    try {
      const { data } = await predictApi.annualCo2(form);
      setResult(data.predicted_annual_co2_kg);
    } catch { setError('Prediction failed. Check all fields.'); }
    finally { setLoading(false); }
  };

  const co2Color = result === null ? 'var(--leaf)'
    : result < 2000 ? 'var(--leaf)'
    : result < 5000 ? 'var(--warn)'
    : 'var(--danger)';

  return (
    <div className="page-wrapper">
      <p className="section-label">ML Prediction</p>
      <h2 className={styles.title}>Annual CO₂ forecast</h2>
      <p className={styles.sub}>Enter hypothetical activity levels to get a Random Forest estimate of your annual footprint.</p>

      <div className={styles.layout}>
        <form className={`card ${styles.formCard}`} onSubmit={submit}>
          <div className="field-row">
            <div className="field">
              <label>Flights per year</label>
              <input type="number" min="0" max="50" value={form.n_flights_year}
                onChange={e => set('n_flights_year', +e.target.value)} />
            </div>
            <div className="field">
              <label>Avg flight distance (km)</label>
              <input type="number" min="0" value={form.avg_flight_distance}
                onChange={e => set('avg_flight_distance', +e.target.value)} />
            </div>
          </div>

          <div className="field-row">
            <div className="field">
              <label>Monthly electricity (kWh)</label>
              <input type="number" min="0" value={form.monthly_kwh}
                onChange={e => set('monthly_kwh', +e.target.value)} />
            </div>
            <div className="field">
              <label>Transport km/week</label>
              <input type="number" min="0" value={form.transport_km_week}
                onChange={e => set('transport_km_week', +e.target.value)} />
            </div>
          </div>

          <div className="field-row">
            <div className="field">
              <label>Diet type</label>
              <select value={form.diet_type} onChange={e => set('diet_type', e.target.value)}>
                <option value="vegetarian">Vegetarian</option>
                <option value="mixed">Mixed</option>
                <option value="heavy_meat">Heavy meat</option>
              </select>
            </div>
            <div className="field">
              <label>Primary transport</label>
              <select value={form.transport_mode} onChange={e => set('transport_mode', e.target.value)}>
                {['car','bus','train','metro','motorbike'].map(m =>
                  <option key={m} value={m}>{m.charAt(0).toUpperCase()+m.slice(1)}</option>
                )}
              </select>
            </div>
          </div>

          {error && <p className={styles.err}>{error}</p>}

          <button className="btn btn-primary" disabled={loading}>
            {loading ? 'Running model…' : 'Predict footprint'}
          </button>
        </form>

        <div className={`card ${styles.resultCard}`}>
          <p className="section-label">Estimated annual footprint</p>
          {result !== null ? (
            <>
              <div className={styles.bigNum} style={{ color: co2Color }}>
                {result.toFixed(0)}
                <span> kg CO₂</span>
              </div>
              <p className={styles.equiv}>
                ≈ {(result / 21).toFixed(1)} trees needed to offset this
              </p>
              <div className={styles.scale}>
                {[
                  { label: 'Low', max: 2000, color: 'var(--leaf)' },
                  { label: 'Average', max: 5000, color: 'var(--warn)' },
                  { label: 'High', max: Infinity, color: 'var(--danger)' },
                ].map(tier => (
                  <div
                    key={tier.label}
                    className={`${styles.tier} ${result < tier.max && result >= (tier.label === 'Low' ? 0 : tier.label === 'Average' ? 2000 : 5000) ? styles.tierActive : ''}`}
                    style={result < tier.max && result >= (tier.label === 'Low' ? 0 : tier.label === 'Average' ? 2000 : 5000) ? { borderColor: tier.color, color: tier.color } : {}}
                  >
                    {tier.label}
                  </div>
                ))}
              </div>
            </>
          ) : (
            <div className={styles.placeholder}>
              <BarChart2 size={36} style={{ color: 'var(--text-3)' }} />
              <p>Fill in the form and run the model</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
