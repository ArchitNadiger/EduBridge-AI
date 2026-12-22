import React, { useCallback, useEffect, useRef, useState } from 'react';
import {
  Bookmark,
  Building2,
  FileText,
  BriefcaseBusiness,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Compass,
  ExternalLink,
  Loader2,
  MapPin,
  RefreshCw,
  Send,
  TrendingUp,
} from 'lucide-react';
import { api } from '../api';
import { useRouter } from '../router';
import { CompanyLogo } from '../components/CompanyLogo';

const STATUS_COLUMNS = [
  ['saved', 'Saved'],
  ['applied', 'Applied'],
  ['interview', 'Interview'],
  ['offer', 'Offer'],
  ['rejected', 'Rejected'],
];

function postedLabel(days) {
  if (days === null || days === undefined) return 'Posting date unknown';
  if (days === 0) return 'Posted today';
  if (days === 1) return 'Posted yesterday';
  return `Posted ${days} days ago`;
}

const SALARY_TAG = {
  listed: null,
  predicted: 'Estimate from job source',
  estimated: 'Typical for similar roles',
  undisclosed: null,
};

function JobCard({ job, onTrack, onPlan, busy }) {
  const [open, setOpen] = useState(false);
  const readinessClass = job.match_score >= 70 ? 'success' : job.match_score >= 45 ? 'warning' : 'neutral';
  const status = job.tracked_status;

  return (
    <div className="card job-card">
      <div className="job-card-head">
        <CompanyLogo name={job.company} url={job.company_logo_url} domain={job.company_info?.domain} />
        <div style={{ flex: 1, minWidth: 0 }}>
          <h3 style={{ marginBottom: '0.15rem' }}>{job.title}</h3>
          <div className="job-meta">
            <strong>{job.company}</strong>
            {job.location && (
              <span><MapPin size={12} /> {job.location}</span>
            )}
          </div>
        </div>
        <div style={{ textAlign: 'right' }}>
          <span className={`badge ${readinessClass}`}>{job.match_score}% match</span>
          <div style={{ fontSize: '0.72rem', color: 'var(--muted)', marginTop: 4 }}>{job.readiness}</div>
        </div>
      </div>

      <div className="badge-row" style={{ margin: '10px 0' }}>
        <span className="badge neutral">{job.work_mode}</span>
        <span className="badge neutral">{job.job_type}</span>
        <span className="badge neutral">{job.experience_level}</span>
        <span className={`badge ${job.is_direct ? 'success' : 'neutral'}`}>{job.is_direct ? 'Applies on company site' : `via ${job.source}`}</span>
        {job.company_info && <span className="badge">{job.company_info.sector} · Tier {job.company_info.tiers.join('/')}</span>}
      </div>

      <div className="job-salary">
        <span className="stat-label" style={{ marginBottom: 0 }}>Salary</span>
        <strong>{job.salary.text}</strong>
        {SALARY_TAG[job.salary.kind] && <span className="badge warning" title={job.salary.note}>{SALARY_TAG[job.salary.kind]}</span>}
      </div>

      <div className="stat-label" style={{ marginTop: 12 }}>Tech skills asked</div>
      <div className="badge-row" style={{ marginBottom: 8 }}>
        {job.tech_skills.length === 0 && <span className="badge neutral">Not specified in posting</span>}
        {job.matched_skills.map((s) => (
          <span key={s} className={`badge ${job.unverified_skills.includes(s) ? 'warning' : 'success'}`} title={job.unverified_skills.includes(s) ? 'You have this but have not verified it yet' : 'You have this (verified)'}>
            {s}
          </span>
        ))}
        {job.missing_skills.map((s) => <span key={s} className="badge danger" title="Not in your skill profile yet">{s}</span>)}
      </div>
      {job.tech_skills.length > 0 && (
        <div style={{ fontSize: '0.72rem', color: 'var(--muted)', marginBottom: 8 }}>
          Green = verified, amber = have it but unverified, red = missing
        </div>
      )}

      {open && (
        <div className="job-expanded">
          {job.requirements.length > 0 && (
            <>
              <div className="stat-label">Requirements</div>
              <ul style={{ paddingLeft: 18, fontSize: '0.85rem', marginBottom: 10 }}>
                {job.requirements.map((r) => <li key={r}>{r}</li>)}
              </ul>
            </>
          )}
          <div className="stat-label">Description</div>
          <p style={{ fontSize: '0.85rem', whiteSpace: 'pre-line', marginBottom: 10 }}>{job.description || 'No description provided by the source. Open the posting for full details.'}</p>
          {job.reasons.length > 0 && (
            <ul style={{ paddingLeft: 18, fontSize: '0.82rem', color: 'var(--primary)', marginBottom: 10 }}>
              {job.reasons.map((r) => <li key={r}>{r}</li>)}
            </ul>
          )}
          {job.salary.note && <div style={{ fontSize: '0.75rem', color: 'var(--muted)', marginBottom: 6 }}>Salary note: {job.salary.note}.</div>}
        </div>
      )}

      <div style={{ fontSize: '0.75rem', color: 'var(--muted)', margin: '6px 0 12px' }}>
        {postedLabel(job.days_ago)} · Confirm the role is still open on the employer's page before applying.
      </div>

      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
        <a className="btn btn-primary btn-sm" href={job.apply_url} target="_blank" rel="noopener noreferrer">
          <ExternalLink size={14} /> {job.is_direct ? 'Apply on company site' : 'Apply'}
        </a>
        {job.company_info && !job.is_direct && (
          <a className="btn btn-secondary btn-sm" href={job.company_info.careers_url} target="_blank" rel="noopener noreferrer" title="Official careers site of this company">
            <Building2 size={14} /> {job.company_info.name} careers
          </a>
        )}
        <button className={`btn btn-sm ${status === 'saved' ? 'btn-primary' : 'btn-secondary'}`} disabled={busy} onClick={() => onTrack(job, status === 'saved' ? 'remove' : 'saved')}>
          <Bookmark size={14} /> {status === 'saved' ? 'Saved' : 'Save'}
        </button>
        {status !== 'applied' && status !== 'interview' && status !== 'offer' && (
          <button className="btn btn-secondary btn-sm" disabled={busy} onClick={() => onTrack(job, 'applied')}>
            <CheckCircle2 size={14} /> I applied
          </button>
        )}
        {job.missing_skills.length > 0 && (
          <button className="btn btn-secondary btn-sm" disabled={busy} onClick={() => onPlan(job)}>
            <Compass size={14} /> Plan skills for this job
          </button>
        )}
        <button className="btn btn-secondary btn-sm" style={{ marginLeft: 'auto' }} onClick={() => setOpen(!open)}>
          {open ? <ChevronUp size={14} /> : <ChevronDown size={14} />} {open ? 'Less' : 'Details'}
        </button>
      </div>
      {status && status !== 'saved' && <div style={{ marginTop: 8 }}><span className="badge success">Status: {status}</span></div>}
    </div>
  );
}

function MarketTab({ market }) {
  if (!market) return <div className="card"><Loader2 className="spin" size={18} /> Loading market data…</div>;
  if (!market.top_skills.length) {
    return <div className="card">No job data yet. Open the Matches tab and refresh to pull current openings.</div>;
  }
  return (
    <div className="card">
      <h3><TrendingUp size={17} /> What employers are asking for right now</h3>
      <p style={{ color: 'var(--muted)', fontSize: '0.85rem', margin: '4px 0 14px' }}>
        Based on {market.jobs_analyzed} current fresher-friendly openings. You cover {market.coverage_top10} of the top 10 skills.
      </p>
      {market.top_skills.map((s) => (
        <div key={s.skill} style={{ display: 'grid', gridTemplateColumns: '130px 1fr 90px', gap: 10, alignItems: 'center', marginBottom: 8 }}>
          <span style={{ fontSize: '0.85rem' }}>{s.skill}</span>
          <div className="job-bar"><div style={{ width: `${Math.max(s.percent, 3)}%` }} className={s.you_have ? (s.verified ? 'ok' : 'mid') : 'gap'} /></div>
          <span style={{ fontSize: '0.78rem', color: 'var(--muted)' }}>{s.percent}% · {s.you_have ? (s.verified ? 'verified' : 'unverified') : 'missing'}</span>
        </div>
      ))}
      {market.gap_skills.length > 0 && (
        <p style={{ fontSize: '0.85rem', marginTop: 12 }}>Highest-impact skills to learn next: <strong>{market.gap_skills.join(', ')}</strong></p>
      )}
    </div>
  );
}

function TrackerTab({ tracker, onTrack }) {
  if (!tracker) return <div className="card"><Loader2 className="spin" size={18} /> Loading…</div>;
  const total = Object.values(tracker.columns).reduce((n, c) => n + c.length, 0);
  if (!total) return <div className="card">Nothing tracked yet. Save a job or mark one as applied and it shows up here.</div>;
  return (
    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))', gap: 12 }}>
      {STATUS_COLUMNS.map(([key, label]) => (
        <div key={key} className="card-subtle" style={{ padding: 12 }}>
          <div className="stat-label">{label} ({tracker.columns[key].length})</div>
          {tracker.columns[key].map((j) => (
            <div key={j.slug} className="card" style={{ padding: 10, marginTop: 8 }}>
              <div style={{ fontSize: '0.85rem', fontWeight: 600 }}>{j.title}</div>
              <div style={{ fontSize: '0.75rem', color: 'var(--muted)', marginBottom: 6 }}>{j.company}</div>
              <select className="select" value={key} onChange={(e) => onTrack(j, e.target.value)}>
                {STATUS_COLUMNS.map(([k, l]) => <option key={k} value={k}>{l}</option>)}
                <option value="remove">Remove</option>
              </select>
            </div>
          ))}
        </div>
      ))}
    </div>
  );
}

function CompaniesTab({ onOpenJobs }) {
  const [data, setData] = useState(null);
  const [tier, setTier] = useState(1);
  const [sector, setSector] = useState('All');
  const [search, setSearch] = useState('');
  useEffect(() => {
    api.getCompanies({ tier, sector, search }).then(setData).catch(() => setData({ companies: [], tiers: {}, sectors: [] }));
  }, [tier, sector, search]);
  const info = data?.tiers?.[String(tier)];
  return (
    <div>
      <div className="tier-switch">
        {[1, 2, 3].map((t) => (
          <button key={t} className={`tier-btn ${tier === t ? 'active' : ''}`} onClick={() => { setTier(t); setSector('All'); }}>
            <strong>Tier {t} colleges</strong>
            <span>{data?.tiers?.[String(t)]?.ctc || ''}</span>
          </button>
        ))}
      </div>
      {info && <p style={{ color: 'var(--muted)', margin: '0 0 14px' }}>{info.blurb} <em>Indicative campus ranges, they vary by year, college and role.</em></p>}
      <div className="card filter-bar">
        <input className="input" style={{ flex: 2, minWidth: 200 }} placeholder="Search company or sector…" value={search} onChange={(e) => setSearch(e.target.value)} />
        <select className="select" value={sector} onChange={(e) => setSector(e.target.value)}>
          <option value="All">All sectors</option>
          {(data?.sectors || []).map((x) => <option key={x}>{x}</option>)}
        </select>
      </div>
      {!data ? <div className="card"><Loader2 className="spin" size={18} /> Loading companies…</div> : (
        <div className="company-grid">
          {data.companies.map((c) => (
            <div key={c.slug} className="card company-card">
              <div className="job-card-head">
                <CompanyLogo name={c.name} domain={c.domain} size={54} />
                <div style={{ flex: 1, minWidth: 0 }}>
                  <h3 style={{ marginBottom: 2 }}>{c.name}</h3>
                  <div style={{ fontSize: '0.8rem', color: 'var(--muted)' }}>{c.sector}</div>
                </div>
                {c.open_jobs > 0 && <span className="badge success">{c.open_jobs} open</span>}
              </div>
              <div className="stat-label" style={{ marginTop: 14 }}>Typical campus package</div>
              <div style={{ fontWeight: 600, marginBottom: 8 }}>{c.ctc_by_tier[tier] || Object.values(c.ctc_by_tier)[0]}</div>
              <div className="stat-label">Roles</div>
              <div className="chip-wrap" style={{ marginBottom: 10 }}>{c.typical_roles.slice(0, 3).map((r) => <span key={r} className="chip">{r}</span>)}</div>
              {c.notes && <p style={{ fontSize: '0.85rem', color: 'var(--muted)', marginBottom: 10 }}>{c.notes}</p>}
              <div style={{ fontSize: '0.8rem', marginBottom: 12 }}>
                Skill fit: <strong>{c.fit_percent}%</strong>
                {c.matching_skills.length > 0 && <span style={{ color: 'var(--muted)' }}> · you have {c.matching_skills.slice(0, 4).join(', ')}</span>}
              </div>
              <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginTop: 'auto' }}>
                <a className="btn btn-primary btn-sm" href={c.careers_url} target="_blank" rel="noopener noreferrer"><ExternalLink size={14} /> Careers site</a>
                <button className="btn btn-secondary btn-sm" onClick={() => onOpenJobs(c.slug)}><BriefcaseBusiness size={14} /> See openings</button>
              </div>
            </div>
          ))}
        </div>
      )}
      <p style={{ fontSize: '0.78rem', color: 'var(--muted)', marginTop: 16 }}>Company names and logos are trademarks of their owners. Listings link to each company's own careers site.</p>
    </div>
  );
}

export function JobsPage({ onRefresh }) {
  const { navigate, params } = useRouter();
  const [tab, setTab] = useState(params.get('tab') === 'companies' ? 'companies' : 'matches');
  const [jobs, setJobs] = useState([]);
  const [meta, setMeta] = useState(null);
  const [market, setMarket] = useState(null);
  const [tracker, setTracker] = useState(null);
  const [loading, setLoading] = useState(true);
  const [syncing, setSyncing] = useState(false);
  const [busy, setBusy] = useState(false);
  const [banner, setBanner] = useState('');
  const [search, setSearch] = useState(params.get('q') || '');
  const [fromResume, setFromResume] = useState(params.get('from_resume') === '1');
  const [tier, setTier] = useState(params.get('tier') || '');
  const [companyFilter, setCompanyFilter] = useState(params.get('company') || '');
  const [directOnly, setDirectOnly] = useState(false);
  const [workMode, setWorkMode] = useState('All');
  const [level, setLevel] = useState('student');
  const [minMatch, setMinMatch] = useState(0);
  const autoSynced = useRef(false);

  const load = useCallback(async () => {
    const res = await api.getJobs({
      search, work_mode: workMode, level, min_match: minMatch,
      from_resume: fromResume ? 'true' : '', tier, company: companyFilter, direct_only: directOnly ? 'true' : '',
    });
    setJobs(res.jobs);
    setMeta(res);
    return res;
  }, [search, workMode, level, minMatch, fromResume, tier, companyFilter, directOnly]);

  const sync = useCallback(async (force = false) => {
    setSyncing(true);
    setBanner('');
    try {
      const res = await api.refreshJobs(force, fromResume);
      if (companyFilter) await api.refreshCompany(companyFilter, force).catch(() => null);
      const errs = res.report.filter((r) => r.status === 'error' && r.source !== 'lever' && r.source !== 'greenhouse');
      if (errs.length) setBanner(`Some sources could not be reached (${errs.map((e) => e.source).join(', ')}). Showing what we already have.`);
      await load();
    } catch (e) {
      setBanner(e.message);
    } finally {
      setSyncing(false);
    }
  }, [load]);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      setLoading(true);
      try {
        const res = await load();
        if (!cancelled && (res.sync.needs_refresh || (companyFilter && !autoSynced.current)) && !autoSynced.current) {
          autoSynced.current = true;
          await sync(false);
        }
      } catch (e) {
        if (!cancelled) setBanner(e.message);
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => { cancelled = true; };
  }, [load]); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    if (tab === 'market') api.getJobMarket().then(setMarket).catch((e) => setBanner(e.message));
    if (tab === 'tracker') api.getJobTracker().then(setTracker).catch((e) => setBanner(e.message));
  }, [tab]);

  const track = async (job, status, silent = false) => {
    setBusy(true);
    try {
      await api.trackJob(job.slug, status);
      if (!silent) {
        await load();
        if (tab === 'tracker') setTracker(await api.getJobTracker());
        if (status === 'applied') onRefresh?.();
      }
    } catch (e) {
      setBanner(e.message);
    } finally {
      setBusy(false);
    }
  };

  const plan = async (job) => {
    setBusy(true);
    try {
      await api.generateRoadmap({ target_role: job.title, focus_gaps: job.missing_skills.slice(0, 5), is_remedial: false });
      navigate('/roadmap');
    } catch (e) {
      setBanner(e.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h2><BriefcaseBusiness size={22} /> Job Board</h2>
          <p>Current openings pulled from live job sources and ranked against your Central Skill Profile. Every card links to the real posting.</p>
        </div>
        <button className="btn btn-secondary btn-sm" onClick={() => sync(true)} disabled={syncing}>
          {syncing ? <Loader2 size={14} className="spin" /> : <RefreshCw size={14} />} {syncing ? 'Fetching…' : 'Refresh jobs'}
        </button>
      </div>

      {banner && <div className="error-banner" style={{ marginBottom: 12 }}>{banner}</div>}
      {meta && !meta.sync.adzuna_configured && (
        <div className="card-subtle" style={{ padding: 12, marginBottom: 12, fontSize: '0.85rem' }}>
          Showing remote jobs only. Add free Adzuna keys to <code>backend/.env</code> to also pull India on-site and hybrid openings.
        </div>
      )}

      {fromResume && meta?.context && (
        <div className="card context-banner">
          <FileText size={20} />
          <div style={{ flex: 1 }}>
            {meta.context.available ? (
              <>
                <strong>Filtered by your resume</strong> ({meta.context.filename}). Showing jobs that use skills found in it.
                <div className="chip-wrap" style={{ marginTop: 8 }}>
                  {meta.context.skills.map((sk) => <span key={sk} className="chip strong">{sk}</span>)}
                </div>
                {meta.context.roles?.length > 0 && (
                  <div style={{ marginTop: 8, fontSize: '0.85rem', color: 'var(--muted)' }}>
                    Roles your resume already fits: {meta.context.roles.map((r) => `${r.role} (${r.fit_percent}%)`).join(' · ')}
                  </div>
                )}
              </>
            ) : (
              <>No resume found yet. <button className="btn btn-primary btn-sm" onClick={() => navigate('/resume')}>Upload your resume</button> to get jobs matched to it.</>
            )}
          </div>
          <button className="btn btn-secondary btn-sm" onClick={() => setFromResume(false)}>Show all jobs</button>
        </div>
      )}
      {companyFilter && (
        <div className="active-filter">
          Showing openings for <strong>{(meta?.jobs?.[0]?.company_info?.name) || companyFilter}</strong>
          <button className="btn btn-secondary btn-sm" onClick={() => setCompanyFilter('')}>Clear</button>
        </div>
      )}

      <div className="job-tabs">
        {[['matches', 'Matched jobs'], ['companies', 'Companies by campus tier'], ['tracker', 'My applications'], ['market', 'Skill demand']].map(([k, l]) => (
          <button key={k} className={`job-tab ${tab === k ? 'active' : ''}`} onClick={() => setTab(k)}>{l}</button>
        ))}
      </div>

      {tab === 'matches' && (
        <>
          <div className="card" style={{ marginBottom: '1.25rem', display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
            <input className="input" style={{ flex: 2, minWidth: 200 }} placeholder="Search role, company or skill…" value={search} onChange={(e) => setSearch(e.target.value)} />
            <select className="select" style={{ flex: 1, minWidth: 130 }} value={workMode} onChange={(e) => setWorkMode(e.target.value)}>
              <option>All</option><option>Remote</option><option>Hybrid</option><option>On-site</option>
            </select>
            <select className="select" style={{ flex: 1, minWidth: 160 }} value={level} onChange={(e) => setLevel(e.target.value)}>
              <option value="student">Fresher &amp; intern friendly</option>
              <option value="all">All experience levels</option>
            </select>
            <select className="select" style={{ flex: 1, minWidth: 130 }} value={minMatch} onChange={(e) => setMinMatch(Number(e.target.value))}>
              <option value={0}>Any match</option><option value={30}>30%+ match</option><option value={50}>50%+ match</option><option value={70}>70%+ match</option>
            </select>
            <select className="select" style={{ flex: 1, minWidth: 150 }} value={tier} onChange={(e) => setTier(e.target.value)}>
              <option value="">Any college tier</option><option value="1">Tier 1 companies</option><option value="2">Tier 2 companies</option><option value="3">Tier 3 companies</option>
            </select>
            <label className="check-inline"><input type="checkbox" checked={directOnly} onChange={(e) => setDirectOnly(e.target.checked)} /> Company site only</label>
            <label className="check-inline"><input type="checkbox" checked={fromResume} onChange={(e) => setFromResume(e.target.checked)} /> Match my resume</label>
          </div>

          {(loading || syncing) && jobs.length === 0 ? (
            <div className="card" style={{ display: 'flex', gap: 10, alignItems: 'center' }}><Loader2 size={18} className="spin" /> Finding openings that fit your skills…</div>
          ) : jobs.length === 0 ? (
            <div className="card">
              <h3>No matching openings yet</h3>
              <p style={{ color: 'var(--muted)', fontSize: '0.88rem' }}>
                Try &ldquo;All experience levels&rdquo;, lower the match filter, or add more skills to your profile. You can also search the big boards directly below.
              </p>
            </div>
          ) : (
            <div className="grid-2">
              {jobs.map((j) => <JobCard key={j.slug} job={j} onTrack={track} onPlan={plan} busy={busy} />)}
            </div>
          )}

          {meta?.external_links && (
            <div className="card-subtle" style={{ marginTop: 20, padding: 14 }}>
              <div className="stat-label">Also search directly (these sites do not offer a free data feed)</div>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, marginTop: 8 }}>
                {meta.external_links.map((l) => (
                  <a key={l.name} className="btn btn-secondary btn-sm" href={l.url} target="_blank" rel="noopener noreferrer"><Send size={13} /> {l.name}</a>
                ))}
              </div>
            </div>
          )}
        </>
      )}

      {tab === 'companies' && <CompaniesTab onOpenJobs={(slug) => { setCompanyFilter(slug); setTab('matches'); }} />}
      {tab === 'tracker' && <TrackerTab tracker={tracker} onTrack={track} />}
      {tab === 'market' && <MarketTab market={market} />}
    </div>
  );
}
