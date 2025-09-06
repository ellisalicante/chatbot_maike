import { CommonModule } from '@angular/common';
import {
  Component,
  Input,
  OnChanges,
  OnInit,
  SimpleChanges,
} from '@angular/core';
import { FormsModule } from '@angular/forms';
import { IonButton, IonContent, IonIcon } from '@ionic/angular/standalone';
import { ArgumentConfig } from 'src/app/models/launch_main/argument-config.model';
import { ModelOutput } from 'src/app/models/launch_main/model-output.model';
import { ConfigService } from 'src/app/services/config.service';

@Component({
  selector: 'app-essay-analysis',
  templateUrl: './essay-analysis.component.html',
  styleUrls: ['./essay-analysis.component.scss'],
  standalone: true,
  imports: [CommonModule, FormsModule, IonContent, IonIcon, IonButton],
})
export class EssayAnalysisComponent implements OnInit, OnChanges {
  @Input() modelOutput!: ModelOutput; // Input data containing argument IDs, texts, types, and effectiveness scores

  indices: number[] = []; // Array of argument indices for iteration
  selectedTypeFilters: string[] = []; // Active argument type filters
  selectedQualityFilters: string[] = []; // Active quality filters

  config?: ArgumentConfig; // Configuration loaded from the server defining colors and visibility settings
  typeKeys: string[] = []; // Keys for argument types
  effKeys: string[] = []; // Keys for argument effectiveness values

  constructor(private configService: ConfigService) {}

  ngOnInit(): void {
    // Load argument configuration on component initialization
    this.configService.loadArgumentConfig<ArgumentConfig>('launch_main')
      .subscribe((cfg) => {
        this.config = cfg;
        this.typeKeys = Object.keys(cfg.arg_type); // Extract all type keys
        this.effKeys = Object.keys(cfg.arg_eff); // Extract all effectiveness keys

        // Initialize default filters based on config.show flags
        this.selectedTypeFilters = this.typeKeys.filter(
          (key) => cfg.arg_type[key].show
        );
        this.selectedQualityFilters = this.effKeys
          .filter((key) => cfg.arg_eff[key].show)
          .map((key) => cfg.arg_eff[key].label.toLowerCase());

        // If model data is already present, generate indices for display
        if (this.modelOutput) {
          this.indices = this.generateIndices();
        }
      });
  }

  ngOnChanges(changes: SimpleChanges): void {
    // Regenerate indices if the input modelOutput changes after initial load
    if (changes['modelOutput'] && this.modelOutput && this.config) {
      this.indices = this.generateIndices();
    }
  }

  // Create an array of indices to iterate over argument arrays
  private generateIndices(): number[] {
    return this.modelOutput.arg_id.map((_, idx) => idx);
  }

  // Helper to get argument text by index
  getContent(idx: number): string {
    return this.modelOutput.arg_text[idx];
  }

  // Helper to get argument type by index
  getType(idx: number): string {
    return this.modelOutput.arg_type[idx];
  }

  // Get the string key used for effectiveness lookup
  getEffKey(idx: number): string {
    return String(this.modelOutput.arg_eff[idx]);
  }

  // Convert effectiveness key to human-readable label (lowercase)
  getQuality(idx: number): string {
    const key = this.getEffKey(idx);
    return this.config!.arg_eff[key].label.toLowerCase();
  }

  // Compute CSS classes for each argument span based on selected filters
  getArgClasses(idx: number): { [key: string]: boolean } {
    const classes: Record<string, boolean> = {};
    const type = this.getType(idx);
    const quality = this.getQuality(idx);

    const typeMatch = this.selectedTypeFilters.includes(type);
    const qualityMatch = this.selectedQualityFilters.includes(quality);

    classes['arg'] = true; // Base class
    classes['highlight'] = true; // Always apply highlight wrapper

    const anyType = this.selectedTypeFilters.length > 0;
    const anyQuality = this.selectedQualityFilters.length > 0;

    // If no filters are active, show all arguments
    if (!anyType && !anyQuality) return classes;

    // If only type filters are active, hide non-matching types
    if (anyType && !anyQuality) {
      if (!typeMatch)
        Object.assign(classes, {
          'no-type-bg': true,
          'no-quality-badge': true,
        });
      return classes;
    }

    // If only quality filters are active, hide non-matching qualities
    if (!anyType && anyQuality) {
      if (!qualityMatch)
        Object.assign(classes, {
          'no-type-bg': true,
          'no-quality-badge': true,
        });
      return classes;
    }

    // If both filters are active, hide arguments that don't match both
    if (!(typeMatch && qualityMatch))
      Object.assign(classes, { 'no-type-bg': true, 'no-quality-badge': true });
    return classes;
  }

  // Toggle inclusion of a type filter
  toggleTypeFilter(type: string): void {
    const idx = this.selectedTypeFilters.indexOf(type);
    idx >= 0
      ? this.selectedTypeFilters.splice(idx, 1)
      : this.selectedTypeFilters.push(type);
  }

  // Toggle inclusion of a quality filter
  toggleQualityFilter(quality: string): void {
    const idx = this.selectedQualityFilters.indexOf(quality);
    idx >= 0
      ? this.selectedQualityFilters.splice(idx, 1)
      : this.selectedQualityFilters.push(quality);
  }

  // Clear all active filters
  clearFilters(): void {
    this.selectedTypeFilters = [];
    this.selectedQualityFilters = [];
  }

  // Select all argument types at once
  selectAllTypes(): void {
    this.selectedTypeFilters = [...this.typeKeys];
  }

  // Select all quality levels at once
  selectAllQualities(): void {
    this.selectedQualityFilters = this.effKeys.map((key) =>
      this.config!.arg_eff[key].label.toLowerCase()
    );
  }

  // Check if a type filter is active
  isTypeSelected(type: string): boolean {
    return this.selectedTypeFilters.includes(type);
  }

  // Check if a quality filter is active
  isQualitySelected(quality: string): boolean {
    return this.selectedQualityFilters.includes(quality);
  }
}
