import { Injectable } from '@angular/core';
import { CanActivate, Router, UrlTree, ActivatedRouteSnapshot } from '@angular/router';
import { getAuth, User } from 'firebase/auth';

@Injectable({ providedIn: 'root' })
export class AuthGuard implements CanActivate {

  constructor(private router: Router) {}

  /**
   * Determines whether a route can be activated based on Firebase authentication state.
   * @param route The activated route snapshot
   * @returns True to allow, or UrlTree to redirect
   */
  async canActivate(route: ActivatedRouteSnapshot): Promise<boolean | UrlTree> {
    const auth = getAuth();
    const user: User | null = auth.currentUser;

    // Case 1: Auth state already resolved (user object available immediately)
    if (user) {
      return this.checkTokenAndRedirect(user, route.routeConfig?.path);
    }

    // Case 2: Auth state still loading → wait for Firebase to resolve
    return new Promise(resolve => {
      const unsubscribe = auth.onAuthStateChanged(async (u) => {
        unsubscribe();

        if (u) {
          // User signed in after auth state resolved → check token & redirect if necessary
          resolve(await this.checkTokenAndRedirect(u, route.routeConfig?.path));
        } else {
          // No user signed in
          if (route.routeConfig?.path?.startsWith('chat')) {
            // Trying to access chat without a user → redirect to login
            resolve(this.router.createUrlTree(['/login']));
          } else {
            // Already on login route → allow access
            resolve(true);
          }
        }
      });
    });
  }

  /**
   * Check if the user has a valid token and redirect if needed.
   * @param user Firebase User object
   * @param currentPath Current route path
   * @returns True to allow, or UrlTree to redirect
   */
  private async checkTokenAndRedirect(user: User, currentPath?: string): Promise<boolean | UrlTree> {
    try {
      const token = await user.getIdToken();

      if (token) {
        if (currentPath === 'login') {
          // Authenticated user trying to access login → redirect to chat
          return this.router.createUrlTree(['/chat']);
        } else {
          // Authenticated user accessing protected route → allow
          return true;
        }
      }

      // User exists but token could not be retrieved → redirect to login
      return this.router.createUrlTree(['/login']);
    } catch {
      // Any error retrieving token → redirect to login
      return this.router.createUrlTree(['/login']);
    }
  }
}