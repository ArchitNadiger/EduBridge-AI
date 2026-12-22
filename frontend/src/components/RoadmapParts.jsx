import React, { useEffect, useState } from 'react';
import { Award, BriefcaseBusiness, CheckCircle2, Clock, ExternalLink, Flag, FolderKanban, Library } from 'lucide-react';
import { api } from '../api';
import { CompanyLogo } from './CompanyLogo';

/** One large, airy roadmap step: number, title, subtopics, meta, milestone and actions. */
export function StepCard({ step, index, total, onToggle, onStudy }) {
  const isDone = step.status === 'completed' || step.status === 'done';
  const order = step.sequence_order || step.week || index + 1;
  return (
    <div className={`step-card ${isDone ? 'done' : ''}`}>
      <div className="step-rail">
        <div className="step-number">{isDone ? <CheckCircle2 size={26} /> : order}</div>
        {index < total - 1 && <div className="step-line" />}
      </div>
      <div className="step-body">
        <div className="step-head">
          <h3>{step.topic}</h3>
          <div className="badge-row" style={{ margin: 0 }}>
            <span className="badge">{step.difficulty || 'Intermediate'}</span>
            {step.estimated_hours && <span className="badge neutral"><Clock size={11} /> {step.estimated_hours} hours</span>}
            {isDone && <span className="badge success">Completed</span>}
          </div>
        </div>

        {step.subtopics?.length > 0 && (
          <div className="step-section">
            <div className="stat-label">What you will cover</div>
            <div className="chip-wrap">
              {step.subtopics.map((s) => <span key={s} className="chip">{s}</span>)}
            </div>
          </div>
        )}
        {step.prerequisites?.length > 0 && (
          <div className="step-section">
            <div className="stat-label">Before you start</div>
            <div style={{ fontSize: '0.9rem', color: 'var(--muted)' }}>{step.prerequisites.join(' · ')}</div>
          </div>
        )}
        {step.milestone && (
          <div className="step-milestone"><Flag size={16} /> <span><strong>Milestone:</strong> {step.milestone}</span></div>
        )}

        <div className="step-actions">
          {step.id && <button className="btn btn-secondary" onClick={onStudy}>Study this topic</button>}
          <button className={`btn ${isDone ? 'btn-primary' : 'btn-secondary'}`} onClick={onToggle}>
            <CheckCircle2 size={16} /> {isDone ? 'Completed' : 'Mark complete'}
          </button>
        </div>
      </div>
    </div>
  );
}

/** Everything the site knows about the chosen role, connected: skills, certifications, resources, projects, companies, jobs. */
export function RoleHub({ role, navigate }) {
  const [info, setInfo] = useState(null);
  useEffect(() => {
    let alive = true;
    setInfo(null);
    api.getRoleInfo(role).then((r) => alive && setInfo(r)).catch(() => alive && setInfo(null));
    return () => { alive = false; };
  }, [role]);
  if (!info) return null;
  return (
    <div className="card role-hub">
      <div style={{ display: 'flex', justifyContent: 'space-between', gap: 12, flexWrap: 'wrap' }}>
        <div>
          <span className="badge">{info.category}</span>
          <h3 style={{ margin: '8px 0 4px' }}>{info.name}</h3>
          <p style={{ color: 'var(--muted)', maxWidth: 680 }}>{info.summary}</p>
        </div>
        <div style={{ display: 'flex', gap: 8, alignItems: 'flex-start', flexWrap: 'wrap' }}>
          <button className="btn btn-secondary btn-sm" onClick={() => navigate(`/resources?role=${encodeURIComponent(info.name)}`)}><Library size={14} /> {info.counts.resources} resources</button>
          <button className="btn btn-secondary btn-sm" onClick={() => navigate('/projects')}><FolderKanban size={14} /> {info.counts.projects} projects</button>
          <button className="btn btn-primary btn-sm" onClick={() => navigate(`/jobs?q=${encodeURIComponent(info.job_search_term)}`)}><BriefcaseBusiness size={14} /> Find jobs</button>
        </div>
      </div>

      <div className="role-hub-grid">
        <div>
          <div className="stat-label">Core skills</div>
          <div className="chip-wrap">{info.required.map((s) => <span key={s} className="chip strong">{s}</span>)}</div>
          {info.preferred.length > 0 && (
            <>
              <div className="stat-label" style={{ marginTop: 14 }}>Nice to have</div>
              <div className="chip-wrap">{info.preferred.map((s) => <span key={s} className="chip">{s}</span>)}</div>
            </>
          )}
        </div>
        <div>
          <div className="stat-label"><Award size={13} /> Certifications that help</div>
          <ul className="plain-list">{info.certifications.map((c) => <li key={c}>{c}</li>)}</ul>
          <div className="stat-label" style={{ marginTop: 14 }}>Companies that hire for this</div>
          <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
            {info.typical_companies.slice(0, 8).map((c) => (
              <button key={c.slug} className="company-pill" onClick={() => navigate(`/jobs?company=${c.slug}`)} title={c.name}>
                <CompanyLogo name={c.name} domain={c.domain} size={22} /> {c.name}
              </button>
            ))}
          </div>
        </div>
      </div>

      {info.top_resources.length > 0 && (
        <div style={{ marginTop: 16 }}>
          <div className="stat-label">Start learning</div>
          <div className="role-hub-links">
            {info.top_resources.slice(0, 6).map((r) => (
              <a key={r.url} href={r.url} target="_blank" rel="noopener noreferrer" className="role-link">
                <span>{r.title}</span><span className="badge neutral">{r.type}</span><ExternalLink size={12} />
              </a>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
