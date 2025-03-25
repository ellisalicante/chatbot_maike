import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { IonButton, IonContent, IonIcon, IonItem, IonTextarea } from '@ionic/angular/standalone';

@Component({
  selector: 'app-essay-analysis',
  templateUrl: './essay-analysis.component.html',
  styleUrls: ['./essay-analysis.component.scss'],
  standalone: true,
  imports: [CommonModule, FormsModule, IonContent, IonItem, IonTextarea, IonButton, IonIcon]
})
export class EssayAnalysisComponent  implements OnInit {

  constructor() { }

  ngOnInit() {}

}
