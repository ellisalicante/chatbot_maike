import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { IonInput, IonList, IonItem, IonButton, IonContent } from '@ionic/angular/standalone';

@Component({
  selector: 'app-login',
  templateUrl: 'login.page.html',
  styleUrls: ['login.page.scss'],
  standalone: true,
  imports: [FormsModule, IonInput, IonList, IonItem, IonButton, IonContent],
})
export class LoginPage {
  username: string = '';

  constructor(private router: Router) {}

  login() {
    if (this.username.trim().length > 0) {
      localStorage.setItem('username', this.username);
      this.router.navigate(['/chat']);
    }
  }
}
