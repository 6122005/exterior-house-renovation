export default function StatusMessage({ tone = "error", children }) {
  if (!children) return null;
  const styles =
    tone === "error"
      ? "border-red-200 bg-red-50 text-red-900"
      : tone === "success"
        ? "border-green-200 bg-green-50 text-green-900"
        : "border-amber-200 bg-amber-50 text-amber-950";
  return (
    <p className={`rounded-lg border px-3 py-2 text-sm ${styles}`} role="status">
      {children}
    </p>
  );
}
