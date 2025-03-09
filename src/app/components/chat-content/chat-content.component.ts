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
  // Messages are passed from the parent component
  @Input() messages: any[] = [];
  newMessage = '';
  username = '';

  constructor(private chatService: ChatService) {}

  ngOnInit(): void {
    // Get the username from localStorage; messages come from the parent.
    this.username = localStorage.getItem('username') || 'Anonymous';
  }

  // Sends a new message using the chat service
  sendMessage(): void {
    const text = this.newMessage.trim();
    if (!text) return;
    const message = { text, sent: true, username: this.username, expanded: false };
    this.chatService.sendMessage(message).subscribe(response => {
      // Add the new message to the list. (Assuming the array reference is maintained)
      this.messages.push(message, response);
      this.newMessage = '';
    });
  }

  // Checks if the current message is the first of its type (sent or received)
  isFirstMessageOfType(index: number, sent: boolean): boolean {
    return this.messages.findIndex(m => m.sent === sent) === index;
  }
}
