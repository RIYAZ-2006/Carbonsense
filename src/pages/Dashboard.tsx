import { useEffect, useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { Plane, Utensils, Zap, Car, TrendingDown } from 'lucide-react';
import { activitiesApi, predictApi } from '../api/client';
import type { MonthlySummary, SegmentResponse } from '../types';
import styles from './Dashboard.module.css';

const CATEGORY_META: Record<string, { label: string; icon: typeof Plane; color: string }> = {
  flight:    { label: 'Flights',    icon: Plane,    color: '#60b4ff' },
  food:      { label: 'Food',       icon: Utensils, color: '#3ddc84' },
  energy:    { label: 'Energy',     icon: Zap,      color: '#ffb347' },
  transport: { label: 'Transport',  icon: Car,      color: '#c084fc' },
};

export default function Dashboard() {
  const [summary, setSummary] = useState<MonthlySummary | null>(null);
  const [segment, setSegment] = useState<SegmentResponse | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      activitiesApi.summary(),
      predictApi.segment(),
    ]).then(([s, seg]) => {
      setSummary(s.data.summary);
      setSegment(seg.data);
    }).catch(() => {}).finally(() => setLoading(false));
  }, []);

  const chartData = summary
    ? Object.entries(summary.by_category).map(([k, v]) => ({
        name: CATEGORY_META[k]?.label ?? k,
        co2: Math.round(v),
        color: CATEGORY_META[k]?.color ?? '#8ca0b5',
      }))
    : [];

  return (
    <div className="page-wrapper">
      <div className={styles.header}>
        <div>
          <p className="section-label">Overview</p>
          <h2 className={styles.title}>Dashboard</h2>
        </div>
        {segment && (
          <span className="tag tag-green">{segment.segment_label}</span>
        )}
      </div>

      {/* KPI strip */}
      <div className={styles.kpiRow}>
        <div className="card">
          <p className="section-label">This month</p>
          <div className={styles.kpiValue}>
            {loading ? '—' : <>{summary?.total_co2_kg.toFixed(1)} <span>kg CO₂</span></>}
          </div>
        </div>
        {Object.entries(CATEGORY_META).map(([key, meta]) => {
          const Icon = meta.icon;
          const val = summary?.by_category[key as keyof typeof summary.by_category] ?? 0;
          return (
            <div className="card" key={key}>
              <p className="section-label" style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
                <Icon size={12} style={{ color: meta.color }} />
                {meta.label}
              </p>
              <div className={styles.kpiValue} style={{ fontSize: '1.4rem', color: meta.color }}>
                {loading ? '—' : `${val.toFixed(1)} kg`}
              </div>
            </div>
          );
        })}
      </div>

      {/* Chart */}
      <div className={`card ${styles.chartCard}`}>
        <p className="section-label">Emissions by category</p>
        <ResponsiveContainer width="100%" height={240}>
          <BarChart data={chartData} barSize={36}>
            <XAxis dataKey="name" tick={{ fill: 'var(--text-2)', fontSize: 12 }} axisLine={false} tickLine={false} />
            <YAxis tick={{ fill: 'var(--text-3)', fontSize: 11 }} axisLine={false} tickLine={false} unit=" kg" />
            <Tooltip
              contentStyle={{ background: 'var(--surface-2)', border: '1px solid var(--border-2)', borderRadius: 8, color: 'var(--text)' }}
              cursor={{ fill: 'rgba(255,255,255,0.03)' }}
            />
            <Bar dataKey="co2" radius={[6,6,0,0]}>
              {chartData.map((entry, i) => (
                <Cell key={i} fill={entry.color} fillOpacity={0.85} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Segment card */}
      {segment && (
        <div className={`card ${styles.segCard}`}>
          <TrendingDown size={18} style={{ color: 'var(--leaf)' }} />
          <div>
            <p className={styles.segLabel}>Your lifestyle segment</p>
            <p className={styles.segName}>{segment.segment_label}</p>
            <p className={styles.segPeriod}>Based on {segment.period} data</p>
          </div>
        </div>
      )}
    </div>
  );
}
