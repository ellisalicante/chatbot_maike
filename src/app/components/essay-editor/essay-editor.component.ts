import { Component, EventEmitter, Input, Output } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { IonContent, IonItem, IonTextarea, IonButton, IonIcon } from '@ionic/angular/standalone';

@Component({
  selector: 'app-essay-editor',
  templateUrl: './essay-editor.component.html',
  styleUrls: ['./essay-editor.component.scss'],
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
export class EssayEditorComponent {
  /** Essay text received from parent component */
  @Input() essayContent: string = '';

  /** Emits essay content changes for two-way binding */
  @Output() essayContentChange = new EventEmitter<string>();

  /** Emits raw essay text when the user submits */
  @Output() essaySubmit = new EventEmitter<string>();

  /**
   * Emit essay content to parent component when user clicks submit
   * Ignores empty content
   */
  submitEssay(): void {
    const content = this.essayContent.trim();
    if (!content) return;

    this.essaySubmit.emit(content);
  }
}