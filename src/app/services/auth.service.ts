import { Injectable } from '@angular/core';
import { 
  getAuth, 
  signInWithEmailAndPassword, 
  createUserWithEmailAndPassword, 
  signOut, 
  signInWithPopup, 
  GoogleAuthProvider,
  sendPasswordResetEmail 
} from 'firebase/auth';

@Injectable({ providedIn: 'root' })
export class AuthService {
  private auth = getAuth(); // Firebase auth instance

  /**
   * Sign in a user with email and password.
   * @param email User email
   * @param password User password
   * @returns A Promise resolving to the authentication credential
   */
  signIn(email: string, password: string) {
    return signInWithEmailAndPassword(this.auth, email, password);
  }

  /**
   * Register a new user with email and password.
   * @param email User email
   * @param password User password
   * @returns A Promise resolving to the created user credential
   */
  register(email: string, password: string) {
    return createUserWithEmailAndPassword(this.auth, email, password);
  }

  /**
   * Sign in using Google OAuth via popup.
   * @returns A Promise resolving to the authentication credential
   */
  signInWithGoogle() {
    const provider = new GoogleAuthProvider();
    return signInWithPopup(this.auth, provider);
  }

  /**
   * Sign out the currently authenticated user.
   * @returns A Promise resolving when sign out is complete
   */
  signOut() {
    return signOut(this.auth);
  }

  /**
   * Send a password reset email to the given address.
   * @param email User email
   * @returns A Promise resolving when the email is sent
   */
  forgotPassword(email: string) {
    return sendPasswordResetEmail(this.auth, email);
  }
}