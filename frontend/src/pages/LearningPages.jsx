import React, { useEffect, useState } from 'react';
import {
  ArrowLeft,
  Award,
  BookOpen,
  CheckCircle2,
  Clock,
  Compass,
  ExternalLink,
  Gamepad2,
  Map as MapIcon,
  Shield,
  Sparkles,
  Video,
} from 'lucide-react';
import { api } from '../api';
import { RoleSelect } from '../components/RoleSelect';
import { RoleHub, StepCard } from '../components/RoadmapParts';
import { useRouter } from '../router';

export function RoadmapPage({ student, onRefresh }) {
  const { navigate } = useRouter();
  const [roadmaps, setRoadmaps] = useState([]);
  const [targetRole, setTargetRole] = useState(student?.career_goal || 'Full Stack AI Engineer');
  const [isRemedial, setIsRemedial] = useState(false);
  const [busy, setBusy] = useState(false);

  const loadRoadmaps = async () => {
    const res = await api.getRoadmaps();
    setRoadmaps(res.roadmaps);
  };

  useEffect(() => {
    loadRoadmaps();
  }, []);

  const handleGenerate = async () => {
    setBusy(true);
    try {
      await api.generateRoadmap({ target_role: targetRole, is_remedial: isRemedial });
      await loadRoadmaps();
      onRefresh();
    } finally {
      setBusy(false);
    }
  };

  const handleToggle = async (roadmap, step) => {
    if (step.id) {
      const next = step.status === 'completed' ? 'in_progress' : 'completed';
      await api.updateTopicStatus(roadmap.id, step.id, next);
    } else {
      await api.toggleRoadmapStep(roadmap.id, step.week);
    }
    await loadRoadmaps();
    onRefresh();
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h2>AI-Powered Personalized Learning Roadmaps</h2>
          <p>Adapts automatically to your semester, target role, skill profile, and detected knowledge gaps.</p>
        </div>
      </div>

      <div className="card" style={{ marginBottom: '1.35rem' }}>
        <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap', alignItems: 'flex-end' }}>
          <div style={{ flex: 1, minWidth: '220px' }}>
            <label style={{ fontSize: '0.8rem', color: 'var(--muted)' }}>Target Role</label>
            <RoleSelect value={targetRole} onChange={(v) => setTargetRole(v)} />
          </div>
          <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', paddingBottom: '0.55rem', fontSize: '0.88rem' }}>
            <input type="checkbox" checked={isRemedial} onChange={(e) => setIsRemedial(e.target.checked)} />
            <span>Prioritize Knowledge Gaps (Remedial Mode)</span>
          </label>
          <button className="btn btn-primary" onClick={handleGenerate} disabled={busy}>
            <Sparkles size={16} /> {busy ? 'Generating...' : 'Generate Adaptive Roadmap'}
          </button>
        </div>
      </div>

      <RoleHub role={targetRole} navigate={navigate} />

      {roadmaps.length === 0 ? (
        <div className="empty-state">No roadmaps yet. Generate your personalized roadmap above!</div>
      ) : (
        roadmaps.map((rm) => (
          <div key={rm.id} className="card" style={{ marginBottom: '1.25rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '1rem', flexWrap: 'wrap', marginBottom: '0.9rem' }}>
              <div>
                <h3 style={{ marginBottom: '0.2rem' }}><Compass size={18} /> {rm.title}</h3>
                <div style={{ fontSize: '0.8rem', color: 'var(--muted)' }}>
                  {rm.generated_by} • {rm.completed_topics}/{rm.total_topics} topics completed ({rm.progress_percent}%)
                </div>
                {rm.adaptation_reason && (
                  <div style={{ fontSize: '0.8rem', color: '#a5b4fc', marginTop: '0.25rem' }}>{rm.adaptation_reason}</div>
                )}
              </div>
              {rm.is_remedial && <span className="badge warning">Adaptive Remedial Plan</span>}
            </div>

            <div className="progress-bar" style={{ marginBottom: '1rem' }}>
              <div className="progress-fill" style={{ width: `${rm.progress_percent}%` }} />
            </div>

            <div className="step-timeline">
              {rm.steps.map((step, idx) => (
                <StepCard
                  key={step.id || idx}
                  step={step}
                  index={idx}
                  total={rm.steps.length}
                  onToggle={() => handleToggle(rm, step)}
                  onStudy={() => navigate(`/roadmap/topic/${step.id}`)}
                />
              ))}
            </div>
          </div>
        ))
      )}
    </div>
  );
}

export function TopicLearningPage({ topicId, onRefresh }) {
  const { navigate } = useRouter();
  const [data, setData] = useState(null);
  const [busy, setBusy] = useState(false);

  const load = async () => {
    const res = await api.getTopicDetail(topicId);
    setData(res);
  };

  useEffect(() => {
    load();
  }, [topicId]);

  const handleToggle = async () => {
    if (!data) return;
    setBusy(true);
    try {
      const next = data.topic.status === 'completed' ? 'in_progress' : 'completed';
      await api.updateTopicStatus(data.topic.roadmap_id, data.topic.id, next);
      await load();
      onRefresh();
    } finally {
      setBusy(false);
    }
  };

  if (!data) return <div className="card">Loading topic details...</div>;
  const { topic, matched_resources, related_challenges } = data;

  return (
    <div>
      <button className="btn btn-secondary btn-sm" style={{ marginBottom: '1rem' }} onClick={() => navigate('/roadmap')}>
        <ArrowLeft size={14} /> Back to Roadmaps
      </button>

      <div className="page-header">
        <div>
          <h2>{topic.topic}</h2>
          <p>{topic.subject} • {topic.difficulty} • Est. {topic.estimated_hours} hrs</p>
        </div>
        <button className="btn btn-primary" onClick={handleToggle} disabled={busy}>
          <CheckCircle2 size={16} /> {topic.status === 'completed' ? 'Completed (+XP Earned)' : 'Mark Topic Completed'}
        </button>
      </div>

      <div className="grid-2">
        <div className="card">
          <h3>Learning Objectives & Subtopics</h3>
          <div style={{ fontSize: '0.84rem', color: 'var(--muted)', marginBottom: '0.4rem' }}>Subtopics</div>
          <div className="badge-row" style={{ marginBottom: '1rem' }}>
            {topic.subtopics.map((s) => <span key={s} className="badge">{s}</span>)}
          </div>
          <div style={{ fontSize: '0.84rem', color: 'var(--muted)', marginBottom: '0.4rem' }}>Prerequisites</div>
          <div className="badge-row" style={{ marginBottom: '1rem' }}>
            {topic.prerequisites.length ? topic.prerequisites.map((p) => <span key={p} className="badge neutral">{p}</span>) : <span className="badge success">None</span>}
          </div>
          <div style={{ fontSize: '0.84rem', color: 'var(--muted)', marginBottom: '0.4rem' }}>Objectives</div>
          <ul style={{ paddingLeft: '1.2rem', color: '#cbd5e1', fontSize: '0.88rem' }}>
            {topic.learning_objectives.map((o) => <li key={o}>{o}</li>)}
          </ul>
        </div>

        <div className="card">
          <h3><BookOpen size={18} /> Curated Resources for This Topic</h3>
          {matched_resources.length ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.65rem' }}>
              {matched_resources.map((r) => (
                <div key={r.slug} className="card-subtle">
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <a href={r.url} target="_blank" rel="noreferrer" style={{ color: '#c7d2fe', fontWeight: 600, fontSize: '0.9rem', display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                      {r.title} <ExternalLink size={13} />
                    </a>
                    <span className="badge">{r.resource_type}</span>
                  </div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--muted)', marginTop: '0.25rem' }}>{r.description}</div>
                </div>
              ))}
            </div>
          ) : (
            <div className="empty-inline">Explore our full Learning Resources library for supplemental guides.</div>
          )}

          {related_challenges.length > 0 && (
            <div style={{ marginTop: '1rem' }}>
              <button className="btn btn-primary btn-sm" onClick={() => navigate(`/games/${related_challenges[0].game_type}`)}>
                <Gamepad2 size={15} /> Practice Related Game Challenge
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export function LearningResourcesPage({ onRefresh }) {
  const { params } = useRouter();
  const [resources, setResources] = useState([]);
  const [facets, setFacets] = useState({ types: [], subjects: [], costs: [], total: 0 });
  const [search, setSearch] = useState(params.get('q') || '');
  const [resourceType, setResourceType] = useState('All');
  const [subject, setSubject] = useState('All');
  const [cost, setCost] = useState('All');
  const [difficulty, setDifficulty] = useState('All');
  const [role, setRole] = useState(params.get('role') || 'All');
  const [skill] = useState(params.get('skill') || '');
  const [shown, setShown] = useState(24);

  const load = async () => {
    const res = await api.getResources({ resource_type: resourceType, difficulty, subject, cost, role, skill, search });
    setResources(res.resources);
    setFacets(res.facets);
    setShown(24);
  };

  useEffect(() => {
    load();
  }, [resourceType, difficulty, subject, cost, role, search]); // eslint-disable-line react-hooks/exhaustive-deps

  const handleToggle = async (resItem, field) => {
    await api.toggleResource(resItem.id, { [field]: !resItem[field] });
    await load();
    onRefresh();
  };

  const typeIcon = { Certification: Award, 'Video Channel': Video, 'Video Course': Video, 'Lab / CTF': Shield, Roadmap: MapIcon };

  return (
    <div>
      <div className="page-header">
        <div>
          <h2>Learning Library</h2>
          <p>
            {facets.total} curated resources: official docs, video classes, free courses, hands-on labs and industry certifications, from Python and C++ to
            AI agents, Claude, Google Antigravity and full cybersecurity paths.
          </p>
        </div>
      </div>

      <div className="card filter-bar">
        <input className="input" style={{ flex: 2, minWidth: 220 }} placeholder="Search: python, LLM, cybersecurity, CCNA, Claude…" value={search} onChange={(e) => setSearch(e.target.value)} />
        <select className="select" value={subject} onChange={(e) => setSubject(e.target.value)}>
          <option value="All">All domains</option>
          {facets.subjects.map((x) => <option key={x}>{x}</option>)}
        </select>
        <select className="select" value={resourceType} onChange={(e) => setResourceType(e.target.value)}>
          <option value="All">All formats</option>
          {facets.types.map((x) => <option key={x}>{x}</option>)}
        </select>
        <select className="select" value={cost} onChange={(e) => setCost(e.target.value)}>
          <option value="All">Any cost</option>
          <option>Free</option><option>Freemium</option><option>Paid</option>
        </select>
        <select className="select" value={difficulty} onChange={(e) => setDifficulty(e.target.value)}>
          <option value="All">Any level</option>
          <option>Beginner</option><option>Intermediate</option><option>Advanced</option>
        </select>
      </div>
      {(role !== 'All' || skill) && (
        <div className="active-filter">
          Showing resources {role !== 'All' && <>for <strong>{role}</strong></>} {skill && <>teaching <strong>{skill}</strong></>}
          <button className="btn btn-secondary btn-sm" onClick={() => { setRole('All'); window.history.replaceState({}, '', '/resources'); load(); }}>Clear</button>
        </div>
      )}
      <div style={{ color: 'var(--muted)', fontSize: '0.85rem', margin: '0 0 12px' }}>{resources.length} results</div>

      <div className="resource-grid">
        {resources.slice(0, shown).map((r) => {
          const Icon = typeIcon[r.resource_type] || BookOpen;
          return (
            <div key={r.slug} className="card resource-card">
              <div className="resource-top">
                <span className="resource-icon"><Icon size={20} /></span>
                <div style={{ flex: 1 }}>
                  <div className="badge-row" style={{ margin: 0 }}>
                    <span className="badge">{r.resource_type}</span>
                    <span className="badge neutral">{r.difficulty}</span>
                    <span className={`badge ${String(r.cost).startsWith('Free') ? 'success' : 'warning'}`}>{r.cost}</span>
                  </div>
                </div>
              </div>
              <h3 style={{ marginTop: 12 }}>{r.title}</h3>
              <div style={{ fontSize: '0.8rem', color: 'var(--muted)', marginBottom: 8 }}>{r.source} · {r.subject}</div>
              <p style={{ fontSize: '0.9rem', color: 'var(--muted)', marginBottom: 10 }}>{r.description}</p>
              {r.skills?.length > 0 && <div className="chip-wrap" style={{ marginBottom: 10 }}>{r.skills.slice(0, 5).map((s) => <span key={s} className="chip">{s}</span>)}</div>}
              {r.recommendation_reason && <div style={{ fontSize: '0.8rem', color: 'var(--primary)', marginBottom: 12 }}>{r.recommendation_reason}</div>}
              <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap', marginTop: 'auto' }}>
                <a className="btn btn-primary btn-sm" href={r.url} target="_blank" rel="noopener noreferrer">
                  Open <ExternalLink size={13} />
                </a>
                <button className={`btn btn-sm ${r.is_saved ? 'btn-primary' : 'btn-secondary'}`} onClick={() => handleToggle(r, 'is_saved')}>
                  {r.is_saved ? 'Saved' : 'Save'}
                </button>
                <button className={`btn btn-sm ${r.is_completed ? 'btn-primary' : 'btn-secondary'}`} onClick={() => handleToggle(r, 'is_completed')}>
                  <CheckCircle2 size={14} /> {r.is_completed ? 'Done' : 'Mark done'}
                </button>
              </div>
            </div>
          );
        })}
      </div>
      {resources.length > shown && (
        <div style={{ textAlign: 'center', margin: '1.5rem 0' }}>
          <button className="btn btn-secondary" onClick={() => setShown(shown + 24)}>Show more ({resources.length - shown} left)</button>
        </div>
      )}
      {resources.length === 0 && <div className="empty-state">No resources match these filters. Try a broader search.</div>}
    </div>
  );
}
