import { Routes } from '@angular/router';
import { AuthGuard } from './guards/auth.guard';

export const routes: Routes = [
  // Redirect empty path to login
  { path: '', pathMatch: 'full', redirectTo: 'login' },
  // Login page
  {
    path: 'login',
    loadComponent: () =>
      import('./pages/login/login.page').then((m) => m.LoginPage),
    canActivate: [AuthGuard],
  },
  // Route to navigate to a specific essay by ID
  {
    path: 'chat/:id',
    loadComponent: () =>
      import('./pages/chat/chat.page').then((m) => m.ChatPage),
    canActivate: [AuthGuard],
  },
  // Base chat route: if the user has essays, it opens the most recent one;
  // otherwise it starts a brand-new chat and shows the essay input screen.
  {
    path: 'chat',
    loadComponent: () =>
      import('./pages/chat/chat.page').then((m) => m.ChatPage),
    canActivate: [AuthGuard],
  },
  // Catch-all route: redirect unknown paths to login
  { path: '**', redirectTo: 'login' }
];