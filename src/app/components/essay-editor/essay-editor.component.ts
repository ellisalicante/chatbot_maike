import { Component, EventEmitter, Output } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { IonContent, IonItem, IonTextarea, IonButton, IonIcon } from '@ionic/angular/standalone';

@Component({
  selector: 'app-essay-editor',
  templateUrl: './essay-editor.component.html',
  styleUrls: ['./essay-editor.component.scss'],
  standalone: true,
  imports: [CommonModule, FormsModule, IonContent, IonItem, IonTextarea, IonButton, IonIcon]
})
export class EssayEditorComponent {
  /** Holds the essay text input by the user */
  essayContent: string = '';

  /** Emits the essay content when the user sends it */
  @Output() essaySubmit = new EventEmitter<string>();

  /**
   * Sends the essay content if it's not empty.
   * Clears the input after emitting.
   */
  sendMessage(): void {
    if (this.essayContent.trim()) {
      this.essaySubmit.emit(this.essayContent);
      // Optionally clear the content after sending
      this.essayContent = '';
    }
  }
}
