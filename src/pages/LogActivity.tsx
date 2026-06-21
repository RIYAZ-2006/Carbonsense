import { useState } from 'react';
import { Plane, Utensils, Zap, Car, CheckCircle } from 'lucide-react';
import { activitiesApi } from '../api/client';
import type { ActivityCategory } from '../types';
import styles from './LogActivity.module.css';

const CATEGORIES: { id: ActivityCategory; label: string; icon: typeof Plane; desc: string }[] = [
  { id: 'flight',    icon: Plane,    label: 'Flight',    desc: 'Air travel, short or long haul' },
  { id: 'food',      icon: Utensils, label: 'Food',      desc: 'Meals and dietary choices' },
  { id: 'energy',    icon: Zap,      label: 'Energy',    desc: 'Electricity or LPG usage' },
  { id: 'transport', icon: Car,      label: 'Transport', desc: 'Road and rail travel' },
];

function FlightForm({ onSubmit }: { onSubmit: (d: Record<string, unknown>) => void }) {
  const [dist, setDist] = useState('');
  const [haul, setHaul] = useState('medium');
  return (
    <form className={styles.form} onSubmit={e => { e.preventDefault(); onSubmit({ distance_km: +dist, haul_type: haul }); }}>
      <div className="field-row">
        <div className="field">
          <label>Distance (km)</label>
          <input type="number" min="0" value={dist} onChange={e => setDist(e.target.value)} required placeholder="e.g. 2400" />
        </div>
        <div className="field">
          <label>Haul type</label>
          <select value={haul} onChange={e => setHaul(e.target.value)}>
            <option value="short">Short (&lt;3h)</option>
            <option value="medium">Medium (3–6h)</option>
            <option value="long">Long (&gt;6h)</option>
          </select>
        </div>
      </div>
      <button className="btn btn-primary" type="submit">Log flight</button>
    </form>
  );
}

function FoodForm({ onSubmit }: { onSubmit: (d: Record<string, unknown>) => void }) {
  const [type, setType] = useState('chicken');
  const [qty, setQty] = useState('');
  return (
    <form className={styles.form} onSubmit={e => { e.preventDefault(); onSubmit({ food_type: type, quantity_kg: +qty }); }}>
      <div className="field-row">
        <div className="field">
          <label>Food type</label>
          <select value={type} onChange={e => setType(e.target.value)}>
            {['beef','chicken','pork','fish','egg','dairy','vegetables','legumes'].map(f =>
              <option key={f} value={f}>{f.charAt(0).toUpperCase()+f.slice(1)}</option>
            )}
          </select>
        </div>
        <div className="field">
          <label>Quantity (kg)</label>
          <input type="number" step="0.1" min="0" value={qty} onChange={e => setQty(e.target.value)} required placeholder="e.g. 0.5" />
        </div>
      </div>
      <button className="btn btn-primary" type="submit">Log meal</button>
    </form>
  );
}

function EnergyForm({ onSubmit }: { onSubmit: (d: Record<string, unknown>) => void }) {
  const [type, setType] = useState('electricity');
  const [val, setVal] = useState('');
  return (
    <form className={styles.form} onSubmit={e => { e.preventDefault(); onSubmit(type === 'electricity' ? { kwh: +val } : { lpg_kg: +val }); }}>
      <div className="field-row">
        <div className="field">
          <label>Energy type</label>
          <select value={type} onChange={e => setType(e.target.value)}>
            <option value="electricity">Electricity (kWh)</option>
            <option value="lpg">LPG (kg)</option>
          </select>
        </div>
        <div className="field">
          <label>{type === 'electricity' ? 'kWh used' : 'LPG kg'}</label>
          <input type="number" min="0" step="0.1" value={val} onChange={e => setVal(e.target.value)} required placeholder="e.g. 150" />
        </div>
      </div>
      <button className="btn btn-primary" type="submit">Log energy</button>
    </form>
  );
}

function TransportForm({ onSubmit }: { onSubmit: (d: Record<string, unknown>) => void }) {
  const [mode, setMode] = useState('car');
  const [dist, setDist] = useState('');
  return (
    <form className={styles.form} onSubmit={e => { e.preventDefault(); onSubmit({ mode, distance_km: +dist }); }}>
      <div className="field-row">
        <div className="field">
          <label>Mode</label>
          <select value={mode} onChange={e => setMode(e.target.value)}>
            {['car','bus','train','metro','motorbike'].map(m =>
              <option key={m} value={m}>{m.charAt(0).toUpperCase()+m.slice(1)}</option>
            )}
          </select>
        </div>
        <div className="field">
          <label>Distance (km)</label>
          <input type="number" min="0" value={dist} onChange={e => setDist(e.target.value)} required placeholder="e.g. 25" />
        </div>
      </div>
      <button className="btn btn-primary" type="submit">Log trip</button>
    </form>
  );
}

const FORM_MAP: Record<ActivityCategory, React.ComponentType<{ onSubmit: (d: Record<string, unknown>) => void }>> = {
  flight: FlightForm, food: FoodForm, energy: EnergyForm, transport: TransportForm,
};

export default function LogActivity() {
  const [selected, setSelected] = useState<ActivityCategory>('transport');
  const [success, setSuccess] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (details: Record<string, unknown>) => {
    setSuccess(false); setError('');
    try {
      await activitiesApi.log({ category: selected, details });
      setSuccess(true);
      setTimeout(() => setSuccess(false), 3500);
    } catch {
      setError('Failed to log activity. Please try again.');
    }
  };

  const FormComponent = FORM_MAP[selected];

  return (
    <div className="page-wrapper">
      <p className="section-label">Activities</p>
      <h2 className={styles.title}>Log an activity</h2>

      {/* Category picker */}
      <div className={styles.catGrid}>
        {CATEGORIES.map(({ id, icon: Icon, label, desc }) => (
          <button
            key={id}
            className={`${styles.catCard} ${selected === id ? styles.catActive : ''}`}
            onClick={() => setSelected(id)}
          >
            <Icon size={20} />
            <div>
              <div className={styles.catLabel}>{label}</div>
              <div className={styles.catDesc}>{desc}</div>
            </div>
          </button>
        ))}
      </div>

      <div className={`card ${styles.formCard}`}>
        <p className="section-label" style={{ marginBottom: '1rem' }}>
          {CATEGORIES.find(c => c.id === selected)?.label} details
        </p>
        <FormComponent onSubmit={handleSubmit} />
        {success && (
          <div className={styles.successBanner}>
            <CheckCircle size={15} />
            Activity logged successfully!
          </div>
        )}
        {error && <p className={styles.errMsg}>{error}</p>}
      </div>
    </div>
  );
}
