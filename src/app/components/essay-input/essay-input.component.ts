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
  // Emit event when essay is submitted
  @Output() essaySubmit = new EventEmitter<{ title: string, content: string }>();

  // Optional user name (null if not available)
  @Input() userFullName: string | null = null;

  // Form data
  essayTitle: string = '';
  essayContent: string = '';

  // Greeting options with placeholder
  greetings: string[] = [
    'Hi {name}, ready to write?',
    'Let’s get started, {name}!',
    'Excited to see your ideas, {name}!',
    'Time to write something great, {name}!'
  ];

  // Selected greeting to display
  selectedGreeting: string | null = null;

  ngOnInit() {
    // Pick a random greeting if userName exists
    if (this.userFullName) {
      const name = this.userFullName.split(' ')[0];
      const randomIndex = Math.floor(Math.random() * this.greetings.length);
      this.selectedGreeting = this.greetings[randomIndex].replace('{name}', name);
    }
  }

  // Send essay data if both fields are filled
  submitEssay(): void {
    const title   = this.essayTitle.trim();
    const content = this.essayContent.trim();
    if (!title || !content) return;
    this.essaySubmit.emit({ title, content });
  }
}