import { Component, EventEmitter, Input, OnInit, Output } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { IonContent, IonItem, IonTextarea, IonButton, IonIcon } from '@ionic/angular/standalone';

@Component({
  selector: 'app-essay-input',
  templateUrl: './essay-input.component.html',
  styleUrls: ['./essay-input.component.scss'],
  imports: [CommonModule, FormsModule, IonContent, IonItem, IonTextarea, IonButton, IonIcon],
  standalone: true
})
export class EssayInputComponent implements OnInit {
  /** Emit event when essay is submitted with title and content */
  @Output() essaySubmit = new EventEmitter<{ title: string; content: string }>();

  /** Optional full user name (null if not available) */
  @Input() userFullName: string | null = null;

  /** Form data: essay title */
  essayTitle: string = '';

  /** Form data: essay content */
  essayContent: string = '';

  /** Predefined greeting templates */
  greetings: string[] = [
    'Hi {name}, ready to write?',
    'Let’s get started, {name}!',
    'Excited to see your ideas, {name}!',
    'Time to write something great, {name}!'
  ];

  /** Selected greeting to display to user */
  selectedGreeting: string | null = null;

  /** Initialize component and pick a random greeting if userFullName exists */
  ngOnInit() {
    if (this.userFullName) {
      const name = this.userFullName.split(' ')[0];
      const randomIndex = Math.floor(Math.random() * this.greetings.length);
      this.selectedGreeting = this.greetings[randomIndex].replace('{name}', name);
    }
  }

  /**
   * Submit essay data if both title and content are filled
   * Emits event to parent component
   */
  submitEssay(): void {
    const title = this.essayTitle.trim();
    const content = this.essayContent.trim();
    if (!title || !content) return;

    this.essaySubmit.emit({ title, content });
  }
}