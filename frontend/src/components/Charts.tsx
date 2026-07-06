// Graphiques SVG légers (aucune dépendance) — adaptés à la basse bande passante.

export function HBars({
  data,
  labelFor,
}: {
  data: Record<string, number>;
  labelFor?: (k: string) => string;
}) {
  const entries = Object.entries(data);
  const total = entries.reduce((s, [, v]) => s + v, 0) || 1;
  const max = Math.max(1, ...entries.map(([, v]) => v));
  if (entries.length === 0) return <p className="muted">—</p>;
  return (
    <div className="stack" style={{ gap: 10 }}>
      {entries.map(([k, v]) => (
        <div key={k}>
          <div className="row row--between" style={{ marginBottom: 3 }}>
            <span style={{ fontWeight: 500 }}>{labelFor ? labelFor(k) : k}</span>
            <span className="muted">{v} · {Math.round((v / total) * 100)}%</span>
          </div>
          <div style={{ background: "var(--c-surface-2)", borderRadius: 6, height: 10, overflow: "hidden" }}>
            <div style={{ width: `${(v / max) * 100}%`, height: "100%", background: "var(--c-primary)", borderRadius: 6, minWidth: 4 }} />
          </div>
        </div>
      ))}
    </div>
  );
}

export function TrendChart({ data }: { data: { label: string; value: number }[] }) {
  const W = 520, H = 160, pad = 28;
  const max = Math.max(1, ...data.map((d) => d.value));
  const n = data.length;
  const x = (i: number) => pad + (i * (W - 2 * pad)) / Math.max(1, n - 1);
  const y = (v: number) => H - pad - (v / max) * (H - 2 * pad);
  const pts = data.map((d, i) => `${x(i)},${y(d.value)}`).join(" ");
  const area = `${pad},${H - pad} ${pts} ${x(n - 1)},${H - pad}`;

  return (
    <svg viewBox={`0 0 ${W} ${H}`} width="100%" role="img" aria-label="Tendance">
      {/* lignes de repère */}
      {[0, 0.5, 1].map((f) => (
        <g key={f}>
          <line x1={pad} x2={W - pad} y1={y(max * f)} y2={y(max * f)} stroke="var(--c-border)" strokeWidth="1" />
          <text x={4} y={y(max * f) + 4} fontSize="10" fill="var(--c-muted)">{Math.round(max * f)}</text>
        </g>
      ))}
      <polygon points={area} fill="var(--c-primary-050)" />
      <polyline points={pts} fill="none" stroke="var(--c-primary)" strokeWidth="2.5" strokeLinejoin="round" />
      {data.map((d, i) => (
        <g key={i}>
          <circle cx={x(i)} cy={y(d.value)} r="3.5" fill="var(--c-primary)" />
          <text x={x(i)} y={H - 8} fontSize="9" fill="var(--c-muted)" textAnchor="middle">
            S{i + 1}
          </text>
        </g>
      ))}
    </svg>
  );
}
