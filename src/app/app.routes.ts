import { Routes } from '@angular/router';
import { LoginPage } from './pages/login/login.page';
import { ChatPage } from './pages/chat/chat.page';
import { AuthGuard } from './guards/auth.guard';

export const routes: Routes = [
  // Redirect empty path to login
  { path: '', redirectTo: 'login', pathMatch: 'full' },

  // Login page
  { path: 'login', component: LoginPage },

  // Route to navigate to a specific essay by ID
  {
    path: 'chat/:id',
    component: ChatPage,
    canActivate: [AuthGuard]
  },

  // Base chat route, shows only the essay input component
  {
    path: 'chat',
    component: ChatPage,
    canActivate: [AuthGuard]
  },

  // Catch-all route: redirect unknown paths to login
  { path: '**', redirectTo: 'login' }
];