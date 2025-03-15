import { CommonModule } from '@angular/common';
import { Component, EventEmitter, Input, Output } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { IonButton, IonContent, IonIcon, IonItem, IonTextarea } from '@ionic/angular/standalone';

@Component({
  selector: 'app-chat-content',
  templateUrl: './chat-content.component.html',
  styleUrls: ['./chat-content.component.scss'],
  standalone: true,
  imports: [CommonModule, FormsModule, IonContent, IonItem, IonTextarea, IonButton, IonIcon]
})
export class ChatContentComponent {
  /** Array of messages passed from the parent component (ChatPage) */
  @Input() messages: any[] = [];

  /** Emits the new message text when the user sends a message */
  @Output() sendMessageEvent = new EventEmitter<string>();

  /** Bound to the chat input field */
  newMessage: string = '';

  /**
   * Checks if the current message is the first of its type (sent or received)
   * to apply collapsed styling only once per message block.
   * @param index - Index of the current message.
   * @param sent - Whether the message was sent by the user.
   * @returns True if this is the first message of the given type.
   */
  isFirstMessageOfType(index: number, sent: boolean): boolean {
    return this.messages.findIndex(m => m.sent === sent) === index;
  }

  /**
   * Called when the user presses the send button or the Enter key.
   * Emits the trimmed message and clears the input.
   */
  onSendMessage(): void {
    const trimmedMessage = this.newMessage.trim();
    if (trimmedMessage) {
      this.sendMessageEvent.emit(trimmedMessage);
      this.newMessage = '';
    }
  }

  /**
   * Activate voice chat action (stub function).
   */
  activateVoiceChat(): void {
    console.log('Voice chat activated');
  }

  /**
   * Trigger redo essay action (stub function).
   */
  redoEssay(): void {
    console.log('Redo essay action triggered');
  }
}
