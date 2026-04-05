const STORAGE_THEME = "team_cursor_theme";
const STORAGE_DENSITY = "team_cursor_density";

export type ThemePreference = "light" | "dark" | "system";
export type Density = "comfortable" | "compact";

const listeners = new Set<() => void>();

export function subscribeTheme(cb: () => void): () => void {
  listeners.add(cb);
  return () => listeners.delete(cb);
}

function notifyThemeListeners(): void {
  listeners.forEach((l) => l());
}

function prefersDark(): boolean {
  return window.matchMedia("(prefers-color-scheme: dark)").matches;
}

export function getResolvedTheme(): "light" | "dark" {
  const p = getThemePreference();
  if (p === "light") return "light";
  if (p === "dark") return "dark";
  return prefersDark() ? "dark" : "light";
}

export function getThemePreference(): ThemePreference {
  try {
    const v = localStorage.getItem(STORAGE_THEME);
    if (v === "light" || v === "dark" || v === "system") return v;
  } catch {
    /* ignore */
  }
  return "system";
}

export function setThemePreference(pref: ThemePreference): void {
  try {
    localStorage.setItem(STORAGE_THEME, pref);
  } catch {
    /* ignore */
  }
  applyTheme();
  notifyThemeListeners();
}

export function applyTheme(): void {
  document.documentElement.dataset.theme = getResolvedTheme();
}

let mediaBound = false;

export function initTheme(): void {
  applyTheme();
  if (mediaBound) return;
  mediaBound = true;
  window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
    if (getThemePreference() === "system") {
      applyTheme();
      notifyThemeListeners();
    }
  });
}

export function getDensity(): Density {
  try {
    const v = localStorage.getItem(STORAGE_DENSITY);
    if (v === "compact") return "compact";
  } catch {
    /* ignore */
  }
  return "comfortable";
}

export function setDensity(d: Density): void {
  try {
    localStorage.setItem(STORAGE_DENSITY, d);
  } catch {
    /* ignore */
  }
  document.documentElement.dataset.density = d;
}

export function initDensity(): void {
  document.documentElement.dataset.density = getDensity();
}

export function initUiPreferences(): void {
  initTheme();
  initDensity();
}
