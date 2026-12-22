import React, { useState } from 'react';
import {
  ArrowRight,
  Briefcase,
  Compass,
  FileText,
  Gamepad2,
  GraduationCap,
  ShieldCheck,
  Sparkles,
} from 'lucide-react';
import { api } from '../api';
import { RoleSelect } from '../components/RoleSelect';
import { useRouter } from '../router';
import { ColorModeToggle } from '../components/ThemeContext';

export function LandingPage({ onAuthSuccess, isAuthenticated }) {
  const { navigate } = useRouter();
  const [busy, setBusy] = useState(false);

  const handleDemo = async () => {
    setBusy(true);
    try {
      const res = await api.demoLogin();
      onAuthSuccess(res, '/dashboard');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="landing-shell page-enter">
      <header className="landing-nav">
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <ColorModeToggle compact />
          <div className="brand" style={{ padding: 0 }}>
            <div className="brand-icon"><GraduationCap size={20} /></div>
            <div>
              <h1>EduBridge AI</h1>
              <p>Smart Education & Career Intelligence</p>
            </div>
          </div>
        </div>
        <div style={{ display: 'flex', gap: '12px', alignItems: 'center', flexWrap: 'wrap' }}>
          {isAuthenticated ? (
            <button className="btn btn-primary" onClick={() => navigate('/dashboard')}>
              Open Dashboard <ArrowRight size={16} />
            </button>
          ) : (
            <>
              <button className="btn btn-secondary" onClick={() => navigate('/login')}>Sign In</button>
              <button className="btn btn-primary" onClick={() => navigate('/register')}>Get Started</button>
            </>
          )}
        </div>
      </header>

      <section className="landing-hero">
        <span className="badge">VTU Smart Education Platform • Central Student Skill Profile</span>
        <h1>Bridge Academic Learning with Verified Industry Readiness</h1>
        <p>
          EduBridge AI unifies adaptive learning roadmaps, six interactive assessment games,
          explainable knowledge-gap detection, PyMuPDF resume intelligence, and ML-matched
          internships & real-world projects in one connected platform.
        </p>

        <div style={{ display: 'flex', gap: '0.85rem', justifyContent: 'center', flexWrap: 'wrap', marginBottom: '3rem' }}>
          <button className="btn btn-primary" onClick={() => navigate('/register')}>
            Create Student Account <ArrowRight size={16} />
          </button>
          <button className="btn btn-secondary" onClick={handleDemo} disabled={busy}>
            <Sparkles size={16} /> {busy ? 'Loading Demo...' : 'Explore Demo Student'}
          </button>
        </div>

        <div className="grid-3" style={{ textAlign: 'left' }}>
          <div className="card">
            <h3><ShieldCheck size={18} color="var(--success)" /> Central Student Skill Profile</h3>
            <p style={{ color: 'var(--muted)', fontSize: '0.875rem' }}>
              Separates self-reported, resume-extracted, project-demonstrated, and assessment-verified skills with full evidence trails.
            </p>
          </div>
          <div className="card">
            <h3><Gamepad2 size={18} color="var(--primary)" /> Six Interactive Game Modes</h3>
            <p style={{ color: 'var(--muted)', fontSize: '0.875rem' }}>
              Knowledge Quest, Match the Master, Debugging Challenge, Brain Sprint, Escape the Code, and Code Builder.
            </p>
          </div>
          <div className="card">
            <h3><Compass size={18} color="var(--primary)" /> Adaptive Roadmaps & Gap AI</h3>
            <p style={{ color: 'var(--muted)', fontSize: '0.875rem' }}>
              Detects weak subtopics and prerequisites automatically and adapts your learning sequence after every attempt.
            </p>
          </div>
          <div className="card">
            <h3><FileText size={18} color="var(--warning)" /> PyMuPDF Resume Intelligence</h3>
            <p style={{ color: 'var(--muted)', fontSize: '0.875rem' }}>
              Extracts skills, checks ATS readiness, lets you review detections before saving, and identifies role gaps.
            </p>
          </div>
          <div className="card">
            <h3><Briefcase size={18} color="var(--success)" /> Explainable Internship Fit</h3>
            <p style={{ color: 'var(--muted)', fontSize: '0.875rem' }}>
              Scikit-learn TF-IDF + competency weighting highlights matched skills, missing skills, and exact match reasons.
            </p>
          </div>
          <div className="card">
            <h3><GraduationCap size={18} color="var(--primary)" /> Career & Portfolio Studio</h3>
            <p style={{ color: 'var(--muted)', fontSize: '0.875rem' }}>
              Real-world project tracker, technical events, and tailored LinkedIn, GitHub, Portfolio, and Interview guidance.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
}

export function LoginPage({ onAuthSuccess }) {
  const { navigate } = useRouter();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError('');
    try {
      const res = await api.login({ email, password });
      onAuthSuccess(res, res.student.onboarding_completed ? '/dashboard' : '/onboarding');
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const handleDemo = async () => {
    setBusy(true);
    setError('');
    try {
      const res = await api.demoLogin();
      onAuthSuccess(res, '/dashboard');
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="auth-wrapper page-enter">
      <div className="auth-card">
        <div className="brand" style={{ padding: 0, marginBottom: '1.25rem', cursor: 'pointer' }} onClick={() => navigate('/')}>
          <div className="brand-icon"><GraduationCap size={22} /></div>
          <div>
            <h1>EduBridge AI</h1>
            <p>Sign in to your Central Skill Profile</p>
          </div>
        </div>

        {error && <div className="error-banner">{error}</div>}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label>Email</label>
            <input
              className="input"
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="student@biet.edu"
            />
          </div>
          <div className="form-group">
            <label>Password</label>
            <input
              className="input"
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
            />
          </div>
          <button className="btn btn-primary" style={{ width: '100%' }} disabled={busy}>
            {busy ? 'Signing in...' : 'Sign In'}
          </button>
        </form>

        <div style={{ textAlign: 'center', margin: '1rem 0', color: 'var(--muted)', fontSize: '0.82rem' }}>
          or explore instantly with the seeded VTU student profile
        </div>

        <button className="btn btn-secondary" style={{ width: '100%' }} onClick={handleDemo} disabled={busy}>
          <Sparkles size={16} /> One-Click Demo Student Login
        </button>

        <div style={{ textAlign: 'center', marginTop: '1rem', fontSize: '0.86rem', color: 'var(--muted)' }}>
          New to EduBridge AI?{' '}
          <button
            type="button"
            onClick={() => navigate('/register')}
            style={{ background: 'none', border: 'none', color: '#818cf8', cursor: 'pointer', fontWeight: 600 }}
          >
            Create an account
          </button>
        </div>
      </div>
    </div>
  );
}

export function RegisterPage({ onAuthSuccess }) {
  const { navigate } = useRouter();
  const [form, setForm] = useState({
    full_name: '',
    email: '',
    password: '',
    branch: 'Information Science and Engineering',
    semester: 6,
    career_goal: 'Full Stack AI Engineer',
  });
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError('');
    try {
      const res = await api.register({
        ...form,
        semester: Number(form.semester),
      });
      onAuthSuccess(res, '/onboarding');
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="auth-wrapper page-enter">
      <div className="auth-card">
        <div className="brand" style={{ padding: 0, marginBottom: '1.25rem', cursor: 'pointer' }} onClick={() => navigate('/')}>
          <div className="brand-icon"><GraduationCap size={22} /></div>
          <div>
            <h1>Create Student Account</h1>
            <p>Quick registration — customize skills & goals next</p>
          </div>
        </div>

        {error && <div className="error-banner">{error}</div>}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label>Full Name</label>
            <input
              className="input"
              required
              value={form.full_name}
              onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              placeholder="e.g., Anushree Shidramani"
            />
          </div>
          <div className="form-group">
            <label>Email</label>
            <input
              className="input"
              type="email"
              required
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
              placeholder="student@college.edu"
            />
          </div>
          <div className="form-group">
            <label>Password (min 6 characters)</label>
            <input
              className="input"
              type="password"
              required
              minLength={6}
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
              placeholder="••••••••"
            />
          </div>
          <div className="grid-2" style={{ gap: '0.75rem', marginBottom: 0 }}>
            <div className="form-group">
              <label>Department / Branch</label>
              <input
                className="input"
                value={form.branch}
                onChange={(e) => setForm({ ...form, branch: e.target.value })}
              />
            </div>
            <div className="form-group">
              <label>Semester</label>
              <input
                className="input"
                type="number"
                min={1}
                max={8}
                value={form.semester}
                onChange={(e) => setForm({ ...form, semester: e.target.value })}
              />
            </div>
          </div>
          <div className="form-group">
            <label>Target Career Role</label>
            <RoleSelect value={form.career_goal} onChange={(v) => setForm({ ...form, career_goal: v })} />
          </div>
          <button className="btn btn-primary" style={{ width: '100%' }} disabled={busy}>
            {busy ? 'Creating Account...' : 'Continue to Onboarding'}
          </button>
        </form>

        <div style={{ textAlign: 'center', marginTop: '1rem', fontSize: '0.86rem', color: 'var(--muted)' }}>
          Already registered?{' '}
          <button
            type="button"
            onClick={() => navigate('/login')}
            style={{ background: 'none', border: 'none', color: '#818cf8', cursor: 'pointer', fontWeight: 600 }}
          >
            Sign in
          </button>
        </div>
      </div>
    </div>
  );
}

export function OnboardingPage({ student, onComplete }) {
  const { navigate } = useRouter();
  const [form, setForm] = useState({
    college: student?.college || 'Bapuji Institute of Engineering and Technology, Davangere',
    branch: student?.branch || 'Information Science and Engineering',
    degree: student?.degree || 'B.E.',
    semester: student?.semester || 6,
    graduation_year: student?.graduation_year || 2027,
    career_goal: student?.career_goal || 'Full Stack AI Engineer',
    preferred_languages: (student?.preferred_languages || ['Python', 'JavaScript']).join(', '),
    skills: (student?.skills || ['Python', 'SQL']).join(', '),
    interests: (student?.interests || ['Machine Learning', 'Web Development']).join(', '),
    learning_goals: student?.learning_goals || 'Build industry-ready AI and full-stack projects and prepare for internships.',
  });
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError('');
    try {
      const skillsArr = form.skills.split(',').map((s) => s.trim()).filter(Boolean);
      const langsArr = form.preferred_languages.split(',').map((s) => s.trim()).filter(Boolean);
      const interestsArr = form.interests.split(',').map((s) => s.trim()).filter(Boolean);
      await api.completeOnboarding({
        college: form.college,
        branch: form.branch,
        degree: form.degree,
        semester: Number(form.semester),
        graduation_year: Number(form.graduation_year),
        career_goal: form.career_goal,
        target_roles: [form.career_goal],
        preferred_languages: langsArr,
        skills: skillsArr,
        interests: interestsArr,
        learning_goals: form.learning_goals,
      });
      await onComplete();
      navigate('/dashboard');
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div style={{ maxWidth: '780px', margin: '0 auto' }}>
      <div className="page-header">
        <div>
          <h2>Student Academic & Skill Onboarding</h2>
          <p>This initializes your Central Student Skill Profile and generates your first AI learning roadmap.</p>
        </div>
        <button className="btn btn-secondary" onClick={() => navigate('/dashboard')}>Skip for Now</button>
      </div>

      {error && <div className="error-banner">{error}</div>}

      <form className="card" onSubmit={handleSubmit}>
        <div className="grid-2" style={{ marginBottom: 0 }}>
          <div className="form-group">
            <label>College / Institution</label>
            <input className="input" value={form.college} onChange={(e) => setForm({ ...form, college: e.target.value })} />
          </div>
          <div className="form-group">
            <label>Department</label>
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
              <input className="input" type="number" min={2024} max={2032} value={form.graduation_year} onChange={(e) => setForm({ ...form, graduation_year: e.target.value })} />
            </div>
          </div>
        </div>

        <div className="form-group">
          <label>Target Job Role</label>
          <RoleSelect value={form.career_goal} onChange={(v) => setForm({ ...form, career_goal: v })} />
        </div>

        <div className="form-group">
          <label>Preferred Programming Languages (comma-separated)</label>
          <input className="input" value={form.preferred_languages} onChange={(e) => setForm({ ...form, preferred_languages: e.target.value })} />
        </div>

        <div className="form-group">
          <label>Existing Technical Skills (comma-separated)</label>
          <input className="input" value={form.skills} onChange={(e) => setForm({ ...form, skills: e.target.value })} placeholder="Python, FastAPI, React, SQL, Git" />
        </div>

        <div className="form-group">
          <label>Technical & Career Interests (comma-separated)</label>
          <input className="input" value={form.interests} onChange={(e) => setForm({ ...form, interests: e.target.value })} />
        </div>

        <div className="form-group">
          <label>Learning Goals</label>
          <textarea className="textarea" rows={3} value={form.learning_goals} onChange={(e) => setForm({ ...form, learning_goals: e.target.value })} />
        </div>

        <button className="btn btn-primary" disabled={busy}>
          <Sparkles size={16} /> {busy ? 'Initializing Central Profile...' : 'Save Profile & Generate My Roadmap'}
        </button>
      </form>
    </div>
  );
}
