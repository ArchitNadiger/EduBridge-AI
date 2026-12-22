import React from 'react';
import {
  AlertTriangle,
  ArrowLeft,
  Award,
  CheckCircle2,
  HelpCircle,
  Inbox,
  Loader2,
  RefreshCw,
  Sparkles,
  Timer,
} from 'lucide-react';
import { useRouter } from '../router';
import { EmptyStateIllustration } from './EmptyState';

export const GAME_THEMES = {
  pattern_cracker: { accent: '#6D4C9F', accentSoft: 'rgba(109, 76, 159, 0.10)', accentBorder: 'rgba(109, 76, 159, 0.28)', label: 'Logic Lab' },
  complexity_duel: { accent: '#0F766E', accentSoft: 'rgba(15, 118, 110, 0.10)', accentBorder: 'rgba(15, 118, 110, 0.28)', label: 'Algorithm Arena' },
  output_oracle: { accent: '#B45309', accentSoft: 'rgba(180, 83, 9, 0.10)', accentBorder: 'rgba(180, 83, 9, 0.28)', label: 'Code Tracing' },
  threat_hunter: { accent: '#B91C1C', accentSoft: 'rgba(185, 28, 28, 0.09)', accentBorder: 'rgba(185, 28, 28, 0.26)', label: 'Cyber Range' },
  knowledge_quest: {
    accent: '#1F3A5F',
    accentSoft: 'rgba(31, 58, 95, 0.08)',
    accentBorder: 'rgba(31, 58, 95, 0.24)',
    label: 'Adventure Progression',
  },
  match_master: {
    accent: '#2D5A7B',
    accentSoft: 'rgba(45, 90, 123, 0.09)',
    accentBorder: 'rgba(45, 90, 123, 0.24)',
    label: 'Matching Arena',
  },
  debugging: {
    accent: '#9A5B2E',
    accentSoft: 'rgba(154, 91, 46, 0.09)',
    accentBorder: 'rgba(154, 91, 46, 0.26)',
    label: 'IDE Bug Hunter',
  },
  brain_sprint: {
    accent: '#B8860B',
    accentSoft: 'rgba(184, 134, 11, 0.10)',
    accentBorder: 'rgba(184, 134, 11, 0.28)',
    label: '60s Timed Blitz',
  },
  escape_code: {
    accent: '#5F7A5F',
    accentSoft: 'rgba(95, 122, 95, 0.10)',
    accentBorder: 'rgba(95, 122, 95, 0.28)',
    label: 'Server Vault Escape',
  },
  code_builder: {
    accent: '#4A5568',
    accentSoft: 'rgba(74, 85, 104, 0.09)',
    accentBorder: 'rgba(74, 85, 104, 0.24)',
    label: 'Visual Code Studio',
  },
};

export function GameShell({ gameType, children }) {
  const theme = GAME_THEMES[gameType] || GAME_THEMES.knowledge_quest;
  return (
    <div
      className={`game-shell game-theme-${gameType}`}
      style={{
        '--game-accent': theme.accent,
        '--game-accent-soft': theme.accentSoft,
        '--game-accent-border': theme.accentBorder,
      }}
    >
      {children}
    </div>
  );
}

export function GameHeader({ icon: Icon, title, subtitle, backLabel = 'All Games', rightSlot }) {
  const { navigate } = useRouter();
  return (
    <div className="game-header-wrap">
      <button
        type="button"
        className="btn btn-secondary btn-sm game-back-btn"
        onClick={() => navigate('/games')}
      >
        <ArrowLeft size={14} /> {backLabel}
      </button>

      <div className="game-header-main">
        <div className="game-header-title-row">
          {Icon && (
            <div className="game-header-icon" aria-hidden="true">
              <Icon size={22} />
            </div>
          )}
          <div>
            <h2>{title}</h2>
            {subtitle && <p>{subtitle}</p>}
          </div>
        </div>
        {rightSlot && <div className="game-header-actions">{rightSlot}</div>}
      </div>
    </div>
  );
}

export function GameHUD({
  currentIndex = 0,
  total = 0,
  completedCount = 0,
  xpAvailable = 0,
  personalBest = null,
  statusLabel = 'Progress',
  timerSlot = null,
}) {
  const pct = total > 0 ? Math.round((completedCount / total) * 100) : 0;

  return (
    <div className="game-hud" role="region" aria-label="Game status">
      <div className="game-hud-metrics">
        <div className="game-hud-pill">
          <span className="game-hud-label">Challenge</span>
          <strong className="game-hud-val">
            {total > 0 ? `${Math.min(currentIndex + 1, total)} / ${total}` : '0 / 0'}
          </strong>
        </div>

        <div className="game-hud-pill">
          <span className="game-hud-label">{statusLabel}</span>
          <strong className="game-hud-val">{completedCount} / {total} ({pct}%)</strong>
        </div>

        {xpAvailable > 0 && (
          <div className="game-hud-pill">
            <span className="game-hud-label">Max XP</span>
            <strong className="game-hud-val game-xp-val">
              <Sparkles size={13} /> +{xpAvailable} XP
            </strong>
          </div>
        )}

        {personalBest !== null && personalBest !== undefined && (
          <div className="game-hud-pill">
            <span className="game-hud-label">Personal Best</span>
            <strong className="game-hud-val">
              <Award size={13} /> {personalBest}%
            </strong>
          </div>
        )}
      </div>

      <div className="game-hud-right">
        <div className="game-hud-progress-wrap">
          <div className="game-progress-track" aria-hidden="true">
            <div className="game-progress-fill" style={{ width: `${pct}%` }} />
          </div>
        </div>
        {timerSlot}
      </div>
    </div>
  );
}

export function CircularTimer({ secondsLeft, totalSeconds = 60, size = 76, label = 'Time' }) {
  const safeTotal = Math.max(1, totalSeconds);
  const clamped = Math.max(0, Math.min(safeTotal, secondsLeft));
  const ratio = clamped / safeTotal;
  const stroke = 6;
  const radius = (size - stroke) / 2;
  const circ = 2 * Math.PI * radius;
  const offset = circ * (1 - ratio);
  const isDanger = clamped <= 15;
  const isWarn = !isDanger && clamped <= Math.round(safeTotal * 0.35);
  const color = isDanger ? 'var(--danger)' : isWarn ? 'var(--warning)' : 'var(--game-accent, var(--primary))';

  return (
    <div
      className={`game-circular-timer ${isDanger ? 'danger' : isWarn ? 'warn' : ''}`}
      aria-label={`${label}: ${clamped} seconds remaining`}
    >
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke="var(--border)"
          strokeWidth={stroke}
        />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={color}
          strokeWidth={stroke}
          strokeLinecap="round"
          strokeDasharray={circ}
          strokeDashoffset={offset}
          transform={`rotate(-90 ${size / 2} ${size / 2})`}
          style={{ transition: 'stroke-dashoffset 0.25s linear, stroke 0.2s ease-out' }}
        />
        <text x="50%" y="48%" textAnchor="middle" fill="var(--text)" fontSize={size > 68 ? '16' : '13'} fontWeight="600" fontFamily="var(--font-mono)">
          {clamped}s
        </text>
        <text x="50%" y="68%" textAnchor="middle" fill="var(--muted)" fontSize="9">
          {label}
        </text>
      </svg>
    </div>
  );
}

export function InlineTimerBadge({ secondsLeft, dangerThreshold = 15 }) {
  const isDanger = secondsLeft <= dangerThreshold;
  return (
    <span className={`game-timer-pill ${isDanger ? 'danger' : ''}`}>
      <Timer size={14} />
      <span>{secondsLeft}s</span>
    </span>
  );
}

export function HintPanel({ hint, isVisible, onReveal, label = 'Show Hint' }) {
  if (!hint) return null;
  if (!isVisible) {
    return (
      <button type="button" className="btn btn-secondary btn-sm" onClick={onReveal}>
        <HelpCircle size={14} /> {label}
      </button>
    );
  }
  return (
    <div className="game-hint-drawer" role="note">
      <HelpCircle size={16} className="game-hint-icon" />
      <div>
        <strong>Hint:</strong> {hint}
      </div>
    </div>
  );
}

export function GameLoadingState({ message = 'Loading challenges from EduBridge engine...' }) {
  return (
    <div className="card game-state-card">
      <Loader2 size={28} className="spin-icon" />
      <p>{message}</p>
    </div>
  );
}

export function GameEmptyState({ title = 'No Challenges Available', message = 'No challenges matched this game mode yet.', onBack }) {
  return (
    <div className="card game-state-card">
      <EmptyStateIllustration />
      <h3>{title}</h3>
      <p>{message}</p>
      {onBack && (
        <button type="button" className="btn btn-secondary btn-sm" onClick={onBack}>
          <ArrowLeft size={16} /> Back to Games Hub
        </button>
      )}
    </div>
  );
}

export function GameErrorState({ error, onRetry }) {
  if (!error) return null;
  return (
    <div className="error-banner game-error-row" role="alert">
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.55rem' }}>
        <AlertTriangle size={17} />
        <span>{error}</span>
      </div>
      {onRetry && (
        <button type="button" className="btn btn-secondary btn-sm" onClick={onRetry}>
          <RefreshCw size={13} /> Retry
        </button>
      )}
    </div>
  );
}

export function UnverifiedBanner({ message }) {
  return (
    <div className="game-status-note">
      <CheckCircle2 size={14} />
      <span>{message}</span>
    </div>
  );
}
