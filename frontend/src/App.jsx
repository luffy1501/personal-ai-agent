import React, { useState, useEffect } from 'react';
import axios from 'axios';
import Sidebar from './components/Sidebar';
import ChatInterface from './components/ChatInterface';
import NotebookManager from './components/NotebookManager';
import DriveManager from './components/DriveManager';
import LoginPage from './components/LoginPage';

// Temporary ID generator for session IDs
const generateId = () => Math.random().toString(36).substring(7);

// Restore auth header on every page load
const storedToken = localStorage.getItem('authToken');
if (storedToken) {
  axios.defaults.headers.common['Authorization'] = `Bearer ${storedToken}`;
}

function App() {
  // ── Auth state ──────────────────────────────────────────────────────────────
  const [isLoggedIn, setIsLoggedIn] = useState(() => !!localStorage.getItem('authToken'));
  const [userId, setUserId] = useState(() => localStorage.getItem('userId') || '');
  const [displayName, setDisplayName] = useState(() => localStorage.getItem('displayName') || '');

  // ── App state ───────────────────────────────────────────────────────────────
  const [activeTab, setActiveTab] = useState('chat');
  const [notebookId, setNotebookId] = useState('');
  const [sessionId, setSessionId] = useState(() => localStorage.getItem('sessionId') || generateId());
  const [theme, setTheme] = useState(() => localStorage.getItem('theme') || 'light');

  // Update Session ID when Notebook changes
  useEffect(() => {
    if (notebookId) {
      setSessionId(notebookId);
    } else {
      if (sessionId === notebookId) {
        setSessionId(localStorage.getItem('sessionId') || generateId());
      }
    }
  }, [notebookId]);

  // Persist session
  useEffect(() => {
    localStorage.setItem('sessionId', sessionId);
  }, [sessionId]);

  // Theme
  useEffect(() => {
    if (theme === 'dark') {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
    localStorage.setItem('theme', theme);
  }, [theme]);

  const toggleTheme = () => setTheme(prev => prev === 'light' ? 'dark' : 'light');

  // Handle Google Drive Redirect
  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    if (params.get('drive_connected') === 'true') {
      setActiveTab('drive');
      window.history.replaceState({}, document.title, window.location.pathname);
    }
  }, []);

  // ── Auth handlers ────────────────────────────────────────────────────────────
  const handleLogin = (uid, uname, dname) => {
    setUserId(uid);
    setDisplayName(dname || uname);
    setIsLoggedIn(true);
  };

  const handleLogout = () => {
    localStorage.removeItem('authToken');
    localStorage.removeItem('userId');
    localStorage.removeItem('username');
    localStorage.removeItem('displayName');
    delete axios.defaults.headers.common['Authorization'];
    setIsLoggedIn(false);
    setUserId('');
    setDisplayName('');
    setNotebookId('');
  };

  // ── Guard: show login page if not authenticated ──────────────────────────────
  if (!isLoggedIn) {
    return <LoginPage onLogin={handleLogin} />;
  }

  return (
    <div className="flex h-screen bg-background overflow-hidden font-sans text-foreground selection:bg-primary/20 transition-colors duration-300">
      {/* Sidebar */}
      <Sidebar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        notebookId={notebookId}
        setNotebookId={setNotebookId}
        userId={userId}
        sessionId={sessionId}
        theme={theme}
        toggleTheme={toggleTheme}
        displayName={displayName}
        onLogout={handleLogout}
      />

      {/* Main Content */}
      <main className="flex-1 h-full min-w-0 flex flex-col relative overflow-hidden">
        {/* Top gradient */}
        <div className="absolute top-0 left-0 right-0 h-32 bg-gradient-to-b from-white to-transparent pointer-events-none z-10 opacity-50" />

        <div className="flex-1 overflow-hidden relative z-0">
          {activeTab === 'chat' && (
            <ChatInterface
              sessionId={sessionId}
              notebookId={notebookId}
              userId={userId}
            />
          )}
          {activeTab === 'notebooks' && (
            <NotebookManager
              setNotebookId={setNotebookId}
              setActiveTab={setActiveTab}
            />
          )}
          {activeTab === 'drive' && (
            <DriveManager notebookId={notebookId} userId={userId} />
          )}
        </div>
      </main>
    </div>
  );
}

export default App;
