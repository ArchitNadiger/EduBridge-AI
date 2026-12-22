import React, { useEffect, useMemo, useState } from 'react';
import {
  ArrowRight,
  BookOpen,
  Bookmark,
  Briefcase,
  Building2,
  Calendar,
  CalendarPlus,
  CheckCircle2,
  Code2,
  Kanban,
  LayoutGrid,
  LocateFixed,
  Loader2,
  MapPin,
  Navigation,
  Play,
  Sparkles,
  Trophy,
  UserCheck,
} from 'lucide-react';
import { api } from '../api';
import { EmptyStateIllustration } from '../components/EmptyState';
import ProjectWorkspaceModal from '../components/ProjectWorkspaceModal';

export function InternshipsPage() {
  const [internships, setInternships] = useState([]);
  const [search, setSearch] = useState('');
  const [workMode, setWorkMode] = useState('All');

  const load = async () => {
    const res = await api.getInternships({ search, work_mode: workMode });
    setInternships(res.internships);
  };

  useEffect(() => {
    load();
  }, [search, workMode]);

  const toggleSave = async (item) => {
    const next = item.saved_status === 'saved' ? 'remove' : 'saved';
    await api.saveOpportunity({ opportunity_type: 'internship', item_slug: item.slug, status: next });
    load();
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h2>Explainable Internship Recommendations</h2>
          <p>Matched against your Central Student Skill Profile (verified + resume + self-reported skills). Listings below are clearly labeled sample data.</p>
        </div>
      </div>

      <div className="card" style={{ marginBottom: '1.25rem', display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
        <input className="input" style={{ flex: 2, minWidth: '200px' }} placeholder="Search role, company, or skill..." value={search} onChange={(e) => setSearch(e.target.value)} />
        <select className="select" style={{ flex: 1, minWidth: '150px' }} value={workMode} onChange={(e) => setWorkMode(e.target.value)}>
          <option>All</option>
          <option>Remote</option>
          <option>Hybrid</option>
          <option>On-site</option>
        </select>
      </div>

      <div className="grid-2">
        {internships.map((item) => (
          <div key={item.slug} className="card">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '0.5rem' }}>
              <div>
                <h3 style={{ marginBottom: '0.2rem' }}><Briefcase size={17} /> {item.title}</h3>
                <div style={{ fontSize: '0.82rem', color: 'var(--muted)' }}>
                  {item.company} • {item.location} • {item.duration} • {item.stipend}
                </div>
              </div>
              <span className="badge success">{item.match_score}% Match</span>
            </div>

            <p style={{ fontSize: '0.875rem', color: 'var(--text)', margin: '12px 0' }}>{item.description}</p>
            <div style={{ fontSize: '0.78rem', color: 'var(--muted)', marginBottom: '8px' }}>
              Eligibility: {item.eligibility} • Deadline: {item.deadline}
            </div>

            <div className="stat-label">Matched Skills</div>
            <div className="badge-row" style={{ marginBottom: '8px' }}>
              {item.matched_skills.length ? item.matched_skills.map((s) => <span key={s} className="badge success">{s}</span>) : <span className="badge neutral">None yet</span>}
            </div>

            {item.skills_needing_improvement?.length > 0 && (
              <>
                <div className="stat-label">Needs Verification / Improvement</div>
                <div className="badge-row" style={{ marginBottom: '8px' }}>
                  {item.skills_needing_improvement.map((s) => <span key={s} className="badge warning">{s}</span>)}
                </div>
              </>
            )}

            {item.missing_skills.length > 0 && (
              <>
                <div className="stat-label">Missing Required Skills</div>
                <div className="badge-row" style={{ marginBottom: '12px' }}>
                  {item.missing_skills.map((s) => <span key={s} className="badge danger">{s}</span>)}
                </div>
              </>
            )}

            <ul style={{ paddingLeft: '16px', fontSize: '0.82rem', color: 'var(--primary)', marginBottom: '12px' }}>
              {item.reasons?.map((r) => <li key={r}>{r}</li>)}
            </ul>

            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span className="badge neutral">{item.is_demo ? 'Demonstration Listing' : 'Verified Listing'}</span>
              <div style={{ display: 'flex', gap: 8 }}>
                {item.apply_url && (
                  <a className="btn btn-primary btn-sm" href={item.apply_url} target="_blank" rel="noopener noreferrer">Apply</a>
                )}
                <button className={`btn btn-sm ${item.saved_status === 'saved' ? 'btn-primary' : 'btn-secondary'}`} onClick={() => toggleSave(item)}>
                  <Bookmark size={14} /> {item.saved_status === 'saved' ? 'Saved' : 'Save Opportunity'}
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

const DOMAIN_OPTIONS = ['Software', 'AI / ML', 'Cybersecurity', 'Cloud', 'Data', 'Backend', 'Web', 'Mobile', 'Embedded', 'Fintech', 'Blockchain', 'Networking', 'E-Commerce'];
const LIFECYCLE_OPTIONS = ['All', 'Ongoing', 'Completed', 'Future'];

export function ProjectsPage({ onRefresh }) {
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [viewMode, setViewMode] = useState('tracks'); // tracks | kanban
  const [difficulty, setDifficulty] = useState('All');
  const [company, setCompany] = useState('All');
  const [lifecycle, setLifecycle] = useState('All');
  const [selectedDomains, setSelectedDomains] = useState([]);
  const [search, setSearch] = useState('');
  const [activeProjectSlug, setActiveProjectSlug] = useState(null);
  const [busySlug, setBusySlug] = useState('');
  const [banner, setBanner] = useState('');

  const load = async () => {
    setLoading(true);
    try {
      const res = await api.getProjects({ difficulty: 'All' });
      setProjects(res.projects || []);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const companies = useMemo(() => {
    const set = new Set(projects.map((p) => p.company).filter(Boolean));
    return ['All', ...Array.from(set).sort()];
  }, [projects]);

  const toggleDomain = (dom) => {
    setSelectedDomains((prev) => (prev.includes(dom) ? prev.filter((d) => d !== dom) : [...prev, dom]));
  };

  const filteredProjects = useMemo(() => {
    return projects.filter((p) => {
      if (difficulty !== 'All' && p.difficulty?.toLowerCase() !== difficulty.toLowerCase()) return false;
      if (company !== 'All' && p.company?.toLowerCase() !== company.toLowerCase()) return false;
      if (lifecycle !== 'All' && p.lifecycle_stage?.toLowerCase() !== lifecycle.toLowerCase()) return false;
      if (selectedDomains.length > 0) {
        const haystack = `${p.domain || ''} ${(p.domain_tags || []).join(' ')}`.toLowerCase();
        const matchesAny = selectedDomains.some((d) => haystack.includes(d.toLowerCase()));
        if (!matchesAny) return false;
      }
      if (search.trim()) {
        const q = search.trim().toLowerCase();
        const blob = `${p.title} ${p.company} ${p.description} ${p.problem_statement || ''} ${(p.tech_stack || []).join(' ')}`.toLowerCase();
        if (!blob.includes(q)) return false;
      }
      return true;
    });
  }, [projects, difficulty, company, lifecycle, selectedDomains, search]);

  const lifecycleCounts = useMemo(() => {
    return {
      All: projects.length,
      Ongoing: projects.filter((p) => p.lifecycle_stage === 'Ongoing').length,
      Completed: projects.filter((p) => p.lifecycle_stage === 'Completed').length,
      Future: projects.filter((p) => p.lifecycle_stage === 'Future').length,
    };
  }, [projects]);

  const activeProject = useMemo(
    () => projects.find((p) => p.slug === activeProjectSlug) || null,
    [projects, activeProjectSlug]
  );

  const handleSaveProgress = async (p, payload) => {
    setBusySlug(p.slug);
    try {
      await api.updateProjectProgress(p.slug, payload);
      await load();
      if (onRefresh) await onRefresh();
      setBanner(
        payload.status === 'completed'
          ? `Completed "${p.title}" — +60 XP & verified skills added!`
          : `Updated "${p.title}" to ${payload.status.replace('_', ' ')}.`
      );
    } finally {
      setBusySlug('');
    }
  };

  const quickStatus = async (e, p, status) => {
    e.stopPropagation();
    await handleSaveProgress(p, {
      status,
      progress_percent: status === 'completed' ? 100 : status === 'in_progress' ? Math.max(40, p.student_progress?.progress_percent || 0) : 10,
      github_url: p.student_progress?.github_url || '',
      notes: p.student_progress?.notes || '',
    });
  };

  const kanbanColumns = [
    { key: 'explore', title: 'Explore & Recommended', items: filteredProjects.filter((p) => !p.student_progress?.status) },
    { key: 'saved', title: 'Saved', items: filteredProjects.filter((p) => p.student_progress?.status === 'saved') },
    { key: 'in_progress', title: 'In Progress', items: filteredProjects.filter((p) => p.student_progress?.status === 'in_progress') },
    { key: 'completed', title: 'Completed (+60 XP)', items: filteredProjects.filter((p) => p.student_progress?.status === 'completed') },
  ];

  return (
    <div>
      <div className="page-header">
        <div>
          <h2><Code2 size={22} /> Real-World Industry Projects Studio</h2>
          <p>
            Explore ongoing, completed and future industry problems across AI, cybersecurity, cloud, fintech and more. Inspect problem statements, compare approaches, and track builds.
          </p>
          <p style={{ fontSize: '0.8rem', color: 'var(--muted)' }}>
            Each brief is a student project <em>inspired by</em> problems the named company publicly works on. These are not internal company projects and do not imply hiring.
          </p>
        </div>
        <div className="segmented-control" role="tablist" aria-label="Project view mode">
          <button
            type="button"
            className={`segmented-btn ${viewMode === 'tracks' ? 'active' : ''}`}
            onClick={() => setViewMode('tracks')}
          >
            <LayoutGrid size={16} /> Company Tracks
          </button>
          <button
            type="button"
            className={`segmented-btn ${viewMode === 'kanban' ? 'active' : ''}`}
            onClick={() => setViewMode('kanban')}
          >
            <Kanban size={16} /> Pipeline Board
          </button>
        </div>
      </div>

      {banner && <div className="success-banner">{banner}</div>}

      {/* Interactive Filter & Lifecycle Studio Bar */}
      <div className="projects-hero">
        <div className="projects-controls-bar">
          <div className="segmented-control" role="tablist" aria-label="Project lifecycle stage">
            {LIFECYCLE_OPTIONS.map((stage) => (
              <button
                key={stage}
                type="button"
                className={`segmented-btn ${lifecycle === stage ? 'active' : ''}`}
                onClick={() => setLifecycle(stage)}
              >
                <span>{stage}</span>
                <span className="mono" style={{ fontSize: '0.72rem', opacity: 0.8 }}>({lifecycleCounts[stage]})</span>
              </button>
            ))}
          </div>

          <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', flex: 1, justifyContent: 'flex-end' }}>
            <input
              className="input"
              style={{ maxWidth: '240px' }}
              placeholder="Search title, company, stack..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
            <select className="select" style={{ width: '165px' }} value={company} onChange={(e) => setCompany(e.target.value)}>
              {companies.map((c) => (
                <option key={c} value={c}>{c === 'All' ? 'All Companies' : c}</option>
              ))}
            </select>
            <select className="select" style={{ width: '150px' }} value={difficulty} onChange={(e) => setDifficulty(e.target.value)}>
              <option value="All">All Levels</option>
              <option value="Beginner">Beginner</option>
              <option value="Intermediate">Intermediate</option>
              <option value="Advanced">Advanced</option>
            </select>
          </div>
        </div>

        <div className="filter-chip-row">
          <span className="stat-label" style={{ marginRight: '4px' }}>Domains (combine or single):</span>
          <button
            type="button"
            className={`filter-chip ${selectedDomains.length === 0 ? 'active' : ''}`}
            onClick={() => setSelectedDomains([])}
          >
            All Domains
          </button>
          {DOMAIN_OPTIONS.map((dom) => (
            <button
              key={dom}
              type="button"
              className={`filter-chip ${selectedDomains.includes(dom) ? 'active' : ''}`}
              onClick={() => toggleDomain(dom)}
            >
              {dom}
            </button>
          ))}
        </div>
      </div>

      {loading ? (
        <div className="card" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '12px', padding: '32px' }}>
          <Loader2 size={20} className="spin" />
          <span style={{ color: 'var(--muted)' }}>Loading industry project intelligence...</span>
        </div>
      ) : filteredProjects.length === 0 ? (
        <div className="empty-state">
          <EmptyStateIllustration />
          <h3>No matching industry projects</h3>
          <p>Try clearing one of your domain or company filters to explore more challenges.</p>
          <button
            type="button"
            className="btn btn-secondary btn-sm"
            onClick={() => {
              setSelectedDomains([]);
              setCompany('All');
              setLifecycle('All');
              setDifficulty('All');
              setSearch('');
            }}
          >
            Reset Filters
          </button>
        </div>
      ) : viewMode === 'kanban' ? (
        <div className="kanban-board">
          {kanbanColumns.map((col) => (
            <div key={col.key} className="kanban-col">
              <div className="kanban-col-header">
                <span className="stat-label">{col.title}</span>
                <span className="badge neutral mono">{col.items.length}</span>
              </div>
              {col.items.length === 0 ? (
                <div className="empty-inline" style={{ textAlign: 'center', padding: '24px 8px' }}>
                  No projects in this stage.
                </div>
              ) : (
                col.items.map((p, idx) => (
                  <div
                    key={p.slug}
                    className="kanban-card"
                    style={{ animationDelay: `${idx * 35}ms` }}
                    onClick={() => setActiveProjectSlug(p.slug)}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '6px' }}>
                      <span className="company-pill"><Building2 size={12} /> {p.company}</span>
                      <span className={`badge ${p.lifecycle_stage === 'Completed' ? 'success' : p.lifecycle_stage === 'Future' ? 'warning' : ''}`}>
                        {p.lifecycle_stage}
                      </span>
                    </div>
                    <div style={{ fontWeight: 600, fontSize: '0.92rem', color: 'var(--text)' }}>{p.title}</div>
                    <div className="badge-row" style={{ marginTop: 0 }}>
                      {p.tech_stack?.slice(0, 3).map((t) => (
                        <span key={t} className="badge neutral mono">{t}</span>
                      ))}
                    </div>
                    {p.student_progress && (
                      <div className="progress-bar" style={{ marginTop: '4px' }}>
                        <div className="progress-fill" style={{ width: `${p.student_progress.progress_percent}%` }} />
                      </div>
                    )}
                    <div style={{ display: 'flex', gap: '6px', marginTop: '4px', flexWrap: 'wrap' }}>
                      {col.key !== 'in_progress' && col.key !== 'completed' && (
                        <button className="btn btn-secondary btn-sm" onClick={(e) => quickStatus(e, p, 'in_progress')} disabled={busySlug === p.slug}>
                          Start
                        </button>
                      )}
                      {col.key !== 'completed' && (
                        <button className="btn btn-primary btn-sm" onClick={(e) => quickStatus(e, p, 'completed')} disabled={busySlug === p.slug}>
                          Complete
                        </button>
                      )}
                    </div>
                  </div>
                ))
              )}
            </div>
          ))}
        </div>
      ) : (
        <div className="grid-2">
          {filteredProjects.map((p, idx) => {
            const prog = p.student_progress;
            const isBusy = busySlug === p.slug;
            const lifecycleClass =
              p.lifecycle_stage === 'Completed' ? 'success' : p.lifecycle_stage === 'Future' ? 'warning' : '';
            return (
              <div
                key={p.slug}
                className="project-card"
                style={{ animationDelay: `${idx * 40}ms` }}
                onClick={() => setActiveProjectSlug(p.slug)}
              >
                <div>
                  <div className="project-card-top">
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', alignItems: 'center' }}>
                      <span className="company-pill"><Building2 size={14} /> {p.company}</span>
                      <span className={`badge ${lifecycleClass}`}>{p.lifecycle_stage}</span>
                      <span className="badge neutral">{p.difficulty} • {p.duration}</span>
                    </div>
                    <span className="badge success mono">{p.relevance_score}% Fit</span>
                  </div>

                  <h3 style={{ marginTop: '12px', marginBottom: '6px' }}>{p.title}</h3>
                  <p style={{ fontSize: '0.875rem', color: 'var(--muted)', marginBottom: '8px' }}>
                    {p.problem_statement || p.description}
                  </p>

                  <div className="badge-row" style={{ marginBottom: '12px' }}>
                    {p.domain_tags?.map((dt) => (
                      <span key={dt} className="badge">{dt}</span>
                    ))}
                    {p.tech_stack?.slice(0, 4).map((s) => (
                      <span key={s} className="badge neutral mono">{s}</span>
                    ))}
                  </div>

                  {prog && (
                    <div style={{ marginBottom: '8px' }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem', color: 'var(--muted)' }}>
                        <span>Status: <strong style={{ color: 'var(--text)' }}>{prog.status.replace('_', ' ')}</strong></span>
                        <span className="mono">{prog.progress_percent}%</span>
                      </div>
                      <div className="progress-bar">
                        <div className="progress-fill" style={{ width: `${prog.progress_percent}%` }} />
                      </div>
                    </div>
                  )}
                </div>

                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '8px', flexWrap: 'wrap', paddingTop: '12px', borderTop: '1px solid var(--border)' }}>
                  <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap' }}>
                    <button
                      type="button"
                      className={`btn btn-sm ${prog?.status === 'saved' ? 'btn-primary' : 'btn-secondary'}`}
                      disabled={isBusy}
                      onClick={(e) => quickStatus(e, p, 'saved')}
                    >
                      <Bookmark size={14} /> {prog?.status === 'saved' ? 'Saved' : 'Save'}
                    </button>
                    <button
                      type="button"
                      className={`btn btn-sm ${prog?.status === 'in_progress' ? 'btn-primary' : 'btn-secondary'}`}
                      disabled={isBusy}
                      onClick={(e) => quickStatus(e, p, 'in_progress')}
                    >
                      <Play size={14} /> In Progress
                    </button>
                    <button
                      type="button"
                      className={`btn btn-sm ${prog?.status === 'completed' ? 'btn-primary' : 'btn-secondary'}`}
                      disabled={isBusy}
                      onClick={(e) => quickStatus(e, p, 'completed')}
                    >
                      <CheckCircle2 size={14} /> {prog?.status === 'completed' ? 'Done (+60 XP)' : 'Complete'}
                    </button>
                  </div>

                  <span style={{ fontSize: '0.82rem', color: 'var(--primary)', fontWeight: 600, display: 'inline-flex', alignItems: 'center', gap: '4px' }}>
                    Open Workspace <ArrowRight size={15} />
                  </span>
                </div>
              </div>
            );
          })}
        </div>
      )}

      <ProjectWorkspaceModal
        project={activeProject}
        onClose={() => setActiveProjectSlug(null)}
        onSaveProgress={handleSaveProgress}
      />
    </div>
  );
}

function haversineKm(lat1, lon1, lat2, lon2) {
  const R = 6371;
  const toRad = (d) => (d * Math.PI) / 180;
  const dLat = toRad(lat2 - lat1);
  const dLon = toRad(lon2 - lon1);
  const h = Math.sin(dLat / 2) ** 2 + Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(h));
}

function formatRange(start, end) {
  if (!start) return 'Date to be announced';
  const fmt = (d) => new Date(`${d}T00:00:00`).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
  return end && end !== start ? `${fmt(start)} – ${fmt(end)}` : fmt(start);
}

function calendarLink(e) {
  if (!e.event_date) return null;
  const d = (x) => x.replaceAll('-', '');
  const endDate = new Date(`${(e.end_date || e.event_date)}T00:00:00`);
  endDate.setDate(endDate.getDate() + 1); // all-day events end the next day (exclusive)
  const end = endDate.toISOString().slice(0, 10);
  const q = new URLSearchParams({
    action: 'TEMPLATE',
    text: e.title,
    dates: `${d(e.event_date)}/${d(end)}`,
    location: e.venue || e.location || '',
    details: `${e.description || ''} ${e.registration_url || ''}`.trim(),
  });
  return `https://calendar.google.com/calendar/render?${q.toString()}`;
}

export function EventsPage() {
  const [events, setEvents] = useState([]);
  const [category, setCategory] = useState('All');
  const [mode, setMode] = useState('All');
  const [search, setSearch] = useState('');
  const [includePast, setIncludePast] = useState(false);
  const [sortNearest, setSortNearest] = useState(false);
  const [me, setMe] = useState(null);
  const [geoMsg, setGeoMsg] = useState('');
  const [mapOpen, setMapOpen] = useState({});

  const load = async () => {
    const res = await api.getEvents({ category, mode, search, include_past: includePast ? 'true' : '' });
    setEvents(res.events);
  };

  useEffect(() => {
    load();
  }, [category, mode, search, includePast]); // eslint-disable-line react-hooks/exhaustive-deps

  const locate = () => {
    if (!navigator.geolocation) {
      setGeoMsg('Your browser does not support location.');
      return;
    }
    setGeoMsg('Finding your location…');
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setMe({ lat: pos.coords.latitude, lng: pos.coords.longitude });
        setSortNearest(true);
        setGeoMsg('');
      },
      () => setGeoMsg('Location permission was denied. You can still use the Directions button: Google Maps will ask for it.'),
      { enableHighAccuracy: false, timeout: 10000 }
    );
  };

  const toggleSave = async (e) => {
    await api.saveOpportunity({
      opportunity_type: 'event',
      item_slug: e.slug,
      status: e.is_saved ? 'remove' : 'saved',
    });
    load();
  };

  const withDistance = events.map((e) => ({
    ...e,
    distance: me && e.latitude != null && e.longitude != null ? haversineKm(me.lat, me.lng, e.latitude, e.longitude) : null,
  }));
  const shown = sortNearest && me
    ? [...withDistance].sort((a, b) => (a.distance ?? 1e9) - (b.distance ?? 1e9))
    : withDistance;
  const categories = ['All', ...new Set(events.map((e) => e.category))];

  return (
    <div>
      <div className="page-header">
        <div>
          <h2>Tech Events, Hackathons &amp; Meetups</h2>
          <p>Real upcoming events with venues. Open the map, get directions from where you are, or add the dates to your calendar.</p>
        </div>
        <button className="btn btn-primary" onClick={locate}><LocateFixed size={16} /> {me ? 'Location on' : 'Events near me'}</button>
      </div>
      {geoMsg && <div className="callout" style={{ marginBottom: 12 }}>{geoMsg}</div>}

      <div className="card filter-bar">
        <input className="input" style={{ flex: 2, minWidth: 180 }} placeholder="Search events, organisers, venues, topics…" value={search} onChange={(e) => setSearch(e.target.value)} />
        <select className="select" value={category} onChange={(e) => setCategory(e.target.value)}>
          {categories.map((c) => <option key={c}>{c}</option>)}
        </select>
        <select className="select" value={mode} onChange={(e) => setMode(e.target.value)}>
          <option>All</option><option>Online</option><option>Hybrid</option><option>Offline</option>
        </select>
        <label className="check-inline"><input type="checkbox" checked={includePast} onChange={(e) => setIncludePast(e.target.checked)} /> Include past</label>
        {me && <label className="check-inline"><input type="checkbox" checked={sortNearest} onChange={(e) => setSortNearest(e.target.checked)} /> Nearest first</label>}
      </div>

      <div className="event-grid">
        {shown.map((e) => {
          const origin = me ? `&origin=${me.lat},${me.lng}` : '';
          const cal = calendarLink(e);
          return (
            <div key={e.slug} className="card event-card">
              <div className="event-date-strip">
                <Calendar size={16} /> <strong>{formatRange(e.event_date, e.end_date)}</strong>
                <span className="badge warning" style={{ marginLeft: 'auto' }}>{e.category}</span>
              </div>
              <h3 style={{ marginTop: 12 }}>{e.title}</h3>
              <div className="event-meta">
                <span><MapPin size={14} /> {e.mode === 'Online' ? 'Online' : e.venue || e.location}{e.city && e.mode !== 'Online' ? ` · ${e.city}` : ''}</span>
                <span>{e.organizer}</span>
                {e.prize && <span><Trophy size={14} /> {e.prize}</span>}
                {e.distance != null && <span className="badge success">~{Math.round(e.distance)} km from you</span>}
              </div>
              <p style={{ fontSize: '0.92rem', margin: '10px 0' }}>{e.description}</p>
              <div className="chip-wrap" style={{ marginBottom: 12 }}>{e.tags?.map((t) => <span key={t} className="chip">{t}</span>)}</div>

              {e.map && (
                <>
                  <div className="event-actions">
                    <a className="btn btn-secondary btn-sm" href={e.map.view} target="_blank" rel="noopener noreferrer"><MapPin size={14} /> View on map</a>
                    <a className="btn btn-primary btn-sm" href={`${e.map.directions}${origin}`} target="_blank" rel="noopener noreferrer"><Navigation size={14} /> Directions{me ? '' : ' from my location'}</a>
                    <button className="btn btn-secondary btn-sm" onClick={() => setMapOpen((m) => ({ ...m, [e.slug]: !m[e.slug] }))}>{mapOpen[e.slug] ? 'Hide map' : 'Map preview'}</button>
                  </div>
                  {mapOpen[e.slug] && (
                    <iframe
                      title={`Map of ${e.title}`}
                      className="event-map"
                      loading="lazy"
                      referrerPolicy="no-referrer-when-downgrade"
                      src={`https://maps.google.com/maps?q=${encodeURIComponent(e.map.query)}&output=embed`}
                    />
                  )}
                </>
              )}

              <div className="event-actions" style={{ marginTop: 12 }}>
                {e.registration_url ? (
                  <a className="btn btn-primary btn-sm" href={e.registration_url} target="_blank" rel="noopener noreferrer">Official site / Register</a>
                ) : (
                  <a className="btn btn-secondary btn-sm" href={`https://www.google.com/search?q=${encodeURIComponent(`${e.title} registration`)}`} target="_blank" rel="noopener noreferrer">Find official page</a>
                )}
                {cal && <a className="btn btn-secondary btn-sm" href={cal} target="_blank" rel="noopener noreferrer"><CalendarPlus size={14} /> Add to calendar</a>}
                <button className={`btn btn-sm ${e.is_saved ? 'btn-primary' : 'btn-secondary'}`} onClick={() => toggleSave(e)}>
                  <Bookmark size={14} /> {e.is_saved ? 'Saved' : 'Save'}
                </button>
              </div>
              <div style={{ fontSize: '0.74rem', color: 'var(--muted)', marginTop: 10 }}>
                {e.is_demo ? 'Demonstration listing' : e.source_note || 'Event listing'}
              </div>
            </div>
          );
        })}
      </div>
      {shown.length === 0 && <div className="empty-state">No events match these filters.</div>}
    </div>
  );
}
export function GuidancePage({ student }) {
  const [platform, setPlatform] = useState('linkedin');
  const [notes, setNotes] = useState('');
  const [data, setData] = useState(null);
  const [busy, setBusy] = useState(false);

  const handleGenerate = async (targetPlatform = platform) => {
    setBusy(true);
    try {
      const res = await api.generateGuidance({
        platform: targetPlatform,
        target_role: student?.career_goal,
        custom_notes: notes,
      });
      setData(res);
    } finally {
      setBusy(false);
    }
  };

  useEffect(() => {
    handleGenerate('linkedin');
  }, []);

  return (
    <div>
      <div className="page-header">
        <div>
          <h2><UserCheck size={22} /> Professional Development Studio</h2>
          <p>Actionable tutorials, checklists, templates, and AI-assisted drafts for LinkedIn, GitHub, Portfolio, and Interviews.</p>
        </div>
      </div>

      <div className="badge-row" style={{ marginBottom: '1.25rem' }}>
        {['linkedin', 'github', 'portfolio', 'interview'].map((p) => (
          <button
            key={p}
            className={`btn ${platform === p ? 'btn-primary' : 'btn-secondary'}`}
            onClick={() => {
              setPlatform(p);
              handleGenerate(p);
            }}
          >
            {p.toUpperCase()}
          </button>
        ))}
      </div>

      {data && (
        <div className="grid-2">
          <div className="card">
            <h3><BookOpen size={18} /> {data.title}</h3>
            {data.summary && <p style={{ fontSize: '0.84rem', color: 'var(--muted)', marginBottom: '0.75rem' }}>{data.summary}</p>}
            <ul style={{ paddingLeft: '1.2rem', display: 'flex', flexDirection: 'column', gap: '0.55rem', color: 'var(--text)', fontSize: '0.88rem' }}>
              {data.checklist.map((item) => <li key={item}>{item}</li>)}
            </ul>

            {data.templates?.map((tpl) => (
              <div key={tpl.name} className="card-subtle" style={{ marginTop: '0.85rem' }}>
                <div style={{ fontWeight: 600, fontSize: '0.82rem', color: '#a5b4fc', marginBottom: '0.25rem' }}>Template: {tpl.name}</div>
                <pre style={{ whiteSpace: 'pre-wrap', fontSize: '0.8rem', color: 'var(--text)', fontFamily: 'inherit' }}>{tpl.content}</pre>
              </div>
            ))}

            <div className="form-group" style={{ marginTop: '1rem' }}>
              <label>Custom Highlights to Include in Draft</label>
              <input className="input" value={notes} onChange={(e) => setNotes(e.target.value)} placeholder="e.g., Built EduBridge AI, SIH Finalist" />
            </div>
            <button className="btn btn-primary" onClick={() => handleGenerate(platform)} disabled={busy}>
              <Sparkles size={16} /> {busy ? 'Generating...' : 'Regenerate Tailored Draft'}
            </button>
          </div>

          <div className="card">
            <h3>Generated Guidance Draft ({data.generated_by})</h3>
            <pre className="pre-draft">{data.generated_draft}</pre>
          </div>
        </div>
      )}
    </div>
  );
}
