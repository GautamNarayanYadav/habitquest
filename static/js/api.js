const API = '/api';
function token() { return localStorage.getItem('access'); }
async function api(path, options = {}) {
  const res = await fetch(API + path, {
    ...options,
    headers: { 'Content-Type': 'application/json', ...(token() ? { Authorization: 'Bearer ' + token() } : {}), ...(options.headers || {}) },
  });
  if (res.status === 401 && !path.includes('/auth/')) { location.href = '/login/'; throw new Error('login'); }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(JSON.stringify(data));
  return data;
}
function requireLogin() { if (!token()) location.href = '/login/'; }
function logout() { localStorage.removeItem('access'); localStorage.removeItem('refresh'); location.href = '/login/'; }
function toast(message) {
  const el = document.createElement('div'); el.className = 'toast'; el.textContent = message;
  document.body.appendChild(el); setTimeout(() => el.remove(), 3200);
}
function applyTheme() {
  const theme = localStorage.getItem('theme') || 'dark';
  document.documentElement.dataset.theme = theme;
}
function toggleTheme() {
  const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
  localStorage.setItem('theme', next); applyTheme();
}
applyTheme();
