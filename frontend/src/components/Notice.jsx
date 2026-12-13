export default function Notice({ notice }) {
  if (!notice) return null;
  const colours = notice.isError ? "bg-red-50 text-red-700" : "bg-emerald-50 text-emerald-700";
  return <p role="status" className={`rounded-lg px-4 py-2 text-sm ${colours}`}>{notice.text}</p>;
}
