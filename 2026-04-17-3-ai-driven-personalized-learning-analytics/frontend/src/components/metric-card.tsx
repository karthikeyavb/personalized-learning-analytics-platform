type Props = {
  label: string;
  value: string | number;
  hint: string;
};

export function MetricCard({ label, value, hint }: Props) {
  return (
    <div className="panel rounded-3xl p-5 shadow-panel">
      <p className="text-sm text-[var(--muted)]">{label}</p>
      <p className="mt-3 text-3xl font-bold">{value}</p>
      <p className="mt-2 text-sm text-[var(--muted)]">{hint}</p>
    </div>
  );
}
