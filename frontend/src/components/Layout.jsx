import React, { useState } from 'react';
import {
  Award,
  BarChart3,
  BookOpen,
  Briefcase,
  BriefcaseBusiness,
  Calendar,
  Code2,
  Compass,
  FileText,
  Flame,
  Gamepad2,
  GraduationCap,
  LayoutDashboard,
  LogOut,
  Menu,
  SearchCode,
  Settings,
  ShieldCheck,
  User,
  UserCheck,
  X,
} from 'lucide-react';
import { useRouter } from '../router';
import { ColorModeToggle, SidebarToggle, useTheme } from './ThemeContext';

const NAV_GROUPS = [
  {
    title: 'Intelligence Hub',
    items: [
      { path: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
      { path: '/skills', label: 'Central Skill Profile', icon: ShieldCheck },
      { path: '/knowledge-gaps', label: 'Knowledge Gaps', icon: SearchCode },
      { path: '/analytics', label: 'Progress Analytics', icon: BarChart3 },
    ],
  },
  {
    title: 'Learning & Games',
    items: [
      { path: '/roadmap', label: 'Learning Roadmap', icon: Compass },
      { path: '/games', label: '6 Game Assessments', icon: Gamepad2 },
      { path: '/resources', label: 'Learning Resources', icon: BookOpen },
      { path: '/achievements', label: 'Achievements & Streaks', icon: Award },
    ],
  },
  {
    title: 'Career Launchpad',
    items: [
      { path: '/resume', label: 'Resume & Skill Review', icon: FileText },
      { path: '/jobs', label: 'Job Board', icon: BriefcaseBusiness },
      { path: '/internships', label: 'Internships', icon: Briefcase },
      { path: '/projects', label: 'Real-World Projects', icon: Code2 },
      { path: '/events', label: 'Tech Events', icon: Calendar },
      { path: '/guidance', label: 'Career Studio', icon: UserCheck },
    ],
  },
  {
    title: 'Account',
    items: [
      { path: '/profile', label: 'Student Profile', icon: User },
      { path: '/settings', label: 'Settings', icon: Settings },
    ],
  },
];

export default function Layout({ student, onLogout, children }) {
  const { path, navigate } = useRouter();
  const [mobileOpen, setMobileOpen] = useState(false);
  const { sidebarHidden } = useTheme();

  const go = (to) => {
    navigate(to);
    setMobileOpen(false);
  };

  return (
    <div className="app-shell">
      <div className="mobile-topbar">
        <div className="brand" style={{ padding: 0 }} onClick={() => go('/dashboard')}>
          <div className="brand-icon"><GraduationCap size={20} /></div>
          <div>
            <h1>EduBridge AI</h1>
          </div>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <ColorModeToggle compact />
          <button
            type="button"
            className="btn btn-secondary btn-sm btn-icon-only"
            onClick={() => setMobileOpen(!mobileOpen)}
            aria-label="Toggle Menu"
            data-tooltip={mobileOpen ? 'Close menu' : 'Open menu'}
          >
            {mobileOpen ? <X size={18} /> : <Menu size={18} />}
          </button>
        </div>
      </div>

      <aside className={`sidebar ${mobileOpen ? 'open' : ''} ${sidebarHidden ? 'collapsed' : ''}`}>
        <div className="sidebar-header-row">
          <div className="brand" style={{ cursor: 'pointer', padding: 0 }} onClick={() => go('/dashboard')}>
            <div className="brand-icon">
              <GraduationCap size={20} />
            </div>
            <div>
              <h1>EduBridge AI</h1>
              <p>Career & Skill Intelligence</p>
            </div>
          </div>
          <SidebarToggle variant="sidebar" className="sidebar-header-toggle" />
        </div>

        {student && (
          <div className="sidebar-student-card" onClick={() => go('/skills')} style={{ cursor: 'pointer' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span style={{ fontWeight: 600, fontSize: '0.9rem' }}>{student.full_name}</span>
              <span className="badge">Lvl {student.level || 1}</span>
            </div>
            <div style={{ color: 'var(--sidebar-muted)', fontSize: '0.75rem', marginTop: '4px' }}>
              {student.career_goal}
            </div>
            <div className="badge-row" style={{ marginTop: '8px' }}>
              <span className="badge success mono">{student.xp_points} XP</span>
              <span className="badge warning mono">
                <Flame size={14} /> {student.current_streak || 0}d
              </span>
              <span className="badge mono">{student.readiness_score}%</span>
            </div>
          </div>
        )}

        <nav className="nav-list">
          {NAV_GROUPS.map((group) => (
            <div key={group.title} className="nav-group">
              <div className="nav-group-title">{group.title}</div>
              {group.items.map((item) => {
                const Icon = item.icon;
                const isActive =
                  path === item.path ||
                  (item.path !== '/dashboard' && path.startsWith(`${item.path}/`));
                return (
                  <button
                    key={item.path}
                    className={`nav-btn ${isActive ? 'active' : ''}`}
                    onClick={() => go(item.path)}
                  >
                    <Icon size={18} />
                    <span>{item.label}</span>
                  </button>
                );
              })}
            </div>
          ))}
        </nav>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', marginTop: 'auto', paddingTop: '8px', borderTop: '1px solid var(--sidebar-border)' }}>
          <div style={{ display: 'flex', justifyContent: 'flex-start' }}>
            <ColorModeToggle variant="sidebar" />
          </div>
          <button className="nav-btn logout-btn" style={{ marginTop: 0 }} onClick={onLogout}>
            <LogOut size={18} />
            <span>Sign Out</span>
          </button>
        </div>
      </aside>

      <main className="main-content page-enter">
        {sidebarHidden && (
          <div className="workspace-topbar">
            <SidebarToggle />
            <ColorModeToggle compact />
          </div>
        )}
        {children}
      </main>
    </div>
  );
}
