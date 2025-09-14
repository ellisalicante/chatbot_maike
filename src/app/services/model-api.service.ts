import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';
import { ModelInput } from 'src/app/models/launch_main/model-input.model';
import { ModelOutput } from 'src/app/models/launch_main/model-output.model';

@Injectable({ providedIn: 'root' })
export class ModelApiService {
  private readonly headers = new HttpHeaders({ 'Content-Type': 'application/json' });

  constructor(private http: HttpClient) {}

  /**
   * Send a request to the /analyze endpoint to perform essay analysis.
   * @param input ModelInput containing essay, messages, versions, and memory
   * @returns Observable emitting ModelOutput with analysis results
   */
  analyze(input: ModelInput): Observable<ModelOutput> {
    return this.http.post<ModelOutput>(`${environment.apiUrl}/analyze`, input, { headers: this.headers });
  }

  /**
   * Send a request to the /message endpoint for chat message processing.
   * @param input ModelInput containing essay, messages, versions, and memory
   * @returns Observable emitting ModelOutput with chat response
   */
  sendMessage(input: ModelInput): Observable<ModelOutput> {
    return this.http.post<ModelOutput>(`${environment.apiUrl}/message`, input, { headers: this.headers });
  }
}