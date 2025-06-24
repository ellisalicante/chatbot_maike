import { Injectable } from '@angular/core';
import { HttpClient }   from '@angular/common/http';
import { Observable }   from 'rxjs';
import { environment }  from '../../environments/environment';

export interface AnalysisInput {
  question_essay: string; 
  essay: string;
  chat_history: Record<number, { role: string; content: string }[]>;
  essay_versions: Record<number, string>;
  perf_AM: boolean;
  memory: any;
}

export interface AnalysisOutput {
  arg_id: string[];
  arg_text: string[];
  arg_type: string[];
  arg_eff: number[];
  final_output: string;
  memory: any;
}

@Injectable({ providedIn: 'root' })
export class AnalysisService {
  constructor(private http: HttpClient) {}

  analyze(input: AnalysisInput): Observable<AnalysisOutput> {
    return this.http.post<AnalysisOutput>(
      `${environment.apiUrl}/analyze`,
      input
    );
  }
}