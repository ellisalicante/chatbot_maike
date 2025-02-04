import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClientModule } from '@angular/common/http';
import { ChatService } from '../../services/chat.service';
import { IonInput, IonItem, IonContent, IonHeader, IonToolbar, IonTitle, IonFooter, IonButton, IonTabs, IonTabBar, IonTabButton, IonLabel } from '@ionic/angular/standalone';

@Component({
  selector: 'app-chat',
  templateUrl: 'chat.page.html',
  styleUrls: ['chat.page.scss'],
  standalone: true,
  imports: [CommonModule, FormsModule, HttpClientModule, IonInput, IonContent, IonHeader, IonToolbar, IonTitle, IonFooter, IonItem, IonButton, IonTabs, IonTabBar, IonTabButton, IonLabel]
})
export class ChatPage implements OnInit {
  messages: any[] = [];
  newMessage = '';
  username: string = '';

  constructor(private chatService: ChatService) {}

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
}
