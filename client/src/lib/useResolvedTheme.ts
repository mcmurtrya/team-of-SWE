import { useSyncExternalStore } from "react";
import { getResolvedTheme, subscribeTheme } from "./uiPreferences";

export function useResolvedTheme(): "light" | "dark" {
  return useSyncExternalStore(subscribeTheme, getResolvedTheme, getResolvedTheme);
}
