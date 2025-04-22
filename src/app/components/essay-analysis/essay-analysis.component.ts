import { CommonModule } from '@angular/common';
import { Component, Input, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { IonContent, IonItem, IonTextarea } from '@ionic/angular/standalone';

@Component({
  selector: 'app-essay-analysis',
  templateUrl: './essay-analysis.component.html',
  styleUrls: ['./essay-analysis.component.scss'],
  standalone: true,
  imports: [CommonModule, FormsModule, IonContent, IonItem, IonTextarea]
})
export class EssayAnalysisComponent implements OnInit {
  @Input() essayContent: string = '';

  constructor() { }

  ngOnInit() {}
}
