import { Component, EventEmitter, Input, Output } from '@angular/core';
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
  // Receive essay content from parent
  @Input() essayContent: string = '';

  // Emit essay content when submitted
  @Output() essaySubmit = new EventEmitter<string>();

  // Send the essay if not empty. Do not clear the content so it remains visible.
  sendMessage(): void {
    if (this.essayContent.trim()) {
      this.essaySubmit.emit(this.essayContent);
      // Optionally, you can clear the content here if needed.
      // this.essayContent = '';
    }
  }
}
