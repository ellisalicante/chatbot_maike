import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import {
  IonInput,
  IonList,
  IonItem,
  IonButton,
  IonContent,
  IonIcon
} from '@ionic/angular/standalone';
import { User } from 'firebase/auth';
import { doc, setDoc, getDoc, serverTimestamp } from 'firebase/firestore';
import { AuthService } from 'src/app/services/auth.service';
import { db } from 'src/main'; // Firestore instance

@Component({
  selector: 'app-login',
  templateUrl: 'login.page.html',
  styleUrls: ['login.page.scss'],
  standalone: true,
  imports: [ CommonModule, FormsModule, IonInput, IonList, IonItem, IonButton, IonContent, IonIcon ],
})
export class LoginPage {
  /** Two-way bound model property for email input */
  email: string = '';

  /** Two-way bound model property for password input */
  password: string = '';

  /** Controls whether password is visible */
  showPassword = false;

  /** Current input type for password field ('text' or 'password') */
  passwordType = 'password';

  /** Validation error message for email input */
  emailError = '';

  /** Validation error message for password input */
  passwordError = '';

  /** General feedback message displayed to user */
  logMessage = '';

  constructor(
    private router: Router,
    private authService: AuthService
  ) {}

  /** Toggle visibility of password input field */
  toggleShowPassword(): void {
    this.showPassword = !this.showPassword;
    this.passwordType = this.showPassword ? 'text' : 'password';
  }

  /** Validate email format using regex and set emailError if invalid */
  checkEmail(email: string): void {
    const emailRegex = /^[\w-\.]+@([\w-]+\.)+[\w-]{2,4}$/;
    this.emailError = emailRegex.test(email)
      ? ''
      : 'Please enter a valid email address.';
  }

  /** Validate password strength: min 8 chars, upper, lower, number, special */
  checkPassword(password: string): void {
    const regex = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[\W_]).{8,}$/;
    this.passwordError = regex.test(password)
      ? ''
      : 'Your password must be at least 8 characters long and include an uppercase letter, a lowercase letter, a number, and a special character.';
  }

  /**
   * Ensure a Firestore user document exists
   * Creates document on first login, preserves createdAt timestamp
   */
  private async ensureUserDoc(user: User) {
    const userRef = doc(db, 'users', user.uid);
    const snap = await getDoc(userRef);
    const isNew = !snap.exists();
    const data = snap.data() ?? {};

    await setDoc(
      userRef,
      {
        email: user.email,
        photoUrl: user.photoURL || null,
        displayName: user.displayName || null,
        createdAt: isNew ? serverTimestamp() : data['createdAt']
      },
      { merge: true }
    );
  }

  /**
   * Log in with email and password
   * Updates or creates Firestore user document and navigates to chat
   */
  async loginWithEmail(): Promise<void> {
    if (!this.email.trim() || !this.password.trim()) {
      this.logMessage = 'Please enter email and password.';
      return;
    }
    if (this.emailError || this.passwordError) return;

    try {
      await this.authService.signOut();
      const cred = await this.authService.signIn(this.email, this.password);
      await this.ensureUserDoc(cred.user!);
      await this.router.navigate(['/chat']);
    } catch (err: any) {
      this.logMessage = `Login error: ${err.message}`;
    }
  }

  /**
   * Log in using Google OAuth
   * Also updates or creates Firestore user document
   */
  loginWithGoogle(): void {
    this.authService.signInWithGoogle()
      .then(async cred => {
        const user = cred.user!;
        await this.ensureUserDoc(user);
        this.router.navigate(['/chat']);
      })
      .catch(err => this.logMessage = `Google login error: ${err.message}`);
  }

  /**
   * Register a new user with email/password
   * Creates Firestore user document on success
   */
  signup(): void {
    if (!this.email.trim() || !this.password.trim()) {
      this.logMessage = 'Please enter email and password to sign up.';
      return;
    }
    if (this.emailError || this.passwordError) {
      this.logMessage = 'Please fix validation errors before signing up.';
      return;
    }

    this.authService.register(this.email, this.password)
      .then(async cred => {
        const user = cred.user!;
        await this.ensureUserDoc(user);
        this.router.navigate(['/chat']);
      })
      .catch(err => this.logMessage = `Signup error: ${err.message}`);
  }

  /** Send password reset email to entered email */
  forgotPassword(): void {
    if (!this.email.trim()) {
      this.logMessage = 'Please enter your email to reset your password.';
      return;
    }
    this.authService.forgotPassword(this.email)
      .then(() => this.logMessage = 'Password reset email sent.')
      .catch(err => this.logMessage = `Forgot password error: ${err.message}`);
  }
}