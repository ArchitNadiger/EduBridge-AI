import React, { useEffect, useState } from 'react';
import {
  ArrowRight,
  Award,
  Blocks,
  Brain,
  Bug,
  Clock,
  Compass,
  Gamepad2,
  KeyRound,
  Layers,
  RefreshCw,
  SearchCode,
  ShieldAlert,
  Sparkles,
  Terminal,
  TrendingUp,
  Trophy,
  Zap,
} from 'lucide-react';
import { api } from '../api';
import { HorizontalBarChart } from '../components/Charts';
import { GAME_THEMES, GameEmptyState, GameErrorState, GameLoadingState } from '../components/GameUI';
import { useRouter } from '../router';

const GAME_ICONS = {
  knowledge_quest: Compass,
  match_master: Layers,
  debugging: Bug,
  brain_sprint: Zap,
  escape_code: KeyRound,
  code_builder: Blocks,
  pattern_cracker: Brain,
  complexity_duel: TrendingUp,
  output_oracle: Terminal,
  threat_hunter: ShieldAlert,
};

export function GamesHubPage() {
  const { navigate } = useRouter();
  const [games, setGames] = useState([]);
  const [attempts, setAttempts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadHub = async () => {
    setLoading(true);
    setError('');
    try {
      const [ov, att] = await Promise.all([api.getGamesOverview(), api.getGameAttempts()]);
      setGames(ov.games || []);
      setAttempts((att.attempts || []).slice(0, 6));
    } catch (err) {
      setError(err.message || 'Failed to load Games Hub.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadHub();
  }, []);

  const totalChallenges = games.reduce((sum, g) => sum + (g.challenge_count || 0), 0);
  const totalXpPool = games.reduce((sum, g) => sum + (g.total_xp_available || 0), 0);
  const totalRuns = games.reduce((sum, g) => sum + (g.attempts_count || 0), 0);

  return (
    <div className="page-enter">
      <div className="arena-hero">
        <div style={{ maxWidth: '640px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.45rem' }}>
            <span className="badge"><Gamepad2 size={13} /> EduBridge Gaming Arena</span>
            <span className="badge success"><Sparkles size={13} /> Live Skill Verification</span>
          </div>
          <h2 style={{ fontSize: '1.65rem', fontWeight: 700, letterSpacing: '-0.02em' }}>
            Interactive Assessment Arena
          </h2>
          <p style={{ color: 'var(--muted)', fontSize: '0.9rem', marginTop: '0.3rem' }}>
            Conquer {games.length || 10} distinct technical game formats: knowledge quests, debugging, logic puzzles, Big-O duels and cybersecurity threat hunting. Every completed run updates your Knowledge-Gap Report,
            Adaptive Roadmap, and verified Central Student Skill Profile.
          </p>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', alignItems: 'flex-end' }}>
          <div className="arena-stats-row">
            <div className="arena-stat-chip">
              <div className="stat-label">Challenges</div>
              <div className="stat-value mono" style={{ fontSize: '1.25rem' }}>{totalChallenges}</div>
            </div>
            <div className="arena-stat-chip">
              <div className="stat-label">Arena XP Pool</div>
              <div className="stat-value mono" style={{ fontSize: '1.25rem', color: 'var(--success)' }}>+{totalXpPool}</div>
            </div>
            <div className="arena-stat-chip">
              <div className="stat-label">Completed Runs</div>
              <div className="stat-value mono" style={{ fontSize: '1.25rem' }}>{totalRuns}</div>
            </div>
          </div>
          <button type="button" className="btn btn-secondary btn-sm" onClick={() => navigate('/knowledge-gaps')}>
            <SearchCode size={18} /> View Knowledge-Gap Report
          </button>
        </div>
      </div>

      <GameErrorState error={error} onRetry={loadHub} />

      {loading ? (
        <GameLoadingState message="Loading EduBridge Gaming Arena..." />
      ) : games.length === 0 ? (
        <GameEmptyState title="No Assessment Games Found" message="No game modes were returned by the server." />
      ) : (
        <div className="arena-grid">
          {games.map((g) => {
            const Icon = GAME_ICONS[g.game_type] || Gamepad2;
            const theme = GAME_THEMES[g.game_type] || GAME_THEMES.knowledge_quest;
            return (
              <div
                key={g.game_type}
                className="card arena-game-card"
                style={{
                  '--hub-accent': theme.accent,
                  '--hub-soft': theme.accentSoft,
                  '--hub-border': theme.accentBorder,
                }}
              >
                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
                    <div className="arena-card-icon">
                      <Icon size={20} />
                    </div>
                    <div className="badge-row" style={{ marginTop: 0 }}>
                      <span className="badge">{g.challenge_count} Challenges</span>
                      <span className="badge success">+{g.total_xp_available} XP</span>
                    </div>
                  </div>

                  <h3 style={{ marginBottom: '0.2rem' }}>{g.name}</h3>
                  <div style={{ fontSize: '0.78rem', color: theme.accent, fontWeight: 600, marginBottom: '0.45rem' }}>
                    {g.tagline}
                  </div>
                  <p style={{ fontSize: '0.85rem', color: 'var(--muted)', marginBottom: '0.7rem' }}>{g.description}</p>

                  <div className="card-subtle" style={{ padding: '8px 12px', fontSize: '0.82rem', color: 'var(--text)', marginBottom: '12px' }}>
                    <strong>Gameplay:</strong> {g.mechanic}
                  </div>

                  {g.subjects?.length > 0 && (
                    <div className="badge-row" style={{ marginBottom: '0.85rem' }}>
                      {g.subjects.slice(0, 3).map((subj) => (
                        <span key={subj} className="badge neutral">{subj}</span>
                      ))}
                    </div>
                  )}
                </div>

                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', paddingTop: '0.7rem', borderTop: '1px solid var(--border)', gap: '0.5rem' }}>
                  <div style={{ fontSize: '0.78rem', color: 'var(--muted)', display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
                    {g.personal_best !== null ? (
                      <>
                        <Trophy size={14} color="var(--warning)" />
                        <span>Best: <strong className="mono" style={{ color: 'var(--text)' }}>{g.personal_best}%</strong> ({g.attempts_count} runs)</span>
                      </>
                    ) : (
                      <>
                        <Clock size={13} />
                        <span>~{g.recommended_minutes} min</span>
                      </>
                    )}
                  </div>
                  <button
                    type="button"
                    className="btn btn-primary btn-sm"
                    onClick={() => navigate(`/games/${g.game_type}`)}
                  >
                    Play Now <ArrowRight size={14} />
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {!loading && attempts.length > 0 && (
        <div className="card">
          <h3><Award size={18} color="#f59e0b" /> Recent Game Attempts</h3>
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Game Mode</th>
                  <th>Domain</th>
                  <th>Accuracy</th>
                  <th>XP Earned</th>
                  <th>Weak Topics</th>
                  <th>Report</th>
                </tr>
              </thead>
              <tbody>
                {attempts.map((a) => (
                  <tr key={a.id}>
                    <td style={{ textTransform: 'capitalize', fontWeight: 600 }}>{a.game_type.replace('_', ' ')}</td>
                    <td>{a.domain}</td>
                    <td><span className={`badge ${a.score >= 70 ? 'success' : 'warning'}`}>{a.score}%</span></td>
                    <td><span className="badge success">+{a.xp_earned} XP</span></td>
                    <td style={{ color: 'var(--muted)' }}>{a.weak_topics.length ? a.weak_topics.join(', ') : 'None'}</td>
                    <td>
                      <button type="button" className="btn btn-secondary btn-sm" onClick={() => navigate(`/results/${a.id}`)}>
                        Details
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}

export function AssessmentResultsPage({ attemptId }) {
  const { navigate } = useRouter();
  const [result, setResult] = useState(null);

  useEffect(() => {
    api.getAttemptDetail(attemptId).then(setResult).catch(() => {});
  }, [attemptId]);

  if (!result) return <div className="card">Loading assessment breakdown...</div>;

  return (
    <div>
      <div className="page-header">
        <div>
          <h2>Assessment Results — {result.domain}</h2>
          <p>Mode: {result.game_type.replace('_', ' ')} • {result.time_taken_seconds}s elapsed • {result.hints_used} hint(s) used</p>
        </div>
        <div style={{ display: 'flex', gap: '0.6rem', flexWrap: 'wrap' }}>
          <button className="btn btn-secondary" onClick={() => navigate('/knowledge-gaps')}>Knowledge-Gap Report</button>
          <button className="btn btn-primary" onClick={() => navigate('/roadmap')}>View Adaptive Roadmap</button>
        </div>
      </div>

      <div className="grid-4">
        <div className="card">
          <div className="stat-label">Accuracy Score</div>
          <div className="stat-value">{result.score}%</div>
        </div>
        <div className="card">
          <div className="stat-label">Correct / Total</div>
          <div className="stat-value">{result.correct_answers}/{result.total_questions}</div>
        </div>
        <div className="card">
          <div className="stat-label">XP Earned</div>
          <div className="stat-value mono" style={{ color: 'var(--success)' }}>+{result.xp_earned}</div>
        </div>
        <div className="card">
          <div className="stat-label">Weak Topics Found</div>
          <div className="stat-value mono" style={{ color: result.weak_topics.length ? 'var(--warning)' : 'var(--success)' }}>
            {result.weak_topics.length}
          </div>
        </div>
      </div>

      {result.weak_topics.length > 0 && (
        <div className="card" style={{ marginBottom: '1.25rem', borderColor: 'rgba(245, 158, 11, 0.4)' }}>
          <h3>Adaptive Remediation Triggered</h3>
          <p style={{ fontSize: '0.88rem', color: 'var(--muted)', marginBottom: '0.6rem' }}>
            Weak performance detected in: <strong>{result.weak_topics.join(', ')}</strong>. An adaptive remedial roadmap and updated Central Skill Profile signals have been saved.
          </p>
          <button className="btn btn-primary btn-sm" onClick={() => navigate('/roadmap')}>
            Open Remedial Roadmap
          </button>
        </div>
      )}

      <div className="card">
        <h3>Challenge-by-Challenge Explanations</h3>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.65rem' }}>
          {result.breakdown.map((b, idx) => (
            <div key={idx} className="card-subtle">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <strong>{b.topic} {b.subtopic ? `— ${b.subtopic}` : ''}</strong>
                <span className={`badge ${b.is_correct ? 'success' : 'danger'}`}>
                  {b.is_correct ? 'Mastered' : `Needs Review (${b.partial_ratio ?? 0}%)`}
                </span>
              </div>
              <div style={{ fontSize: '0.84rem', color: 'var(--muted)', marginTop: '0.35rem' }}>{b.explanation}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export function KnowledgeGapReportPage() {
  const { navigate } = useRouter();
  const [report, setReport] = useState(null);
  const [busy, setBusy] = useState(false);

  const load = async () => {
    const res = await api.getKnowledgeGaps();
    setReport(res);
  };

  useEffect(() => {
    load();
  }, []);

  const handleReanalyze = async () => {
    setBusy(true);
    try {
      const res = await api.analyzeKnowledgeGaps();
      setReport(res);
    } finally {
      setBusy(false);
    }
  };

  if (!report) return <div className="card">Running Knowledge-Gap Analysis...</div>;

  return (
    <div>
      <div className="page-header">
        <div>
          <h2>Explainable Knowledge-Gap Report</h2>
          <p>Method: {report.analysis_method}</p>
        </div>
        <button className="btn btn-primary" onClick={handleReanalyze} disabled={busy}>
          <RefreshCw size={15} /> {busy ? 'Analyzing...' : 'Refresh AI Diagnostic'}
        </button>
      </div>

      <div className="card" style={{ marginBottom: '1.25rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.6rem', flexWrap: 'wrap', gap: '0.5rem' }}>
          <h3 style={{ marginBottom: 0 }}>Diagnostic Summary</h3>
          <span className="badge">{report.overall_level}</span>
        </div>
        <p style={{ color: '#cbd5e1', fontSize: '0.92rem' }}>{report.explanation_summary}</p>
      </div>

      <div className="grid-2">
        <div className="card">
          <h3>Topic Accuracy & Proficiency</h3>
          <HorizontalBarChart items={report.topic_breakdown} labelKey="topic" valueKey="accuracy" />
        </div>

        <div className="card">
          <h3>Actionable Classifications</h3>
          <div style={{ fontSize: '0.8rem', color: 'var(--muted)' }}>Strong / Ready for Advanced</div>
          <div className="badge-row" style={{ marginBottom: '0.85rem' }}>
            {report.strong_topics.length ? report.strong_topics.map((t) => <span key={t} className="badge success">{t}</span>) : <span className="badge neutral">None yet</span>}
          </div>

          <div style={{ fontSize: '0.8rem', color: 'var(--muted)' }}>Topics Requiring Revision</div>
          <div className="badge-row" style={{ marginBottom: '0.85rem' }}>
            {report.weak_topics.length ? report.weak_topics.map((t) => <span key={t} className="badge danger">{t}</span>) : <span className="badge success">No weak topics</span>}
          </div>

          <div style={{ fontSize: '0.8rem', color: 'var(--muted)' }}>Missing Prerequisite Concepts</div>
          <div className="badge-row">
            {report.missing_prerequisites.length ? report.missing_prerequisites.map((p) => <span key={p} className="badge warning">{p}</span>) : <span className="badge success">Prerequisites satisfied</span>}
          </div>

          <div style={{ marginTop: '1rem', display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
            <button className="btn btn-primary btn-sm" onClick={() => navigate('/games')}>Practice Weak Topics</button>
            <button className="btn btn-secondary btn-sm" onClick={() => navigate('/roadmap')}>Open Adaptive Roadmap</button>
          </div>
        </div>
      </div>

      {report.topic_breakdown.length > 0 && (
        <div className="card">
          <h3>Explainable Per-Topic Evidence</h3>
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Topic</th>
                  <th>Accuracy</th>
                  <th>Avg Time</th>
                  <th>Hints</th>
                  <th>Trend</th>
                  <th>Level</th>
                  <th>Explanation</th>
                </tr>
              </thead>
              <tbody>
                {report.topic_breakdown.map((t) => (
                  <tr key={t.topic}>
                    <td><strong>{t.topic}</strong></td>
                    <td>{t.accuracy}%</td>
                    <td>{t.avg_time_seconds}s</td>
                    <td>{t.hints_used}</td>
                    <td>{t.trend}</td>
                    <td><span className={`badge ${t.classification === 'Proficient' || t.classification === 'Intermediate' ? 'success' : 'warning'}`}>{t.classification}</span></td>
                    <td style={{ color: 'var(--muted)', fontSize: '0.82rem' }}>{t.reason}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
