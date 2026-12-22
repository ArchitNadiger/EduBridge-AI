import React, { useEffect, useRef, useState } from 'react';
import { ArrowRight, Brain, Lightbulb, ShieldAlert, Terminal, TrendingUp } from 'lucide-react';
import { api } from '../../api';
import { GameEmptyState, GameErrorState, GameHeader, GameLoadingState, GameShell } from '../../components/GameUI';
import { useRouter } from '../../router';

const CONFIG = {
  pattern_cracker: { title: 'Pattern Cracker', subtitle: 'Crack the rule behind each sequence and pick the next term.', icon: Brain, label: 'Logical Reasoning' },
  complexity_duel: { title: 'Big-O Duel', subtitle: 'Read the code, judge its time complexity.', icon: TrendingUp, label: 'Algorithm Analysis' },
  output_oracle: { title: 'Output Oracle', subtitle: 'Trace the program in your head and type exactly what it prints.', icon: Terminal, label: 'Code Tracing' },
  threat_hunter: { title: 'Threat Hunter', subtitle: 'Click the vulnerable line, then name the weakness.', icon: ShieldAlert, label: 'Cybersecurity' },
};

function CodeBlock({ lines, selectable, selected, onSelect }) {
  return (
    <pre className="code-panel">
      {lines.map((ln, i) => {
        const n = i + 1;
        const cls = `code-line ${selectable ? 'selectable' : ''} ${selected === n ? 'picked' : ''}`;
        return (
          <div key={n} className={cls} onClick={selectable ? () => onSelect(n) : undefined} role={selectable ? 'button' : undefined}>
            <span className="code-no">{n}</span>
            <span>{ln || ' '}</span>
          </div>
        );
      })}
    </pre>
  );
}

export default function QuickPlayGame({ gameType, onRefresh }) {
  const { navigate } = useRouter();
  const cfg = CONFIG[gameType];
  const [challenges, setChallenges] = useState([]);
  const [idx, setIdx] = useState(0);
  const [answers, setAnswers] = useState([]);
  const [choice, setChoice] = useState(null);
  const [typed, setTyped] = useState('');
  const [line, setLine] = useState(null);
  const [hintOpen, setHintOpen] = useState(false);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const startedAt = useRef(Date.now());
  const qStart = useRef(Date.now());

  const load = async () => {
    setLoading(true);
    setError('');
    try {
      const res = await api.getGameChallenges(gameType);
      setChallenges(res.challenges || []);
    } catch (e) {
      setError(e.message || 'Could not load challenges.');
    } finally {
      setLoading(false);
      startedAt.current = Date.now();
      qStart.current = Date.now();
    }
  };

  useEffect(() => {
    load();
  }, [gameType]); // eslint-disable-line react-hooks/exhaustive-deps

  if (!cfg) return <GameErrorState error="Unknown game." />;
  const current = challenges[idx];

  const canSubmit =
    gameType === 'output_oracle' ? typed.trim().length > 0 : gameType === 'threat_hunter' ? line !== null && choice !== null : choice !== null;

  const finish = async (all) => {
    setBusy(true);
    try {
      const res = await api.submitGame({
        game_type: gameType,
        total_time_seconds: Math.max(1, Math.round((Date.now() - startedAt.current) / 1000)),
        domain_label: cfg.title,
        responses: all,
      });
      await onRefresh?.();
      navigate(`/results/${res.attempt_id}`);
    } catch (e) {
      setError(e.message || 'Submit failed.');
      setBusy(false);
    }
  };

  const next = () => {
    const spent = Math.max(1, Math.round((Date.now() - qStart.current) / 1000));
    const entry = { challenge_key: current.challenge_key, hint_used: hintOpen, time_spent_seconds: spent };
    if (gameType === 'output_oracle') entry.answer = typed;
    else if (gameType === 'threat_hunter') Object.assign(entry, { selected_line: line, selected_index: choice });
    else entry.selected_index = choice;
    const all = [...answers, entry];
    setAnswers(all);
    setChoice(null);
    setTyped('');
    setLine(null);
    setHintOpen(false);
    qStart.current = Date.now();
    if (idx + 1 >= challenges.length) finish(all);
    else setIdx(idx + 1);
  };

  return (
    <GameShell gameType={gameType}>
      <GameHeader icon={cfg.icon} title={cfg.title} subtitle={cfg.subtitle} backLabel="All Games" />
      {loading ? <GameLoadingState /> : error ? <GameErrorState error={error} onRetry={load} /> : !current ? (
        <GameEmptyState onBack={() => navigate('/games')} />
      ) : (
        <div className="card quick-play">
          <div className="quick-progress">
            <div style={{ width: `${(idx / challenges.length) * 100}%` }} />
          </div>
          <div className="badge-row" style={{ marginTop: 0 }}>
            <span className="badge">Question {idx + 1} / {challenges.length}</span>
            <span className="badge neutral">{current.topic}</span>
            <span className="badge warning">{current.difficulty}</span>
            <span className="badge success">+{current.xp_reward} XP</span>
          </div>

          {gameType === 'threat_hunter' ? (
            <>
              <h2 className="quick-prompt">{current.payload.title}</h2>
              <p style={{ color: 'var(--muted)', marginBottom: 14 }}>{current.payload.scenario}</p>
              <div className="stat-label">1. Click the vulnerable line</div>
              <CodeBlock lines={current.payload.code_lines} selectable selected={line} onSelect={setLine} />
              <div className="stat-label" style={{ marginTop: 18 }}>2. What is the weakness?</div>
              <div className="quick-options two-col">
                {current.payload.vuln_options.map((o, i) => (
                  <button key={o} className={`quest-option-card ${choice === i ? 'selected' : ''}`} onClick={() => setChoice(i)}>
                    <span className="quest-option-key">{String.fromCharCode(65 + i)}</span> {o}
                  </button>
                ))}
              </div>
            </>
          ) : gameType === 'output_oracle' ? (
            <>
              <h2 className="quick-prompt">{current.payload.prompt}</h2>
              <CodeBlock lines={current.payload.code.split('\n')} />
              <input className="input quick-input" placeholder="Type the exact output…" value={typed} onChange={(e) => setTyped(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && canSubmit && next()} />
            </>
          ) : (
            <>
              <h2 className="quick-prompt">{current.payload.prompt}</h2>
              {current.payload.code && <CodeBlock lines={current.payload.code.split('\n')} />}
              <div className="quick-options two-col">
                {current.payload.options.map((o, i) => (
                  <button key={o} className={`quest-option-card ${choice === i ? 'selected' : ''}`} onClick={() => setChoice(i)}>
                    <span className="quest-option-key">{String.fromCharCode(65 + i)}</span> {o}
                  </button>
                ))}
              </div>
            </>
          )}

          <div className="quick-footer">
            {current.hint ? (
              <button className="btn btn-secondary" onClick={() => setHintOpen(true)} disabled={hintOpen}>
                <Lightbulb size={16} /> {hintOpen ? current.hint : 'Show hint (small XP penalty)'}
              </button>
            ) : <span />}
            <button className="btn btn-primary" disabled={!canSubmit || busy} onClick={next}>
              {idx + 1 >= challenges.length ? (busy ? 'Scoring…' : 'Finish & score') : 'Lock answer'} <ArrowRight size={16} />
            </button>
          </div>
        </div>
      )}
    </GameShell>
  );
}
