import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Component, OnInit, Input } from '@angular/core';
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
  imports: [CommonModule, FormsModule, IonContent, IonButton, IonIcon, IonItem, IonTextarea]
})
export class ChatContentComponent implements OnInit {
  // Messages passed from parent
  @Input() messages: any[] = [];
  newMessage = '';
  username = '';

  constructor(private chatService: ChatService) {}

  ngOnInit(): void {
    // Retrieve the username; messages come from the parent component
    this.username = localStorage.getItem('username') || 'Anonymous';
  }

  // Send a new message using the chat service
  sendMessage(): void {
    const text = this.newMessage.trim();
    if (!text) return;
    const message = { text, sent: true, username: this.username, expanded: false };
    this.chatService.sendMessage(message).subscribe(response => {
      this.messages.push(message, response);
      this.newMessage = '';
    });
  }

  // Check if the current message is the first of its type (sent or received)
  isFirstMessageOfType(index: number, sent: boolean): boolean {
    return this.messages.findIndex(m => m.sent === sent) === index;
  }

  // Activate voice chat (placeholder function)
  activateVoiceChat(): void {
    console.log('Voice chat activated');
    // Add your voice chat activation logic here
  }

  // Redo the essay initial (placeholder function)
  redoEssay(): void {
    console.log('Redo essay action triggered');
    // Add logic to redo the initial essay here (e.g., clear messages or navigate to essay input)
  }
}
