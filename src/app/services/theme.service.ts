import { Injectable, NgZone } from '@angular/core';
import { BehaviorSubject, Observable } from 'rxjs';

/** Saved user preference */
export type ThemeMode = 'system' | 'light' | 'dark';
/** Theme actually applied */
export type EffectiveTheme = 'light' | 'dark';

const STORAGE_KEY = 'themeMode';

@Injectable({ providedIn: 'root' })
export class ThemeService {
  /** System dark query */
  private media: MediaQueryList = window.matchMedia?.('(prefers-color-scheme: dark)') as MediaQueryList;

  private pref: ThemeMode = 'system';
  private effective: EffectiveTheme = 'light';

  private pref$ = new BehaviorSubject<ThemeMode>(this.pref);
  private effective$ = new BehaviorSubject<EffectiveTheme>(this.effective);

  constructor(private zone: NgZone) {
    // Apply saved preference on startup
    this.loadFromStorageAndApply();

    // React to system changes when pref = system
    const handler = (e: MediaQueryListEvent) => {
      if (this.pref === 'system') this.zone.run(() => this.apply(e.matches ? 'dark' : 'light'));
    };
    if (this.media?.addEventListener) this.media.addEventListener('change', handler);
    else (this.media as any)?.addListener?.(handler);
  }

  /** Effective theme stream */
  theme$(): Observable<EffectiveTheme> {
    return this.effective$.asObservable();
  }

  /** Preference stream */
  mode$(): Observable<ThemeMode> {
    return this.pref$.asObservable();
  }

  /** Current effective theme */
  getEffective(): EffectiveTheme {
    return this.effective;
  }

  /** Current preference */
  getMode(): ThemeMode {
    return this.pref;
  }

  /** Re-read storage and apply */
  loadTheme(): void {
    this.loadFromStorageAndApply();
  }

  /** Set preference and apply */
  setMode(mode: ThemeMode): void {
    this.pref = mode;
    try { localStorage.setItem(STORAGE_KEY, mode); } catch {}
    this.pref$.next(mode);

    const isDark = mode === 'dark' || (mode === 'system' && this.media?.matches);
    this.apply(isDark ? 'dark' : 'light');
  }

  /** Read storage and apply now */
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

  /** Apply effective theme and notify */
  private apply(theme: EffectiveTheme): void {
    this.effective = theme;
    this.effective$.next(theme);

    const isDark = theme === 'dark';
    document.documentElement.classList.toggle('dark', isDark);
    document.body.classList.toggle('dark', isDark);
  }
}
