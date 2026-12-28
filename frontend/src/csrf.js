export function csrfHeaders() {
  if (typeof document === 'undefined') return {};

  const cookie = document.cookie
    .split(';')
    .map((part) => part.trim())
    .find((part) => part.startsWith('csrf_token='));

  if (!cookie) return {};

  return { 'X-CSRF-Token': decodeURIComponent(cookie.slice('csrf_token='.length)) };
}