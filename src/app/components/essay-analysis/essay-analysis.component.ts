import { CommonModule } from '@angular/common';
import { Component, Input } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { IonContent, IonIcon } from '@ionic/angular/standalone';
import { EssayArgument } from '../../interfaces/essay-argument.interface';

@Component({
  selector: 'app-essay-analysis',
  templateUrl: './essay-analysis.component.html',
  styleUrls: ['./essay-analysis.component.scss'],
  standalone: true,
  imports: [CommonModule, FormsModule, IonContent, IonIcon]
})
export class EssayAnalysisComponent {
  @Input() arguments: EssayArgument[] = [];
  selectedTypeFilters: string[] = [];
  selectedQualityFilters: string[] = [];

  constructor() { }

  /** Toggle a type filter on/off */
  toggleTypeFilter(type: string): void {
    const idx = this.selectedTypeFilters.indexOf(type);
    if (idx >= 0) {
      this.selectedTypeFilters.splice(idx, 1);
    } else {
      this.selectedTypeFilters.push(type);
    }
  }

  /** Toggle a quality filter on/off */
  toggleQualityFilter(quality: string): void {
    const idx = this.selectedQualityFilters.indexOf(quality);
    if (idx >= 0) {
      this.selectedQualityFilters.splice(idx, 1);
    } else {
      this.selectedQualityFilters.push(quality);
    }
  }

  /** Clear all filters */
  clearFilters(): void {
    this.selectedTypeFilters = [];
    this.selectedQualityFilters = [];
  }

  /**
   * Return CSS classes for an argument <span>.
   * Shows type background and badge according to selected filters.
   */
  getArgClasses(arg: EssayArgument): { [key: string]: boolean } {
    const classes: { [key: string]: boolean } = {};
    classes[arg.quality] = true;

    const typeMatch = this.selectedTypeFilters.includes(arg.argumentType);
    const qualityMatch = this.selectedQualityFilters.includes(arg.quality);
    const anyType = this.selectedTypeFilters.length > 0;
    const anyQuality = this.selectedQualityFilters.length > 0;

    if (!anyType && !anyQuality) {
      classes[arg.argumentType] = true;
      return classes;
    }

    if (anyType && !anyQuality) {
      if (typeMatch) {
        classes[arg.argumentType] = true;
      } else {
        classes['no-type-bg'] = true;
        classes['no-quality-badge'] = true;
      }
      return classes;
    }

    if (!anyType && anyQuality) {
      if (qualityMatch) {
        classes[arg.argumentType] = true;
      } else {
        classes['no-type-bg'] = true;
        classes['no-quality-badge'] = true;
      }
      return classes;
    }

    // Both filters active
    if (typeMatch && qualityMatch) {
      classes[arg.argumentType] = true;
    } else {
      classes['no-type-bg'] = true;
      classes['no-quality-badge'] = true;
    }
    return classes;
  }

  /** Check if a type is selected */
  isTypeSelected(type: string): boolean {
    return this.selectedTypeFilters.includes(type);
  }

  /** Check if a quality is selected */
  isQualitySelected(quality: string): boolean {
    return this.selectedQualityFilters.includes(quality);
  }
}
