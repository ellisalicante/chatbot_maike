import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Component, OnInit } from '@angular/core';
import {
  IonContent,
  IonItem,
  IonButton,
  IonIcon,
  IonTextarea
} from '@ionic/angular/standalone';
import { ChatService } from 'src/app/services/chat.service';

@Component({
  selector: 'app-chat-content',
  templateUrl: './chat-content.component.html',
  styleUrls: ['./chat-content.component.scss'],
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    IonContent,
    IonButton,
    IonIcon,
    IonItem,
    IonTextarea
  ]
})
export class ChatContentComponent implements OnInit {
  messages: any[] = [];
  newMessage = '';
  username = '';

  constructor(private chatService: ChatService) {}

  ngOnInit(): void {
    this.username = localStorage.getItem('username') || 'Anonymous';
    this.loadMessages();
  }

  loadMessages(): void {
    this.chatService.getMessages(this.username).subscribe(msgs => {
      this.messages = msgs;
    });
  }

  sendMessage(): void {
    const text = this.newMessage.trim();
    if (!text) return;
    const message = { text, sent: true, username: this.username, expanded: false };
    this.chatService.sendMessage(message).subscribe(response => {
      this.messages.push(message, response);
      this.newMessage = '';
    });
  }

  isFirstMessageOfType(index: number, sent: boolean): boolean {
    return this.messages.findIndex(m => m.sent === sent) === index;
  }
}
