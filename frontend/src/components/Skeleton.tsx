/** Bloc de chargement animé (placeholder). */
export default function Skeleton({
  lines = 3,
  height,
}: {
  lines?: number;
  height?: number;
}) {
  return (
    <div aria-hidden="true">
      {Array.from({ length: lines }).map((_, i) => (
        <div
          key={i}
          className="skeleton skeleton-line"
          style={{ width: `${70 + ((i * 13) % 30)}%`, height }}
        />
      ))}
    </div>
  );
}
