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
import { db } from 'src/main'; // Import your Firestore instance

@Component({
  selector: 'app-login',
  templateUrl: 'login.page.html',
  styleUrls: ['login.page.scss'],
  standalone: true,
  imports: [ CommonModule, FormsModule, IonInput, IonList, IonItem, IonButton, IonContent, IonIcon ],
})
export class LoginPage {
  // Two-way bound model properties for the login form
  email: string = '';
  password: string = '';

  // Controls whether password is shown or hidden
  showPassword = false;
  passwordType = 'password';

  // Validation error messages for the form fields
  emailError = '';
  passwordError = '';

  // General log message for feedback to the user
  logMessage = '';

  constructor(
    private router: Router,
    private authService: AuthService
  ) {}

  /**
   * Toggle password visibility in the input field.
   */
  toggleShowPassword(): void {
    this.showPassword = !this.showPassword;
    this.passwordType = this.showPassword ? 'text' : 'password';
  }

  /**
   * Validate the email format using a simple regex.
   * Sets emailError if format is invalid.
   */
  checkEmail(email: string): void {
    const emailRegex = /^[\w-\.]+@([\w-]+\.)+[\w-]{2,4}$/;
    this.emailError = emailRegex.test(email)
      ? ''
      : 'Please enter a valid email address.';
  }

  /**
   * Validate password strength:
   * at least 8 chars, uppercase, lowercase, number, special char.
   */
  checkPassword(password: string): void {
    const regex = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[\W_]).{8,}$/;
    this.passwordError = regex.test(password) ? '' : 'Your password must be at least 8 characters long and include an uppercase letter, a lowercase letter, a number, and a special character.';
  }

  /**
   * Ensure that a Firestore document exists for the user.
   * Creates it on first login and preserves createdAt timestamp.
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
        // Access createdAt via index signature to satisfy TS
        createdAt: isNew ? serverTimestamp() : data['createdAt']
      },
      { merge: true }
    );
  }

  /**
   * Log in with email and password.
   * Creates or updates the corresponding Firestore user document.
   */
  loginWithEmail(): void {
    if (!this.email.trim() || !this.password.trim()) {
      this.logMessage = 'Please enter email and password.';
      return;
    }
    if (this.emailError || this.passwordError) return;

    this.authService.signIn(this.email, this.password)
      .then(async cred => {
        const user = cred.user!;
        await this.ensureUserDoc(user);
        localStorage.setItem('username', user.email || '');
        this.router.navigate(['/chat']);
      })
      .catch(err => this.logMessage = `Login error: ${err.message}`);
  }

  /**
   * Log in using Google OAuth.
   * Also creates or updates the Firestore user document.
   */
  loginWithGoogle(): void {
    this.authService.signInWithGoogle()
      .then(async cred => {
        const user = cred.user!;
        await this.ensureUserDoc(user);
        localStorage.setItem('username', user.email || '');
        this.router.navigate(['/chat']);
      })
      .catch(err => this.logMessage = `Google login error: ${err.message}`);
  }

  /**
   * Register a new user with email/password.
   * On success, creates the Firestore user document.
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
        localStorage.setItem('username', user.email || '');
        this.router.navigate(['/chat']);
      })
      .catch(err => this.logMessage = `Signup error: ${err.message}`);
  }

  /**
   * Send a password reset email to the entered address.
   */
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
