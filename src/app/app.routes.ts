import { Routes } from '@angular/router';
import { LoginPage } from './pages/login/login.page';
import { ChatPage } from './pages/chat/chat.page';
import { AuthGuard } from './guards/auth.guard';

export const routes: Routes = [
  { path: '', redirectTo: 'login', pathMatch: 'full' },
  { path: 'login', component: LoginPage },
  {
    path: 'chat',
    component: ChatPage,
    canActivate: [AuthGuard]
  },
  { path: '**', redirectTo: 'login' }
];