import { Injectable } from '@angular/core';
import { CanActivate, Router, UrlTree } from '@angular/router';
import { getAuth } from 'firebase/auth';

@Injectable({
  providedIn: 'root'
})
export class AuthGuard implements CanActivate {
  constructor(private router: Router) {}

  // CanActivate now returns a Promise<boolean | UrlTree>
  async canActivate(): Promise<boolean | UrlTree> {
    const auth = getAuth();
    const user = auth.currentUser;
    
    // If user is already loaded, get the token
    if (user) {
      try {
        const token = await user.getIdToken();
        // Optionally, puedes validar claims o fecha de expiración del token aquí
        if (token) {
          return true;
        }
        return this.router.createUrlTree(['/login']);
      } catch (error) {
        return this.router.createUrlTree(['/login']);
      }
    } else {
      // If currentUser is null, wait for auth state change
      return new Promise((resolve) => {
        const unsubscribe = auth.onAuthStateChanged(async (user) => {
          unsubscribe();
          if (user) {
            try {
              const token = await user.getIdToken();
              resolve(token ? true : this.router.createUrlTree(['/login']));
            } catch (error) {
              resolve(this.router.createUrlTree(['/login']));
            }
          } else {
            resolve(this.router.createUrlTree(['/login']));
          }
        });
      });
    }
  }
}
