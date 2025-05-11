import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable } from 'rxjs';
import { ChatMessage } from '../interfaces/chat-message.interface';

@Injectable({ providedIn: 'root' })
export class ChatService {
  // Base URL for the chat API endpoint
  private apiUrl = 'https://my-app-six-dun.vercel.app/api/messages';

  constructor(private http: HttpClient) {}

  /**
   * Sends a message to the backend API and returns the complete ChatMessage.
   *
   * @param uid - User identifier
   * @param essayId - Current essay identifier
   * @param versionId - Current version identifier
   * @param text - Text content of the message
   * @returns Observable<ChatMessage> with id, sender, text, and timestamp
   */
  sendMessage(
    uid: string,
    essayId: string,
    versionId: string,
    text: string
  ): Observable<ChatMessage> {
    // HTTP options including JSON content header and disabling credentials
    const httpOptions = {
      headers: new HttpHeaders({ 'Content-Type': 'application/json' }),
      withCredentials: false
    };

    // Payload to send to the API
    const payload = { uid, essayId, versionId, text };

    // POST request to the API endpoint, expecting a ChatMessage in response
    return this.http.post<ChatMessage>(this.apiUrl, payload, httpOptions);
  }
}
