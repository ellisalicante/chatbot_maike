import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';
import { ModelInput } from 'src/app/models/launch_main/model-input.model';
import { ModelOutput } from 'src/app/models/launch_main/model-output.model';

@Injectable({ providedIn: 'root' })
export class AnalysisService {
  constructor(private http: HttpClient) {}

  /**
   * POST /analyze with the payload as-is.
   * input.essay must be pre-wrapped with <para-body>…</para-body>.
   */
  analyze(input: ModelInput): Observable<ModelOutput> {
    return this.http.post<ModelOutput>(
      `${environment.apiUrl}/analyze`,
      input,
      { headers: new HttpHeaders({ 'Content-Type': 'application/json' }) }
    );
  }
}
