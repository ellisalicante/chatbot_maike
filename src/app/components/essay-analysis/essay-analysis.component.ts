import { CommonModule } from '@angular/common';
import { Component, Input } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { IonContent, IonIcon } from '@ionic/angular/standalone';
import { Quality, EssayArgument } from '../../interfaces/essay-argument.interface';

@Component({
  selector: 'app-essay-analysis',
  templateUrl: './essay-analysis.component.html',
  styleUrls: ['./essay-analysis.component.scss'],
  standalone: true,
  imports: [CommonModule, FormsModule, IonContent, IonIcon]
})
export class EssayAnalysisComponent {
  /** List of arguments fetched from backend */
  @Input() arguments: EssayArgument[] = [];

  constructor() {}

  /** Map quality to the right IonIcon name */
  getIconName(q: Quality): string {
    switch (q) {
      case 'effective':    
        return 'checkmark-circle-outline';
      case 'adequate':      
        return 'alert-circle-outline';
      case 'ineffective':  
        return 'close-circle-outline';
      default:
        return '';
    }
  }
}