import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';

@Injectable({ providedIn: 'root' })
export class ConfigService {
  constructor(private http: HttpClient) {}

  /**
   * Load the argument config JSON for a specific model.
   * @param modelId The model identifier, e.g., 'launch_main'
   */
  loadArgumentConfig<T>(modelId: string) {
  const url = `assets/models/${modelId}/argument-config.json`;
  return this.http.get<T>(url);
  }
}