import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { ArgumentConfig } from '../models/launch_main/argument-config.interface';

@Injectable({ providedIn: 'root' })
export class ConfigService {
  constructor(private http: HttpClient) {}

  /**
   * Load the argument config JSON for a specific model.
   * @param modelId The model identifier, e.g., 'launch_main'
   */
  loadArgumentConfig(modelId: string) {
  const url = `assets/models/${modelId}/argument-config.json`;
  return this.http.get<ArgumentConfig>(url);
}

  /**
   * Extract the argument type keys from the config.
   * @param config The loaded config object
   */
  deriveTypes(config: ArgumentConfig): string[] {
    return Object.keys(config.arg_type);
  }

  /**
   * Extract the argument quality labels from the config.
   * @param config The loaded config object
   */
  deriveQualities(config: ArgumentConfig): string[] {
    return Object.values(config.arg_eff).map(e => e.label.toLowerCase());
  }

  /**
   * Returns only the qualities that should be shown (based on config.show).
   */
  getVisibleQualities(config: ArgumentConfig): string[] {
    return Object.values(config.arg_eff)
      .filter(e => e.show)
      .map(e => e.label.toLowerCase());
  }
}