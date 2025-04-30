import { Injectable } from '@angular/core';
import { CanActivate, Router, UrlTree } from '@angular/router';
import { getAuth, User } from 'firebase/auth';

@Injectable({
  providedIn: 'root'
})
export class AuthGuard implements CanActivate {
  constructor(private router: Router) {}

  async canActivate(): Promise<boolean | UrlTree> {
    const auth = getAuth();
    const user: User | null = auth.currentUser;

    // If we already have a user, try to get their token
    if (user) {
      try {
        const token = await user.getIdToken();
        // Allow if token exists, otherwise send to login
        return token ? true : this.router.createUrlTree(['/login']);
      } catch {
        // On any error, send to login
        return this.router.createUrlTree(['/login']);
      }
    }

    // No user yet: wait for Firebase to tell us
    return new Promise(resolve => {
      const unsubscribe = auth.onAuthStateChanged(async (u) => {
        unsubscribe();
        if (u) {
          try {
            const token = await u.getIdToken();
            // Allow if token exists, otherwise send to login
            resolve(token ? true : this.router.createUrlTree(['/login']));
          } catch {
            resolve(this.router.createUrlTree(['/login']));
          }
        } else {
          // No user signed in
          resolve(this.router.createUrlTree(['/login']));
        }
      });
    });
  }
}