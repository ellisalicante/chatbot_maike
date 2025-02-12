import { CommonModule } from '@angular/common';
import { HttpClientModule } from '@angular/common/http';
import { Component, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { IonButton, IonButtons, IonContent, IonFooter, IonHeader, IonInput, IonItem, IonLabel, IonList, IonMenu, IonSplitPane, IonTitle, IonToolbar, IonMenuButton, IonApp } from '@ionic/angular/standalone';
import { ChatService } from '../../services/chat.service';

@Component({
  selector: 'app-chat',
  templateUrl: 'chat.page.html',
  styleUrls: ['chat.page.scss'],
  standalone: true,
  imports: [CommonModule, FormsModule, HttpClientModule, IonInput, IonContent, IonHeader, IonToolbar, IonTitle, IonFooter, IonItem, IonButton, IonMenu, IonList, IonSplitPane, IonLabel, IonButtons, IonMenuButton, IonApp ]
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
