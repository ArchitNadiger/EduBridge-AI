import React, { useEffect, useState } from 'react';
import { ArrowRight, BriefcaseBusiness, CheckCircle2, FileText, FileUp, RefreshCw, ShieldAlert, Trash2 } from 'lucide-react';
import { api } from '../api';
import { useRouter } from '../router';

export function ResumeUploadPage({ onRefresh }) {
  const { navigate } = useRouter();
  const [resumes, setResumes] = useState([]);
  const [activeResume, setActiveResume] = useState(null);
  const [pasteText, setPasteText] = useState('');
  const [showPasteFallback, setShowPasteFallback] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const loadResumes = async () => {
    const res = await api.getResumes();
    setResumes(res.resumes);
    if (res.resumes.length && !activeResume) {
      setActiveResume(res.resumes[0]);
    }
  };

  useEffect(() => {
    loadResumes();
  }, []);

  const handleFileChange = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setBusy(true);
    setError('');
    setSuccess('');
    try {
      const res = await api.uploadResume(file);
      setSuccess(`Parsed '${res.filename}' with PyMuPDF. Review extracted skills before adding them to your Central Profile.`);
      const updated = await api.getResumes();
      setResumes(updated.resumes);
      setActiveResume(updated.resumes[0] || null);
      onRefresh();
    } catch (err) {
      setError(err.message);
      if (err.status === 422) {
        setShowPasteFallback(true);
      }
    } finally {
      setBusy(false);
    }
  };

  const handleAnalyzePaste = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError('');
    try {
      await api.analyzeResumeText({ filename: 'pasted_resume.txt', text: pasteText });
      setSuccess('Analyzed pasted resume text! Review extracted skills below.');
      setPasteText('');
      setShowPasteFallback(false);
      const updated = await api.getResumes();
      setResumes(updated.resumes);
      setActiveResume(updated.resumes[0] || null);
      onRefresh();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const handleReprocess = async (id) => {
    setBusy(true);
    try {
      await api.reprocessResume(id);
      const updated = await api.getResumes();
      setResumes(updated.resumes);
      setActiveResume(updated.resumes.find((r) => r.id === id) || updated.resumes[0]);
      setSuccess('Resume reprocessed cleanly.');
    } finally {
      setBusy(false);
    }
  };

  const handleDelete = async (id) => {
    await api.deleteResume(id);
    const updated = await api.getResumes();
    setResumes(updated.resumes);
    setActiveResume(updated.resumes[0] || null);
    onRefresh();
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h2>Resume Upload, PyMuPDF Extraction & Gap Analysis</h2>
          <p>Private student-only PDF processing with scanned-PDF fallback and manual skill confirmation.</p>
        </div>
        {activeResume && (
          <button className="btn btn-primary" onClick={() => navigate('/resume/review')}>
            Review & Confirm Skills
          </button>
        )}
      </div>

      {error && <div className="error-banner">{error}</div>}
      {success && <div className="success-banner">{success}</div>}

      <div className="grid-2">
        <div className="card">
          <h3><FileUp size={18} /> Upload PDF Resume (Max 5 MB)</h3>
          <p style={{ color: 'var(--muted)', fontSize: '0.86rem', marginBottom: '0.85rem' }}>
            Uploaded files are stored privately, validated for PDF format, parsed with PyMuPDF, and analyzed with NLP skill extraction.
          </p>
          <input type="file" accept=".pdf,application/pdf" onChange={handleFileChange} disabled={busy} />
          {busy && <div style={{ marginTop: '0.7rem', color: '#a5b4fc' }}>Extracting text and skills...</div>}

          <div style={{ marginTop: '1rem' }}>
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={() => setShowPasteFallback(!showPasteFallback)}
            >
              {showPasteFallback ? 'Hide Text Fallback' : 'Scanned PDF? Paste Resume Text Instead'}
            </button>
          </div>

          {showPasteFallback && (
            <form onSubmit={handleAnalyzePaste} style={{ marginTop: '0.85rem' }}>
              <textarea
                className="textarea"
                rows={5}
                required
                minLength={30}
                value={pasteText}
                onChange={(e) => setPasteText(e.target.value)}
                placeholder="Paste your resume text here if your PDF is image-based/scanned..."
              />
              <button className="btn btn-primary btn-sm" style={{ marginTop: '0.5rem' }} disabled={busy}>
                Analyze Resume Text
              </button>
            </form>
          )}
        </div>

        <div className="card">
          <h3><FileText size={18} /> Previous Uploads & Status</h3>
          {resumes.length === 0 ? (
            <div className="empty-state">No resumes uploaded yet. Upload a PDF to discover extracted skills and ATS feedback.</div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
              {resumes.map((r) => (
                <div
                  key={r.id}
                  className="card-subtle"
                  style={{
                    borderColor: activeResume?.id === r.id ? 'var(--primary)' : undefined,
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    gap: '0.5rem',
                  }}
                >
                  <div style={{ cursor: 'pointer', flex: 1 }} onClick={() => setActiveResume(r)}>
                    <div style={{ fontWeight: 600, fontSize: '0.9rem' }}>{r.filename}</div>
                    <div style={{ fontSize: '0.76rem', color: 'var(--muted)' }}>
                      Status: {r.processing_status} • ATS: {r.ats_score}% • {r.extracted_skills.length} skills
                    </div>
                  </div>
                  <div style={{ display: 'flex', gap: '0.35rem' }}>
                    <button className="btn btn-secondary btn-sm" onClick={() => handleReprocess(r.id)} title="Reprocess">
                      <RefreshCw size={13} />
                    </button>
                    <button className="btn btn-danger btn-sm" onClick={() => handleDelete(r.id)} title="Delete Resume">
                      <Trash2 size={13} />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {activeResume && (
        <div className="grid-2">
          <div className="card">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
              <h3 style={{ marginBottom: 0 }}>Extracted Information ({activeResume.filename})</h3>
              <span className="badge success">ATS Score: {activeResume.ats_score}%</span>
            </div>

            <div style={{ fontSize: '0.82rem', color: 'var(--muted)' }}>
              NLP Engine: {activeResume.parsed_sections?.nlp_engine || 'NLP Taxonomy'}
            </div>

            <div style={{ fontSize: '0.82rem', color: 'var(--muted)', marginTop: '0.75rem' }}>
              Extracted Technical Skills (Resume Claimed — Review Before Profile Commit)
            </div>
            <div className="badge-row" style={{ marginBottom: '0.9rem' }}>
              {activeResume.extracted_skills.map((s) => (
                <span key={s} className="badge warning">{s}</span>
              ))}
            </div>

            {activeResume.parsed_sections?.ats_breakdown && (
              <div style={{ margin: '0.5rem 0 1rem' }}>
                <div style={{ fontSize: '0.82rem', color: 'var(--muted)', marginBottom: 8 }}>How your ATS score is built</div>
                {Object.values(activeResume.parsed_sections.ats_breakdown.components).map((c) => (
                  <div key={c.label} className="ats-row" title={c.tip || 'Looks good'}>
                    <span>{c.label}</span>
                    <div className="job-bar"><div className={c.points >= c.max * 0.8 ? 'ok' : c.points >= c.max * 0.4 ? 'mid' : 'gap'} style={{ width: `${Math.max((c.points / c.max) * 100, 3)}%` }} /></div>
                    <span style={{ color: 'var(--muted)', fontSize: '0.78rem' }}>{c.points}/{c.max}</span>
                  </div>
                ))}
              </div>
            )}

            {activeResume.feedback?.length > 0 && (
              <>
                <div style={{ fontSize: '0.82rem', color: 'var(--muted)' }}>ATS Improvement Tips</div>
                <ul style={{ paddingLeft: '1.2rem', color: 'var(--text)', fontSize: '0.85rem', marginTop: '0.3rem' }}>
                  {activeResume.feedback.map((f) => <li key={f}>{f}</li>)}
                </ul>
              </>
            )}

            <div style={{ marginTop: '1rem' }}>
              <button className="btn btn-primary btn-sm" onClick={() => navigate('/resume/review')}>
                Review & Confirm Extracted Skills
              </button>
            </div>
          </div>

          <div className="card">
            <h3><ShieldAlert size={18} color="#f59e0b" /> Resume vs Target Role Skill Gaps</h3>
            <div style={{ fontSize: '0.85rem', color: 'var(--muted)' }}>
              Target Role: <strong>{activeResume.skill_gaps?.target_role}</strong>
              {activeResume.skill_gaps?.role_fit_percent !== undefined && <> · Role fit: <strong>{activeResume.skill_gaps.role_fit_percent}%</strong></>}
            </div>

            <div style={{ fontSize: '0.8rem', color: 'var(--muted)', marginTop: '0.75rem' }}>Already Present</div>
            <div className="badge-row">
              {activeResume.skill_gaps?.already_present?.map((s) => <span key={s} className="badge success">{s}</span>)}
            </div>

            <div style={{ fontSize: '0.8rem', color: 'var(--muted)', marginTop: '0.75rem' }}>Missing Required Skills</div>
            <div className="badge-row">
              {activeResume.skill_gaps?.missing_required_skills?.length ? (
                activeResume.skill_gaps.missing_required_skills.map((s) => <span key={s} className="badge danger">{s}</span>)
              ) : (
                <span className="badge success">All required skills covered!</span>
              )}
            </div>

            {activeResume.skill_gaps?.in_profile_not_on_resume?.length > 0 && (
              <div className="callout">
                <strong>On your profile but not on your resume:</strong> {activeResume.skill_gaps.in_profile_not_on_resume.join(', ')}. Add them to your resume with a project line as proof.
              </div>
            )}

            {activeResume.skill_gaps?.next_actions?.length > 0 && (
              <div style={{ marginTop: '1rem' }}>
                <div style={{ fontSize: '0.8rem', color: 'var(--muted)', marginBottom: 8 }}>Close the gap: your next moves</div>
                {activeResume.skill_gaps.next_actions.map((a) => (
                  <div key={a.skill} className="action-row">
                    <strong>{a.skill}</strong>
                    <span>
                      <button className="btn btn-secondary btn-sm" onClick={() => navigate(a.learn)}>Learn</button>{' '}
                      <button className="btn btn-secondary btn-sm" onClick={() => navigate(a.practice)}>Build</button>{' '}
                      <button className="btn btn-secondary btn-sm" onClick={() => navigate(a.verify)}>Verify</button>
                    </span>
                  </div>
                ))}
              </div>
            )}

            <div style={{ fontSize: '0.78rem', color: 'var(--primary)', marginTop: '0.85rem' }}>
              {activeResume.skill_gaps?.note}
            </div>
          </div>

          {activeResume.skill_gaps?.best_fit_roles?.length > 0 && (
            <div className="card">
              <h3>Roles your resume already fits</h3>
              <p style={{ color: 'var(--muted)', fontSize: '0.88rem', marginBottom: 12 }}>Compared against every role in the catalog, not just your target.</p>
              {activeResume.skill_gaps.best_fit_roles.map((r) => (
                <div key={r.role} className="ats-row">
                  <span>{r.role}</span>
                  <div className="job-bar"><div className={r.fit_percent >= 60 ? 'ok' : r.fit_percent >= 35 ? 'mid' : 'gap'} style={{ width: `${Math.max(r.fit_percent, 3)}%` }} /></div>
                  <span style={{ color: 'var(--muted)', fontSize: '0.78rem' }}>{r.fit_percent}%</span>
                </div>
              ))}
            </div>
          )}

          <div className="card cta-card">
            <div>
              <h3><BriefcaseBusiness size={20} /> Ready to apply?</h3>
              <p style={{ color: 'var(--muted)', maxWidth: 520 }}>
                Open the Job Board pre-filtered by the skills and best-fit roles found in this resume, with direct links to company career sites.
              </p>
            </div>
            <button className="btn btn-primary" onClick={() => navigate('/jobs?from_resume=1')}>
              Find recommended jobs <ArrowRight size={16} />
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

export function ExtractedSkillsReviewPage({ onRefresh }) {
  const { navigate } = useRouter();
  const [resume, setResume] = useState(null);
  const [selected, setSelected] = useState({});
  const [customSkill, setCustomSkill] = useState('');
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState('');

  useEffect(() => {
    api.getResumes().then((res) => {
      const latest = res.resumes[0];
      if (latest) {
        setResume(latest);
        const init = {};
        (latest.review_skills || []).forEach((s) => {
          init[s.skill_name] = s.status !== 'rejected';
        });
        setSelected(init);
      }
    });
  }, []);

  const handleConfirm = async () => {
    if (!resume) return;
    setBusy(true);
    try {
      const confirmed = Object.entries(selected).filter(([, ok]) => ok).map(([name]) => name);
      const rejected = Object.entries(selected).filter(([, ok]) => !ok).map(([name]) => name);
      const custom = customSkill.split(',').map((s) => s.trim()).filter(Boolean);
      const res = await api.confirmResumeSkills(resume.id, {
        confirmed_skills: confirmed,
        rejected_skills: rejected,
        custom_skills: custom,
      });
      setMsg(res.message);
      await onRefresh();
    } finally {
      setBusy(false);
    }
  };

  if (!resume) {
    return (
      <div className="empty-state">
        No resume found to review.{' '}
        <button className="btn btn-primary btn-sm" onClick={() => navigate('/resume')}>Upload Resume</button>
      </div>
    );
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h2>Review Extracted Resume Skills</h2>
          <p>Confirm or uncheck skills extracted from <strong>{resume.filename}</strong> before saving to your Central Skill Profile.</p>
        </div>
        <button className="btn btn-secondary" onClick={() => navigate('/resume')}>Back to Resume Upload</button>
      </div>

      {msg && (
        <div className="success-banner">
          {msg}{' '}
          <button className="btn btn-secondary btn-sm" style={{ marginLeft: '0.6rem' }} onClick={() => navigate('/skills')}>
            View Central Skill Profile
          </button>
          <button className="btn btn-primary btn-sm" style={{ marginLeft: '0.6rem' }} onClick={() => navigate('/jobs?from_resume=1')}>
            Find recommended jobs
          </button>
        </div>
      )}

      <div className="card">
        <p style={{ fontSize: '0.84rem', color: 'var(--warning-text, #b45309)', marginBottom: '1rem' }}>
          Note: Confirmed resume skills are recorded with source <code>resume_extracted</code> and remain unverified until demonstrated in game assessments or projects.
        </p>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem', marginBottom: '1rem' }}>
          {(resume.review_skills || []).map((item) => (
            <label key={item.id} className="card-subtle" style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '1rem', cursor: 'pointer' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                <input
                  type="checkbox"
                  checked={Boolean(selected[item.skill_name])}
                  onChange={(e) => setSelected((prev) => ({ ...prev, [item.skill_name]: e.target.checked }))}
                />
                <div>
                  <strong>{item.skill_name}</strong> <span className="badge neutral">{item.category}</span>
                  <div style={{ fontSize: '0.78rem', color: 'var(--muted)', marginTop: '0.15rem' }}>{item.context_snippet}</div>
                </div>
              </div>
              <span className={`badge ${selected[item.skill_name] ? 'success' : 'danger'}`}>
                {selected[item.skill_name] ? 'Confirm' : 'Reject'}
              </span>
            </label>
          ))}
        </div>

        <div className="form-group">
          <label>Add Missing Skills Manually (comma-separated, optional)</label>
          <input className="input" value={customSkill} onChange={(e) => setCustomSkill(e.target.value)} placeholder="e.g., Pytest, Tailwind CSS" />
        </div>

        <button className="btn btn-primary" onClick={handleConfirm} disabled={busy}>
          <CheckCircle2 size={16} /> {busy ? 'Updating Skill Profile...' : 'Confirm Selected Skills to Central Profile'}
        </button>
      </div>
    </div>
  );
}
