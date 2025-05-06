import { CommonModule } from '@angular/common';
import {
  Component,
  EventEmitter,
  Input,
  Output,
  ViewChild,
  ElementRef
} from '@angular/core';
import { FormsModule } from '@angular/forms';
import {
  IonButton,
  IonContent,
  IonIcon,
  IonItem,
  IonTextarea
} from '@ionic/angular/standalone';

@Component({
  selector: 'app-chat-content',
  templateUrl: './chat-content.component.html',
  styleUrls: ['./chat-content.component.scss'],
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    IonContent,
    IonItem,
    IonTextarea,
    IonButton,
    IonIcon
  ]
})
export class ChatContentComponent {
  /** Reference to the scrollable chat container element */
  @ViewChild('chatContainer', { static: false })
  private chatContainer!: ElementRef<HTMLDivElement>;

  /** Internal storage for messages input */
  private _messages: any[] = [];

  /**
   * Input property for chat messages.
   * Uses a setter to detect changes and scroll to bottom whenever messages change.
   */
  @Input()
  set messages(msgs: any[]) {
    this._messages = msgs;
    // Wait for Angular to finish rendering new messages, then scroll
    setTimeout(() => this.scrollToBottom(), 0);
  }
  get messages(): any[] {
    return this._messages;
  }

  /** Emits the new message text when the user sends a message */
  @Output() sendMessageEvent = new EventEmitter<string>();

  /** Bound to the chat input field's ngModel */
  newMessage = '';

  /**
   * Determines if the message at the given index is the first of its type
   * (sent vs. received) to allow grouped styling.
   */
  isFirstMessageOfType(index: number, sent: boolean): boolean {
    return this.messages.findIndex(m => m.sent === sent) === index;
  }

  /**
   * Handler for the send button or Enter key.
   * Emits the trimmed message to the parent and clears the input field.
   */
  onSendMessage(): void {
    const trimmedMessage = this.newMessage.trim();
    if (trimmedMessage) {
      this.sendMessageEvent.emit(trimmedMessage);
      this.newMessage = '';
    }
  }

  /**
   * Stub for activating voice chat functionality.
   * Currently logs to console.
   */
  activateVoiceChat(): void {
    console.log('Voice chat activated');
  }

  /**
   * Scrolls the chat container element to the bottom.
   * Called whenever messages change or after view initialization.
   */
  private scrollToBottom(): void {
    if (!this.chatContainer) {
      return;
    }
    const el = this.chatContainer.nativeElement;
    // Set scrollTop to scrollHeight to scroll to the bottom
    el.scrollTop = el.scrollHeight;
  }
}