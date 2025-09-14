import { Injectable, NgZone } from '@angular/core';
import { BehaviorSubject, Observable } from 'rxjs';

/** Saved user preference for theme */
export type ThemeMode = 'system' | 'light' | 'dark';
/** Theme actually applied to the app */
export type EffectiveTheme = 'light' | 'dark';

const STORAGE_KEY = 'themeMode';

@Injectable({ providedIn: 'root' })
export class ThemeService {
  /** System dark mode media query */
  private media: MediaQueryList = window.matchMedia?.('(prefers-color-scheme: dark)') as MediaQueryList;

  private pref: ThemeMode = 'system';           // User preference
  private effective: EffectiveTheme = 'light';  // Applied theme

  private pref$ = new BehaviorSubject<ThemeMode>(this.pref);
  private effective$ = new BehaviorSubject<EffectiveTheme>(this.effective);

  constructor(private zone: NgZone) {
    // Apply saved preference on startup
    this.loadFromStorageAndApply();

    // React to system dark/light changes when pref = 'system'
    const handler = (e: MediaQueryListEvent) => {
      if (this.pref === 'system') this.zone.run(() => this.apply(e.matches ? 'dark' : 'light'));
    };

    if (this.media?.addEventListener) this.media.addEventListener('change', handler);
    else (this.media as any)?.addListener?.(handler);
  }

  /** Observable stream of the effective theme */
  theme$(): Observable<EffectiveTheme> {
    return this.effective$.asObservable();
  }

  /** Observable stream of the user's theme preference */
  mode$(): Observable<ThemeMode> {
    return this.pref$.asObservable();
  }

  /** Get the currently applied effective theme */
  getEffective(): EffectiveTheme {
    return this.effective;
  }

  /** Get the currently saved user preference */
  getMode(): ThemeMode {
    return this.pref;
  }

  /** Re-read theme preference from storage and apply */
  loadTheme(): void {
    this.loadFromStorageAndApply();
  }

  /**
   * Set the user's theme preference and apply it.
   * @param mode The desired theme preference
   */
  setMode(mode: ThemeMode): void {
    this.pref = mode;
    try { localStorage.setItem(STORAGE_KEY, mode); } catch {}
    this.pref$.next(mode);

    const isDark = mode === 'dark' || (mode === 'system' && this.media?.matches);
    this.apply(isDark ? 'dark' : 'light');
  }

  /** Load preference from local storage and apply immediately */
  private loadFromStorageAndApply(): void {
    let saved: ThemeMode = 'system';
    try {
      const raw = localStorage.getItem(STORAGE_KEY) as ThemeMode | null;
      if (raw === 'light' || raw === 'dark' || raw === 'system') saved = raw;
    } catch {}

    this.pref = saved;
    this.pref$.next(saved);

    const isDark = saved === 'dark' || (saved === 'system' && this.media?.matches);
    this.apply(isDark ? 'dark' : 'light');
  }

  /**
   * Apply the effective theme and update the DOM and observables.
   * @param theme The effective theme to apply
   */
  private apply(theme: EffectiveTheme): void {
    this.effective = theme;
    this.effective$.next(theme);

    const isDark = theme === 'dark';
    document.documentElement.classList.toggle('dark', isDark);
    document.body.classList.toggle('dark', isDark);
  }
}