import React, { createContext, useContext, useEffect, useState } from 'react';

const RouterContext = createContext({
  path: '/',
  navigate: () => {},
});

export function RouterProvider({ children }) {
  const [path, setPath] = useState(() => window.location.pathname || '/');
  const [search, setSearch] = useState(() => window.location.search || '');

  useEffect(() => {
    const handlePopState = () => {
      setPath(window.location.pathname || '/');
      setSearch(window.location.search || '');
    };
    window.addEventListener('popstate', handlePopState);
    return () => window.removeEventListener('popstate', handlePopState);
  }, []);

  // `path` is always the pathname only; query parameters live in `search` / `params`
  // so existing `path === '/jobs'` checks keep working when a link carries ?filters.
  const navigate = (to, { replace = false } = {}) => {
    const url = new URL(to, window.location.origin);
    const nextPath = url.pathname || '/';
    const nextSearch = url.search || '';
    if (nextPath === path && nextSearch === search) return;
    if (replace) {
      window.history.replaceState({}, '', nextPath + nextSearch);
    } else {
      window.history.pushState({}, '', nextPath + nextSearch);
    }
    setPath(nextPath);
    setSearch(nextSearch);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const params = new URLSearchParams(search);

  return (
    <RouterContext.Provider value={{ path, search, params, navigate }}>
      {children}
    </RouterContext.Provider>
  );
}

export function useRouter() {
  return useContext(RouterContext);
}

export function matchRoute(pattern, currentPath) {
  const cleanPattern = pattern.replace(/\/+$/, '') || '/';
  const cleanPath = (currentPath.split('?')[0] || '/').replace(/\/+$/, '') || '/';
  const patParts = cleanPattern.split('/');
  const pathParts = cleanPath.split('/');
  if (patParts.length !== pathParts.length) return null;

  const params = {};
  for (let i = 0; i < patParts.length; i += 1) {
    if (patParts[i].startsWith(':')) {
      params[patParts[i].slice(1)] = decodeURIComponent(pathParts[i]);
    } else if (patParts[i] !== pathParts[i]) {
      return null;
    }
  }
  return params;
}
