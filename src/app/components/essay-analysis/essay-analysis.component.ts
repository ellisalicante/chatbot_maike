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
  /** Input model containing argument IDs, texts, types, and effectiveness scores */
  @Input() modelOutput!: ModelOutput;

  /** Array of argument indices for iteration in template */
  indices: number[] = [];

  /** Active argument type filters */
  selectedTypeFilters: string[] = [];

  /** Active quality filters */
  selectedQualityFilters: string[] = [];

  /** Loaded argument configuration including colors and visibility */
  config?: ArgumentConfig;

  /** List of argument type keys from configuration */
  typeKeys: string[] = [];

  /** List of effectiveness keys from configuration */
  effKeys: string[] = [];

  constructor(private configService: ConfigService) {}

  /** Load argument configuration and initialize filters on component initialization */
  ngOnInit(): void {
    this.configService.loadArgumentConfig<ArgumentConfig>('launch_main')
      .subscribe((cfg) => {
        this.config = cfg;
        this.typeKeys = Object.keys(cfg.arg_type); // Extract type keys
        this.effKeys = Object.keys(cfg.arg_eff);   // Extract effectiveness keys

        // Initialize default type filters based on config.show flags
        this.selectedTypeFilters = this.typeKeys.filter(
          (key) => cfg.arg_type[key].show
        );

        // Initialize default quality filters based on config.show flags
        this.selectedQualityFilters = this.effKeys
          .filter((key) => cfg.arg_eff[key].show)
          .map((key) => cfg.arg_eff[key].label.toLowerCase());

        // Generate indices if model data is already present
        if (this.modelOutput) {
          this.indices = this.generateIndices();
        }
      });
  }

  /** Regenerate indices if input modelOutput changes */
  ngOnChanges(changes: SimpleChanges): void {
    if (changes['modelOutput'] && this.modelOutput && this.config) {
      this.indices = this.generateIndices();
    }
  }

  /** Create an array of indices to iterate over arguments */
  private generateIndices(): number[] {
    return this.modelOutput.arg_id.map((_, idx) => idx);
  }

  /** Return argument text by index */
  getContent(idx: number): string {
    return this.modelOutput.arg_text[idx];
  }

  /** Return argument type by index */
  getType(idx: number): string {
    return this.modelOutput.arg_type[idx];
  }

  /** Return the string key for effectiveness lookup */
  getEffKey(idx: number): string {
    return String(this.modelOutput.arg_eff[idx]);
  }

  /** Return human-readable label (lowercase) for argument quality */
  getQuality(idx: number): string {
    const key = this.getEffKey(idx);
    return this.config!.arg_eff[key].label.toLowerCase();
  }

  /** Compute CSS classes for an argument span based on selected type and quality filters */
  getArgClasses(idx: number): { [key: string]: boolean } {
    const classes: Record<string, boolean> = {};
    const type = this.getType(idx);
    const quality = this.getQuality(idx);

    const typeMatch = this.selectedTypeFilters.includes(type);
    const qualityMatch = this.selectedQualityFilters.includes(quality);

    classes['arg'] = true;       // Base argument class
    classes['highlight'] = true; // Always highlight

    const anyType = this.selectedTypeFilters.length > 0;
    const anyQuality = this.selectedQualityFilters.length > 0;

    // Show all arguments if no filters are active
    if (!anyType && !anyQuality) return classes;

    // Hide non-matching types if only type filters are active
    if (anyType && !anyQuality) {
      if (!typeMatch)
        Object.assign(classes, {
          'no-type-bg': true,
          'no-quality-badge': true,
        });
      return classes;
    }

    // Hide non-matching qualities if only quality filters are active
    if (!anyType && anyQuality) {
      if (!qualityMatch)
        Object.assign(classes, {
          'no-type-bg': true,
          'no-quality-badge': true,
        });
      return classes;
    }

    // Hide arguments that don't match both type and quality filters
    if (!(typeMatch && qualityMatch))
      Object.assign(classes, { 'no-type-bg': true, 'no-quality-badge': true });

    return classes;
  }

  /** Toggle inclusion of a type filter */
  toggleTypeFilter(type: string): void {
    const idx = this.selectedTypeFilters.indexOf(type);
    idx >= 0
      ? this.selectedTypeFilters.splice(idx, 1)
      : this.selectedTypeFilters.push(type);
  }

  /** Toggle inclusion of a quality filter */
  toggleQualityFilter(quality: string): void {
    const idx = this.selectedQualityFilters.indexOf(quality);
    idx >= 0
      ? this.selectedQualityFilters.splice(idx, 1)
      : this.selectedQualityFilters.push(quality);
  }

  /** Clear all active type and quality filters */
  clearFilters(): void {
    this.selectedTypeFilters = [];
    this.selectedQualityFilters = [];
  }

  /** Select all argument types */
  selectAllTypes(): void {
    this.selectedTypeFilters = [...this.typeKeys];
  }

  /** Select all argument quality levels */
  selectAllQualities(): void {
    this.selectedQualityFilters = this.effKeys.map((key) =>
      this.config!.arg_eff[key].label.toLowerCase()
    );
  }

  /** Check if a type filter is active */
  isTypeSelected(type: string): boolean {
    return this.selectedTypeFilters.includes(type);
  }

  /** Check if a quality filter is active */
  isQualitySelected(quality: string): boolean {
    return this.selectedQualityFilters.includes(quality);
  }
}