import { ComponentFixture, TestBed } from '@angular/core/testing';
import { IonicModule } from '@ionic/angular';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { RouterTestingModule } from '@angular/router/testing';

import { LoginPage } from './login.page';
import { AuthService } from 'src/app/services/auth.service';

describe('LoginPage', () => {
  let component: LoginPage;
  let fixture: ComponentFixture<LoginPage>;
  let router: Router;
  let authServiceSpy: any;

  beforeEach(async () => {
    authServiceSpy = jasmine.createSpyObj('AuthService', [
      'signIn',
      'signInWithGoogle',
      'register',
      'forgotPassword'
    ]);

    await TestBed.configureTestingModule({
      imports: [IonicModule.forRoot(), FormsModule, RouterTestingModule, LoginPage],
      providers: [
        { provide: AuthService, useValue: authServiceSpy },
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(LoginPage);
    component = fixture.componentInstance;
    router = TestBed.inject(Router);
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('toggleShowPassword should switch passwordType', () => {
    expect(component.passwordType).toBe('password');
    component.toggleShowPassword();
    expect(component.passwordType).toBe('text');
    component.toggleShowPassword();
    expect(component.passwordType).toBe('password');
  });

  it('checkEmail should set error for invalid email', () => {
    component.checkEmail('invalid');
    expect(component.emailError).toBe('Please enter a valid email address.');
    component.checkEmail('valid@example.com');
    expect(component.emailError).toBe('');
  });

  it('checkPassword should set error for weak password', () => {
    component.checkPassword('abc');
    expect(component.passwordError).toContain('Your password must');
    component.checkPassword('Strong1!');
    expect(component.passwordError).toBe('');
  });

  it('loginWithEmail should set logMessage if fields are empty', () => {
    component.email = '';
    component.password = '';
    component.loginWithEmail();
    expect(component.logMessage).toBe('Please enter email and password.');
  });

  it('signup should set logMessage if fields are empty', () => {
    component.email = '';
    component.password = '';
    component.signup();
    expect(component.logMessage).toBe('Please enter email and password to sign up.');
  });

  it('forgotPassword should set logMessage if email is empty', () => {
    component.email = '';
    component.forgotPassword();
    expect(component.logMessage).toBe('Please enter your email to reset your password.');
  });
});
