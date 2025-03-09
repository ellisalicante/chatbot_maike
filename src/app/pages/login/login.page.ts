import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { IonInput, IonList, IonItem, IonButton, IonContent, IonIcon } from '@ionic/angular/standalone';
import { AuthService } from 'src/app/services/auth.service'; // Adjust path as needed

@Component({
  selector: 'app-login',
  templateUrl: 'login.page.html',
  styleUrls: ['login.page.scss'],
  standalone: true,
  imports: [CommonModule, FormsModule, IonInput, IonList, IonItem, IonButton, IonContent, IonIcon],
})
export class LoginPage {
  // Model properties for email and password
  email: string = '';
  password: string = '';

  // Toggle for showing password
  showPassword: boolean = false;
  passwordType: string = 'password';

  // Validation error messages
  emailError: string = '';
  passwordError: string = '';

  // Log message to display warnings or errors on screen
  logMessage: string = '';

  constructor(
    private router: Router,
    private authService: AuthService
  ) {}

  // Toggle password visibility
  toggleShowPassword(): void {
    this.showPassword = !this.showPassword;
    this.passwordType = this.showPassword ? 'text' : 'password';
  }

  // Validate email using regex
  checkEmail(email: string): void {
    // Simple email regex pattern
    const emailRegex = /^[\w-\.]+@([\w-]+\.)+[\w-]{2,4}$/;
    if (!emailRegex.test(email)) {
      this.emailError = "Please enter a valid email address.";
    } else {
      this.emailError = "";
    }
  }

  // Validate password: at least 8 characters, one uppercase, one lowercase, one number, and one special character
  checkPassword(password: string): void {
    const regex = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[\W_]).{8,}$/;
    if (!regex.test(password)) {
      this.passwordError = "Password must be at least 8 characters, include uppercase, lowercase, number, and special character.";
    } else {
      this.passwordError = "";
    }
  }

  // Login using email and password
  loginWithEmail(): void {
    if (this.email.trim().length > 0 && this.password.trim().length > 0) {
      // Check if there are any validation errors before proceeding
      if (this.emailError || this.passwordError) {
        return;
      }
      this.authService.signIn(this.email, this.password)
        .then(userCredential => {
          const user = userCredential.user;
          localStorage.setItem('username', user.email || '');
          this.router.navigate(['/chat']);
        })
        .catch(error => {
          this.logMessage = `Login error: ${error.message}`;
        });
    } else {
      this.logMessage = "Please enter email and password.";
    }
  }

  // Login using Google authentication
  loginWithGoogle(): void {
    this.authService.signInWithGoogle()
      .then(userCredential => {
        const user = userCredential.user;
        localStorage.setItem('username', user.email || '');
        this.router.navigate(['/chat']);
      })
      .catch(error => {
        this.logMessage = `Google login error: ${error.message}`;
      });
  }

  // Sign up using email and password
  signup(): void {
    if (this.email.trim().length > 0 && this.password.trim().length > 0) {
      if (this.emailError || this.passwordError) {
        this.logMessage = "Please fix validation errors before signing up.";
        return;
      }
      this.authService.register(this.email, this.password)
        .then(userCredential => {
          const user = userCredential.user;
          localStorage.setItem('username', user.email || '');
          this.router.navigate(['/chat']);
        })
        .catch(error => {
          this.logMessage = `Signup error: ${error.message}`;
        });
    } else {
      this.logMessage = "Please enter email and password to sign up.";
    }
  }

  // Forgot password: sends a password reset email
  forgotPassword(): void {
    if (this.email.trim().length > 0) {
      this.authService.forgotPassword(this.email)
        .then(() => {
          this.logMessage = "Password reset email sent.";
        })
        .catch(error => {
          this.logMessage = `Forgot password error: ${error.message}`;
        });
    } else {
      this.logMessage = "Please enter your email to reset your password.";
    }
  }
}