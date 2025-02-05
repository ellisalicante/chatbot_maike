import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable } from 'rxjs';

@Injectable({
  providedIn: 'root'
})
export class ChatService {
  private apiUrl = 'https://my-app-six-dun.vercel.app/api/messages';

  constructor(private http: HttpClient) {}

  getMessages(username: string): Observable<any[]> {
    const httpOptions = {
      headers: new HttpHeaders({
        'Content-Type': 'application/json'
      }),
      withCredentials: false  // <--- Esto ayuda a evitar bloqueos de CORS en móviles
    };
    return this.http.get<any[]>(`${this.apiUrl}?username=${username}`, httpOptions);
  }

  sendMessage(message: any): Observable<any> {
    const httpOptions = {
      headers: new HttpHeaders({
        'Content-Type': 'application/json'
      }),
      withCredentials: false  // <--- Lo mismo aquí
    };
    return this.http.post<any>(this.apiUrl, message, httpOptions);
  }
}
