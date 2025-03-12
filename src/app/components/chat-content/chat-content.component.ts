import { CommonModule } from '@angular/common';
import { Component, Input } from '@angular/core';
import { IonContent } from '@ionic/angular/standalone';

@Component({
  selector: 'app-chat-content',
  templateUrl: './chat-content.component.html',
  styleUrls: ['./chat-content.component.scss'],
  standalone: true,
  imports: [CommonModule, IonContent]
})
export class ChatContentComponent {
  // Messages passed from the parent component (ChatPage)
  @Input() messages: any[] = [];

  /**
   * Check if the current message is the first of its type (sent or received).
   * This helps to apply the collapsed style only once per block.
   * @param index - The index of the current message.
   * @param sent - True if the message was sent by the user.
   */
  isFirstMessageOfType(index: number, sent: boolean): boolean {
    return this.messages.findIndex(m => m.sent === sent) === index;
  }
}
