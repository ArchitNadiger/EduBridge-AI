import React, { useEffect, useState } from 'react';
import { adminApi, api, getAdminToken, getToken, setAdminToken, setToken } from './api';
import Layout from './components/Layout';
import AdminLayout from './components/AdminLayout';
import { RouterProvider, matchRoute, useRouter } from './router';
import { LandingPage, LoginPage, OnboardingPage, RegisterPage } from './pages/PublicPages';
import { DashboardPage } from './pages/DashboardPage';
import { CentralSkillProfilePage, ProfilePage, SettingsPage } from './pages/ProfileSkillsPages';
import { LearningResourcesPage, RoadmapPage, TopicLearningPage } from './pages/LearningPages';
import { AssessmentResultsPage, GamesHubPage, KnowledgeGapReportPage } from './pages/GamesHubPage';
import { ExtractedSkillsReviewPage, ResumeUploadPage } from './pages/ResumePages';
import { EventsPage, GuidancePage, InternshipsPage, ProjectsPage } from './pages/CareerPages';
import { AchievementsPage, AnalyticsPage } from './pages/AnalyticsAchievementsPages';
import { JobsPage } from './pages/JobsPage';
import QuickPlayGame from './pages/games/QuickPlayGame';
import KnowledgeQuestGame from './pages/games/KnowledgeQuestGame';
import MatchMasterGame from './pages/games/MatchMasterGame';
import DebuggingGame from './pages/games/DebuggingGame';
import BrainSprintGame from './pages/games/BrainSprintGame';
import EscapeCodeGame from './pages/games/EscapeCodeGame';
import CodeBuilderGame from './pages/games/CodeBuilderGame';
import AdminLoginPage from './pages/admin/AdminLoginPage';
import AdminOverviewPage from './pages/admin/AdminOverviewPage';
import AdminStudentsPage from './pages/admin/AdminStudentsPage';
import AdminDatasetsPage from './pages/admin/AdminDatasetsPage';
import AdminInternshipsPage from './pages/admin/AdminInternshipsPage';
import AdminEventsPage from './pages/admin/AdminEventsPage';
import AdminAnalyticsPage from './pages/admin/AdminAnalyticsPage';
import AdminSettingsPage from './pages/admin/AdminSettingsPage';
import { ThemeProvider } from './components/ThemeContext';

function Redirect({ to, navigate }) {
  useEffect(() => {
    navigate(to, { replace: true });
  }, [to, navigate]);
  return null;
}

function AppRoutes() {
  const { path, navigate } = useRouter();
  const [token, setAuthToken] = useState(getToken());
  const [adminToken, setAdminAuthToken] = useState(getAdminToken());
  const [adminUser, setAdminUser] = useState(null);
  const [dashboard, setDashboard] = useState(null);
  const [error, setError] = useState('');

  const loadDashboard = async () => {
    try {
      setError('');
      const data = await api.getDashboard();
      setDashboard(data);
    } catch (err) {
      setError(err.message);
      if (err.status === 401 || err.status === 403 || err.message.toLowerCase().includes('credential')) {
        handleLogout();
      }
    }
  };

  const loadAdminProfile = async () => {
    try {
      const me = await adminApi.me();
      setAdminUser(me);
    } catch (err) {
      setAdminToken(null);
      setAdminAuthToken(null);
      setAdminUser(null);
      if (path.startsWith('/admin') && path !== '/admin/login') {
        navigate('/admin/login', { replace: true });
      }
    }
  };

  useEffect(() => {
    if (token && !path.startsWith('/admin')) loadDashboard();
  }, [token]);

  useEffect(() => {
    if (adminToken) loadAdminProfile();
  }, [adminToken]);

  const handleAuthSuccess = (res, redirectPath = '/dashboard') => {
    setToken(res.access_token);
    setAuthToken(res.access_token);
    navigate(redirectPath);
  };

  const handleLogout = () => {
    setToken(null);
    setAuthToken(null);
    setDashboard(null);
    navigate('/login');
  };

  const handleAdminAuthSuccess = (res) => {
    setAdminToken(res.access_token);
    setAdminAuthToken(res.access_token);
    setAdminUser(res.admin);
    navigate('/admin/dashboard');
  };

  const handleAdminLogout = async () => {
    try {
      await adminApi.logout();
    } catch {
      // Ignore network/token expiry errors during logout cleanup
    }
    setAdminToken(null);
    setAdminAuthToken(null);
    setAdminUser(null);
    navigate('/admin/login');
  };

  // Dedicated Admin Portal Routes (strictly isolated from Student token/layout)
  if (path === '/admin') {
    return <Redirect to={adminToken ? '/admin/dashboard' : '/admin/login'} navigate={navigate} />;
  }
  if (path === '/admin/login') {
    if (adminToken) {
      return <Redirect to="/admin/dashboard" navigate={navigate} />;
    }
    return <AdminLoginPage onAdminAuthSuccess={handleAdminAuthSuccess} />;
  }
  if (path.startsWith('/admin/')) {
    if (!adminToken) {
      return <AdminLoginPage onAdminAuthSuccess={handleAdminAuthSuccess} />;
    }
    let adminView = <AdminOverviewPage />;
    if (path === '/admin/students') adminView = <AdminStudentsPage />;
    else if (path === '/admin/datasets') adminView = <AdminDatasetsPage />;
    else if (path === '/admin/internships') adminView = <AdminInternshipsPage />;
    else if (path === '/admin/events') adminView = <AdminEventsPage />;
    else if (path === '/admin/analytics') adminView = <AdminAnalyticsPage />;
    else if (path === '/admin/settings') adminView = <AdminSettingsPage admin={adminUser} />;
    else if (path !== '/admin/dashboard') {
      return <Redirect to="/admin/dashboard" navigate={navigate} />;
    }
    return (
      <AdminLayout admin={adminUser} onLogout={handleAdminLogout}>
        {adminView}
      </AdminLayout>
    );
  }

  const isPublic = path === '/' || path === '/login' || path === '/register';

  if (path === '/') {
    return <LandingPage onAuthSuccess={handleAuthSuccess} isAuthenticated={Boolean(token)} />;
  }
  if (path === '/login') {
    if (token) {
      return <Redirect to="/dashboard" navigate={navigate} />;
    }
    return <LoginPage onAuthSuccess={handleAuthSuccess} />;
  }
  if (path === '/register') {
    if (token) {
      return <Redirect to="/dashboard" navigate={navigate} />;
    }
    return <RegisterPage onAuthSuccess={handleAuthSuccess} />;
  }

  if (!token && !isPublic) {
    return <LoginPage onAuthSuccess={handleAuthSuccess} />;
  }

  const student = dashboard?.student;
  const topicMatch = matchRoute('/roadmap/topic/:topicId', path);
  const resultsMatch = matchRoute('/results/:attemptId', path);

  let view = null;
  if (path === '/onboarding') view = <OnboardingPage student={student} onComplete={loadDashboard} />;
  else if (path === '/dashboard') view = <DashboardPage dashboard={dashboard} />;
  else if (path === '/profile') view = <ProfilePage student={student} onRefresh={loadDashboard} />;
  else if (path === '/skills') view = <CentralSkillProfilePage onRefresh={loadDashboard} />;
  else if (path === '/roadmap') view = <RoadmapPage student={student} onRefresh={loadDashboard} />;
  else if (topicMatch) view = <TopicLearningPage topicId={topicMatch.topicId} onRefresh={loadDashboard} />;
  else if (path === '/resources') view = <LearningResourcesPage onRefresh={loadDashboard} />;
  else if (path === '/games') view = <GamesHubPage />;
  else if (path === '/games/knowledge_quest') view = <KnowledgeQuestGame onRefresh={loadDashboard} />;
  else if (path === '/games/match_master') view = <MatchMasterGame onRefresh={loadDashboard} />;
  else if (path === '/games/debugging') view = <DebuggingGame onRefresh={loadDashboard} />;
  else if (path === '/games/brain_sprint') view = <BrainSprintGame onRefresh={loadDashboard} />;
  else if (path === '/games/escape_code') view = <EscapeCodeGame onRefresh={loadDashboard} />;
  else if (path === '/games/code_builder') view = <CodeBuilderGame onRefresh={loadDashboard} />;
  else if (['pattern_cracker', 'complexity_duel', 'output_oracle', 'threat_hunter'].some((g) => path === `/games/${g}`)) view = <QuickPlayGame key={path} gameType={path.split('/')[2]} onRefresh={loadDashboard} />;
  else if (resultsMatch) view = <AssessmentResultsPage attemptId={resultsMatch.attemptId} />;
  else if (path === '/knowledge-gaps') view = <KnowledgeGapReportPage />;
  else if (path === '/resume') view = <ResumeUploadPage onRefresh={loadDashboard} />;
  else if (path === '/resume/review') view = <ExtractedSkillsReviewPage onRefresh={loadDashboard} />;
  else if (path === '/jobs') view = <JobsPage onRefresh={loadDashboard} />;
  else if (path === '/internships') view = <InternshipsPage />;
  else if (path === '/projects') view = <ProjectsPage onRefresh={loadDashboard} />;
  else if (path === '/events') view = <EventsPage />;
  else if (path === '/guidance') view = <GuidancePage student={student} />;
  else if (path === '/analytics') view = <AnalyticsPage />;
  else if (path === '/achievements') view = <AchievementsPage />;
  else if (path === '/settings') view = <SettingsPage student={student} onLogout={handleLogout} />;
  else view = <DashboardPage dashboard={dashboard} />;

  return (
    <Layout student={student} onLogout={handleLogout}>
      {error && <div className="error-banner">{error}</div>}
      {view}
    </Layout>
  );
}

export default function App() {
  return (
    <ThemeProvider>
      <RouterProvider>
        <AppRoutes />
      </RouterProvider>
    </ThemeProvider>
  );
}
