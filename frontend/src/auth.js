const TOKEN_KEY = "tma_token";

function parseJwt(token) {
  const payload = token.split(".")[1];
  const decoded = atob(payload.replace(/-/g, "+").replace(/_/g, "/"));
  return JSON.parse(decoded);
}

export function setToken(token) {
  localStorage.setItem(TOKEN_KEY, token);
}

export function getToken() {
  return localStorage.getItem(TOKEN_KEY);
}

export function clearToken() {
  localStorage.removeItem(TOKEN_KEY);
}

export function isLoggedIn() {
  return !!getToken();
}

export function getRole() {
  const token = getToken();
  if (!token) return null;
  return parseJwt(token).role;
}

export function getName() {
  const token = getToken();
  if (!token) return null;
  return parseJwt(token).name;
}

export function getUserId() {
  const token = getToken();
  if (!token) return null;
  return parseInt(parseJwt(token).sub);
}
