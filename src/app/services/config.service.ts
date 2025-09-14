import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

@Injectable({ providedIn: 'root' })
export class ConfigService {

  constructor(private http: HttpClient) {}

  /**
   * Load the argument configuration JSON for a specific model.
   * @template T The expected type of the configuration object
   * @param modelId The model identifier (e.g., 'launch_main')
   * @returns An Observable that emits the configuration object
   */
  loadArgumentConfig<T>(modelId: string): Observable<T> {
    const url = `assets/models/${modelId}/argument-config.json`;
    return this.http.get<T>(url);
  }
}