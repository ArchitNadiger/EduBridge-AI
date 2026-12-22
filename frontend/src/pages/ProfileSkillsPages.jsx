import React, { useEffect, useState } from 'react';
import { CheckCircle2, Cpu, Plus, ShieldAlert, ShieldCheck, Trash2, User } from 'lucide-react';
import { api } from '../api';
import { RoleSelect } from '../components/RoleSelect';
import { useRouter } from '../router';

export function ProfilePage({ student, onRefresh }) {
  const [form, setForm] = useState({
    full_name: student?.full_name || '',
    usn: student?.usn || '',
    college: student?.college || '',
    branch: student?.branch || '',
    degree: student?.degree || 'B.E.',
    semester: student?.semester || 6,
    graduation_year: student?.graduation_year || 2027,
    career_goal: student?.career_goal || '',
    preferred_languages: (student?.preferred_languages || []).join(', '),
    interests: (student?.interests || []).join(', '),
    learning_goals: student?.learning_goals || '',
  });
  const [savedMsg, setSavedMsg] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const handleSave = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError('');
    setSavedMsg('');
    try {
      await api.updateProfile({
        full_name: form.full_name,
        usn: form.usn,
        college: form.college,
        branch: form.branch,
        degree: form.degree,
        semester: Number(form.semester),
        graduation_year: Number(form.graduation_year),
        career_goal: form.career_goal,
        preferred_languages: form.preferred_languages.split(',').map((s) => s.trim()).filter(Boolean),
        interests: form.interests.split(',').map((s) => s.trim()).filter(Boolean),
        learning_goals: form.learning_goals,
      });
      await onRefresh();
      setSavedMsg('Profile updated and synced to Central Student Skill Profile.');
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h2>Student Academic & Career Profile</h2>
          <p>Changes here immediately update your personalized roadmap and internship matcher.</p>
        </div>
      </div>

      {savedMsg && <div className="success-banner">{savedMsg}</div>}
      {error && <div className="error-banner">{error}</div>}

      <form className="card" onSubmit={handleSave}>
        <div className="grid-2" style={{ marginBottom: 0 }}>
          <div className="form-group">
            <label>Full Name</label>
            <input className="input" required value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
          </div>
          <div className="form-group">
            <label>USN / Student ID</label>
            <input className="input" value={form.usn} onChange={(e) => setForm({ ...form, usn: e.target.value })} />
          </div>
          <div className="form-group">
            <label>College</label>
            <input className="input" value={form.college} onChange={(e) => setForm({ ...form, college: e.target.value })} />
          </div>
          <div className="form-group">
            <label>Department / Branch</label>
            <input className="input" value={form.branch} onChange={(e) => setForm({ ...form, branch: e.target.value })} />
          </div>
          <div className="form-group">
            <label>Degree</label>
            <input className="input" value={form.degree} onChange={(e) => setForm({ ...form, degree: e.target.value })} />
          </div>
          <div className="form-group">
            <label>Semester & Graduation Year</label>
            <div style={{ display: 'flex', gap: '0.6rem' }}>
              <input className="input" type="number" min={1} max={8} value={form.semester} onChange={(e) => setForm({ ...form, semester: e.target.value })} />
              <input className="input" type="number" min={2020} max={2035} value={form.graduation_year} onChange={(e) => setForm({ ...form, graduation_year: e.target.value })} />
            </div>
          </div>
        </div>

        <div className="form-group">
          <label>Target Career Role</label>
          <RoleSelect value={form.career_goal} onChange={(v) => setForm({ ...form, career_goal: v })} />
        </div>

        <div className="form-group">
          <label>Preferred Programming Languages (comma-separated)</label>
          <input className="input" value={form.preferred_languages} onChange={(e) => setForm({ ...form, preferred_languages: e.target.value })} />
        </div>

        <div className="form-group">
          <label>Technical Interests (comma-separated)</label>
          <input className="input" value={form.interests} onChange={(e) => setForm({ ...form, interests: e.target.value })} />
        </div>

        <div className="form-group">
          <label>Learning Goals</label>
          <textarea className="textarea" rows={3} value={form.learning_goals} onChange={(e) => setForm({ ...form, learning_goals: e.target.value })} />
        </div>

        <button className="btn btn-primary" disabled={busy}>
          <User size={16} /> {busy ? 'Saving...' : 'Save Student Profile'}
        </button>
      </form>
    </div>
  );
}

export function CentralSkillProfilePage({ onRefresh }) {
  const { navigate } = useRouter();
  const [profile, setProfile] = useState(null);
  const [newSkill, setNewSkill] = useState('');
  const [level, setLevel] = useState('Intermediate');
  const [busy, setBusy] = useState(false);

  const load = async () => {
    const data = await api.getSkillProfile();
    setProfile(data);
  };

  useEffect(() => {
    load();
  }, []);

  const handleAddSkill = async (e) => {
    e.preventDefault();
    if (!newSkill.trim()) return;
    setBusy(true);
    try {
      const updated = await api.addSkill({ skill_name: newSkill.trim(), self_reported_level: level });
      setProfile(updated);
      setNewSkill('');
      onRefresh();
    } finally {
      setBusy(false);
    }
  };

  const handleDelete = async (id) => {
    const updated = await api.deleteSkill(id);
    setProfile(updated);
    onRefresh();
  };

  if (!profile) return <div className="card">Loading Central Student Skill Profile...</div>;

  return (
    <div>
      <div className="page-header">
        <div>
          <h2>Central Student Skill Profile</h2>
          <p>
            Single source of truth consolidating self-reported skills, PyMuPDF resume extractions,
            interactive game assessments, and completed projects.
          </p>
        </div>
        <button className="btn btn-primary" onClick={() => navigate('/games')}>
          Verify Skills via Games
        </button>
      </div>

      <div className="grid-4">
        <div className="card">
          <div className="stat-label">Total Tracked Skills</div>
          <div className="stat-value">{profile.total_skills}</div>
        </div>
        <div className="card">
          <div className="stat-label">Assessment / Project Verified</div>
          <div className="stat-value mono" style={{ color: 'var(--success)' }}>{profile.verified_count}</div>
        </div>
        <div className="card">
          <div className="stat-label">Resume-Extracted (Unverified)</div>
          <div className="stat-value mono" style={{ color: 'var(--warning)' }}>{profile.resume_unverified_count}</div>
        </div>
        <div className="card">
          <div className="stat-label">Missing for {profile.career_goal}</div>
          <div className="stat-value mono" style={{ color: 'var(--danger)' }}>{profile.missing_role_skills.length}</div>
        </div>
      </div>

      <div className="grid-2">
        <form className="card" onSubmit={handleAddSkill}>
          <h3><Plus size={18} /> Declare a Technical Skill</h3>
          <div style={{ display: 'flex', gap: '0.6rem', flexWrap: 'wrap' }}>
            <input
              className="input"
              style={{ flex: 2, minWidth: '160px' }}
              value={newSkill}
              onChange={(e) => setNewSkill(e.target.value)}
              placeholder="e.g., Docker, PyTorch, TypeScript"
            />
            <select className="select" style={{ flex: 1, minWidth: '130px' }} value={level} onChange={(e) => setLevel(e.target.value)}>
              <option>Beginner</option>
              <option>Developing</option>
              <option>Intermediate</option>
              <option>Advanced</option>
            </select>
            <button className="btn btn-primary" disabled={busy}>Add Skill</button>
          </div>
          <p style={{ fontSize: '0.78rem', color: 'var(--muted)', marginTop: '0.6rem' }}>
            Self-reported and resume-extracted skills stay marked unverified until demonstrated in game assessments or completed projects.
          </p>
        </form>

        <div className="card">
          <h3><ShieldAlert size={18} color="#f59e0b" /> Missing Skills for {profile.career_goal}</h3>
          <div className="badge-row">
            {profile.missing_role_skills.length ? (
              profile.missing_role_skills.map((m) => (
                <span key={m} className="badge danger">{m}</span>
              ))
            ) : (
              <span className="badge success">All core role skills are present in your profile!</span>
            )}
          </div>
        </div>
      </div>

      <div className="card">
        <h3><ShieldCheck size={18} color="#10b981" /> Competency Matrix & Evidence Trail</h3>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Skill</th>
                <th>Category</th>
                <th>Status & Proficiency</th>
                <th>Evidence Sources</th>
                <th>Confidence</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {profile.skills.map((s) => (
                <tr key={s.id}>
                  <td><strong>{s.skill_name}</strong></td>
                  <td style={{ color: 'var(--muted)' }}>{s.category}</td>
                  <td>
                    <span className={`badge ${s.is_verified ? 'success' : s.is_resume_extracted ? 'warning' : 'neutral'}`}>
                      {s.is_verified ? <CheckCircle2 size={12} /> : null}
                      {s.combined_proficiency}
                    </span>
                  </td>
                  <td>
                    <div className="badge-row" style={{ marginTop: 0 }}>
                      {s.is_self_reported && <span className="badge neutral">Self-Reported</span>}
                      {s.is_resume_extracted && <span className="badge warning">Resume</span>}
                      {s.assessment_level && <span className="badge success">Assessment: {s.assessment_level}</span>}
                      {s.is_project_demonstrated && <span className="badge success">Project</span>}
                    </div>
                  </td>
                  <td>{Math.round(s.confidence_score)}%</td>
                  <td>
                    <button className="btn btn-danger btn-sm" onClick={() => handleDelete(s.id)} title="Remove skill">
                      <Trash2 size={14} />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

export function SettingsPage({ student, onLogout }) {
  const { navigate } = useRouter();
  const [aiStatus, setAiStatus] = useState(null);

  useEffect(() => {
    api.getAiStatus().then(setAiStatus).catch(() => {});
  }, []);

  return (
    <div>
      <div className="page-header">
        <div>
          <h2>Platform Settings & AI Engine Status</h2>
          <p>Manage session preferences and inspect local Ollama, ML, and PDF services.</p>
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <h3><Cpu size={18} /> Hybrid AI/ML Diagnostics</h3>
          {aiStatus ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.65rem', fontSize: '0.9rem' }}>
              <div>
                <strong>Ollama Local LLM:</strong>{' '}
                <span className={`badge ${aiStatus.ollama.available ? 'success' : 'warning'}`}>
                  {aiStatus.ollama.available ? `Connected (${aiStatus.ollama.configured_model})` : 'Offline — Using Validated Adaptive Fallback'}
                </span>
              </div>
              <div><strong>ML Engine:</strong> <span style={{ color: 'var(--muted)' }}>{aiStatus.ml_engine}</span></div>
              <div><strong>Resume Parser:</strong> <span style={{ color: 'var(--muted)' }}>{aiStatus.resume_engine}</span></div>
            </div>
          ) : (
            <div className="empty-inline">Checking system status...</div>
          )}
        </div>

        <div className="card">
          <h3>Account & Session</h3>
          <p style={{ color: 'var(--muted)', fontSize: '0.88rem', marginBottom: '1rem' }}>
            Signed in as <strong>{student?.email}</strong> ({student?.full_name}).
          </p>
          <div style={{ display: 'flex', gap: '0.65rem', flexWrap: 'wrap' }}>
            <button className="btn btn-secondary" onClick={() => navigate('/onboarding')}>Re-run Onboarding Wizard</button>
            <button className="btn btn-danger" onClick={onLogout}>Sign Out</button>
          </div>
        </div>
      </div>
    </div>
  );
}
