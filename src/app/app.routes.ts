import { Routes } from '@angular/router';
import { provideHttpClient } from '@angular/common/http';
import { LoginPage } from './pages/login/login.page';
import { ChatPage } from './pages/chat/chat.page';
import { AuthGuard } from './guards/auth.guard'; // Asegúrate de que la ruta sea la correcta

export const routes: Routes = [
  {
    path: '',
    component: LoginPage
  },
  {
    path: 'login',
    redirectTo: '',
    pathMatch: 'full'
  },
  {
    path: 'chat',
    component: ChatPage,
    canActivate: [AuthGuard],
    providers: [provideHttpClient()]
  }
];
