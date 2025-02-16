import { CommonModule } from '@angular/common';
import { HttpClientModule } from '@angular/common/http';
import { Component, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { IonButton, IonButtons, IonContent, IonHeader, IonInput, IonItem, IonList, IonMenu, IonSplitPane, IonTitle, IonToolbar, IonMenuButton, IonApp, IonIcon, IonMenuToggle } from '@ionic/angular/standalone';
import { ChatService } from '../../services/chat.service';
import { MenuController } from '@ionic/angular';

@Component({
  selector: 'app-chat',
  templateUrl: 'chat.page.html',
  styleUrls: ['chat.page.scss'],
  standalone: true,
  imports: [CommonModule, FormsModule, HttpClientModule, IonInput, IonContent, IonHeader, IonToolbar, IonTitle, IonItem, IonButton, IonMenu, IonList, IonSplitPane, IonButtons, IonMenuButton, IonApp, IonIcon, IonMenuToggle ],
  providers: [MenuController]
})
export class ChatPage implements OnInit {
  messages: any[] = [];
  newMessage = '';
  username: string = '';
  // Variable para controlar si el menú está colapsado (true: oculto, false: visible)
  menuCollapsed: boolean = false;

  constructor(private chatService: ChatService, private menuController: MenuController) {}

  ngOnInit() {
    this.username = localStorage.getItem('username') || 'Anonymous';
    this.loadMessages();
  }

  loadMessages() {
    this.chatService.getMessages(this.username).subscribe((messages) => {
      this.messages = messages;
    });
  }

  sendMessage() {
    if (this.newMessage.trim().length > 0) {
      const message = { text: this.newMessage, sent: true, username: this.username };
      this.chatService.sendMessage(message).subscribe((response) => {
        this.messages.push(message);
        this.messages.push(response);
        this.newMessage = '';
      });
    }
  }

  // Método para alternar manualmente el estado del menú
  toggleMenu() {
    this.menuCollapsed = !this.menuCollapsed;
    if (this.menuCollapsed) {
      this.menuController.close('main-menu');
    } else {
      this.menuController.open('main-menu');
    }
  }
}
