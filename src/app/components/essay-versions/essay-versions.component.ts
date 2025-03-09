import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';
import { IonContent, IonList, IonItem, IonLabel } from '@ionic/angular/standalone';

// Interface for an essay version
export interface EssayVersion {
  content: string;
  timestamp: Date;
}

@Component({
  selector: 'app-essay-versions',
  templateUrl: './essay-versions.component.html',
  styleUrls: ['./essay-versions.component.scss'],
  imports: [CommonModule, IonContent, IonList, IonItem, IonLabel],
  standalone: true,
})
export class EssayVersionsComponent {
  // Input property for the list of versions
  @Input() versions: EssayVersion[] = [];
}
