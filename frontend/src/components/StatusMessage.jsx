export default function StatusMessage({ tone = "error", children }) {
  if (!children) return null;
  const styles =
    tone === "error"
      ? "alert-error"
      : tone === "success"
        ? "rounded-xl border border-green-200 bg-green-50 px-3 py-2 text-sm text-green-900"
        : "rounded-xl border border-amber-200/80 bg-amber-50/90 px-3 py-2 text-sm text-amber-950";
  return (
    <p className={styles} role="status">
      {children}
    </p>
  );
}