import { useEffect, useState } from "react";

export default function CompanyFilter({ value, onChange }) {
  const [companies, setCompanies] = useState([]);

  useEffect(() => {
    fetch("/api/v1/questions/companies")
      .then((r) => r.json())
      .then((data) => setCompanies(data.companies || []))
      .catch(() => {});
  }, []);

  return (
    <select
      value={value || ""}
      onChange={(e) => onChange(e.target.value || null)}
      className="border rounded px-3 py-2 text-sm bg-white dark:bg-gray-800 dark:border-gray-600 dark:text-white"
    >
      <option value="">All Companies</option>
      {companies.map((c) => (
        <option key={c} value={c}>
          {c}
        </option>
      ))}
    </select>
  );
}
