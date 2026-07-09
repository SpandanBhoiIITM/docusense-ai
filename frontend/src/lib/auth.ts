"use client";

export interface Tokens {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

const STORAGE_KEY = "docusense_tokens";

// localStorage (not cookies) is a deliberate choice for the MVP: this app has
// no server-rendered pages that need the token (all data-fetching is
// client-side via React Query), so there's no SSR benefit to cookies, and
// localStorage avoids CSRF-token plumbing entirely. Documented tradeoff: this
// is vulnerable to XSS reading the token, which is why CSP headers and
// careful handling of any user-generated HTML matter — see README security
// notes for the production hardening checklist.
export function getTokens(): Tokens | null {
  if (typeof window === "undefined") return null;
  const raw = window.localStorage.getItem(STORAGE_KEY);
  return raw ? (JSON.parse(raw) as Tokens) : null;
}

export function setTokens(tokens: Tokens): void {
  window.localStorage.setItem(STORAGE_KEY, JSON.stringify(tokens));
}

export function clearTokens(): void {
  window.localStorage.removeItem(STORAGE_KEY);
}

export function isAuthenticated(): boolean {
  return getTokens() !== null;
}
