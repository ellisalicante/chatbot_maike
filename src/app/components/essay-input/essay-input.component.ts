import { Component, EventEmitter, Output } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { IonContent, IonInput, IonItem, IonTextarea, IonButton, IonIcon } from '@ionic/angular/standalone';

@Component({
  selector: 'app-essay-input',
  templateUrl: './essay-input.component.html',
  styleUrls: ['./essay-input.component.scss'],
  imports: [CommonModule, FormsModule, IonContent, IonInput, IonItem, IonTextarea, IonButton, IonIcon],
  standalone: true
})
export class EssayInputComponent {
  @Output() essaySubmit = new EventEmitter<{ title: string, content: string }>();

  essayTitle: string = '';
  essayContent: string = '';

  // Emit essay data to parent component when the user submits
  submitEssay(): void {
    console.log('Essay Title:', this.essayTitle);
    console.log('Essay Content:', this.essayContent);
    this.essaySubmit.emit({ title: this.essayTitle, content: this.essayContent });
  }
}
