/** Browser → Express base URL; empty means same origin (Vite proxy). */
export function apiOrigin(): string {
  return (import.meta.env.VITE_API_ORIGIN ?? "").trim().replace(/\/$/, "");
}

export function apiUrl(path: string): string {
  const o = apiOrigin();
  if (!path.startsWith("/")) {
    path = `/${path}`;
  }
  return o ? `${o}${path}` : path;
}

export function getApiKey(): string | undefined {
  return import.meta.env.VITE_API_KEY?.trim().replace(/^\uFEFF/, "");
}
