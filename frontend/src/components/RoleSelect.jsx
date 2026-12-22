import React, { useEffect, useMemo, useState } from 'react';
import { api } from '../api';

// One shared fetch: the role list is public (used on the registration page before login).
let rolesPromise = null;
const FALLBACK = [{ category: 'Popular', roles: ['Full Stack AI Engineer', 'AI/ML Engineer', 'Backend Python Engineer', 'Frontend React Developer', 'Data Scientist'].map((name) => ({ name })) }];

export function useRoles() {
  const [groups, setGroups] = useState(FALLBACK);
  useEffect(() => {
    rolesPromise = rolesPromise || api.getRoles().catch(() => null);
    rolesPromise.then((res) => res && setGroups(res.groups));
  }, []);
  return groups;
}

/** Grouped, searchable career-role picker (70+ roles incl. cybersecurity, AI, cloud ...). */
export function RoleSelect({ value, onChange, className = 'select', showSearch = true }) {
  const groups = useRoles();
  const [q, setQ] = useState('');
  const filtered = useMemo(() => {
    const needle = q.trim().toLowerCase();
    if (!needle) return groups;
    return groups
      .map((g) => ({ ...g, roles: g.roles.filter((r) => `${r.name} ${g.category} ${r.summary || ''}`.toLowerCase().includes(needle)) }))
      .filter((g) => g.roles.length);
  }, [groups, q]);
  const total = groups.reduce((n, g) => n + g.roles.length, 0);

  return (
    <div>
      {showSearch && total > 12 && (
        <input
          className="input"
          style={{ marginBottom: 8 }}
          placeholder={`Search ${total} roles (e.g. cyber, cloud, data, android)…`}
          value={q}
          onChange={(e) => setQ(e.target.value)}
        />
      )}
      <select className={className} value={value} onChange={(e) => onChange(e.target.value)}>
        {!filtered.some((g) => g.roles.some((r) => r.name === value)) && value && <option value={value}>{value}</option>}
        {filtered.map((g) => (
          <optgroup key={g.category} label={g.category}>
            {g.roles.map((r) => <option key={r.name} value={r.name}>{r.name}</option>)}
          </optgroup>
        ))}
      </select>
      {filtered.length === 0 && <div style={{ fontSize: '0.8rem', color: 'var(--muted)', marginTop: 4 }}>No role matches “{q}”.</div>}
    </div>
  );
}
