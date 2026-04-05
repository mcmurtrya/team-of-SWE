/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_API_KEY?: string;
  /** e.g. http://127.0.0.1:3000 — bypass Vite proxy for /api (fixes some SSE buffering issues) */
  readonly VITE_API_ORIGIN?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
