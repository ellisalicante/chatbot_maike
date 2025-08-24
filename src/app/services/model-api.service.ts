import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';
import { ModelInput } from 'src/app/models/launch_main/model-input.model';
import { ModelOutput } from 'src/app/models/launch_main/model-output.model';

@Injectable({ providedIn: 'root' })
export class ModelApiService {
  constructor(private http: HttpClient) {}

  private readonly headers = new HttpHeaders({ 'Content-Type': 'application/json' });

  /** POST /analyze (server enforces analysis mode). */
  analyze(input: ModelInput): Observable<ModelOutput> {
    return this.http.post<ModelOutput>(`${environment.apiUrl}/analyze`, input, { headers: this.headers });
  }

  /** POST /message (server enforces chat-message mode). */
  sendMessage(input: ModelInput): Observable<ModelOutput> {
    return this.http.post<ModelOutput>(`${environment.apiUrl}/message`, input, { headers: this.headers });
  }
}
