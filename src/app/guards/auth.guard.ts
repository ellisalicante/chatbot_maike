import { Injectable } from '@angular/core';
import { CanActivate, Router, UrlTree, ActivatedRouteSnapshot } from '@angular/router';
import { getAuth, User } from 'firebase/auth';

@Injectable({
  providedIn: 'root'
})
export class AuthGuard implements CanActivate {
  constructor(private router: Router) {}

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
          // User signed in after auth state resolved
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

  private async checkTokenAndRedirect(user: User, currentPath?: string): Promise<boolean | UrlTree> {
    try {
      const token = await user.getIdToken();

      if (token) {
        if (currentPath === 'login') {
          // Authenticated user trying to access login → redirect to chat
          return this.router.createUrlTree(['/chat']);
        } else {
          // Authenticated user accessing a protected route (chat) → allow
          return true;
        }
      }

      // User object exists but token could not be retrieved → redirect to login
      return this.router.createUrlTree(['/login']);
    } catch {
      // Any error while retrieving token → redirect to login
      return this.router.createUrlTree(['/login']);
    }
  }
}