import { Component, EventEmitter, Input, Output, ViewChild, ElementRef, NgZone } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Platform } from '@ionic/angular';
import { IonButton, IonContent, IonIcon, IonItem, IonTextarea } from '@ionic/angular/standalone';
import { SpeechRecognition } from '@capacitor-community/speech-recognition';
import { TextToSpeech }    from '@capacitor-community/text-to-speech';

@Component({
  selector: 'app-chat-content',
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    IonContent,
    IonItem,
    IonTextarea,
    IonButton,
    IonIcon
  ],
  templateUrl: './chat-content.component.html',
  styleUrls: ['./chat-content.component.scss'],
})
export class ChatContentComponent {
  @ViewChild('chatContainer', { static: false })
  private chatContainer!: ElementRef<HTMLDivElement>;

  private _messages: Array<{ text: string; sender: string }> = [];

  @Input()
  set messages(msgs: Array<{ text: string; sender: string }>) {
    this._messages = msgs;
    // Scroll and speak after messages update
    setTimeout(() => {
      this.scrollToBottom();
      this.readLastBotMessage();
    }, 0);
  }
  get messages() { return this._messages; }

  @Output() sendMessageEvent = new EventEmitter<string>();
  newMessage = '';

  /** Essay selection from parent */
  private _selectedEssayId: string | null = null;

  @Input()
  set selectedEssayId(id: string | null) {
    // If the essay really changed while voice‐mode is active, exit voice‐mode
    if (id !== this._selectedEssayId && this.isVoiceModeActive) {
      this.exitVoiceMode();
    }
    this._selectedEssayId = id;
  }
  get selectedEssayId(): string | null {
    return this._selectedEssayId;
  } 

  /** Indicates if voice-chat overlay is active */
  isVoiceModeActive = false;

  /** Indicates if microphone is currently listening */
  isListening = false;

  private webRecognition: any;

  constructor(private ngZone: NgZone, private platform: Platform) {
    // Initialize Web Speech API for browser fallback
    const SR = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (SR) {
      this.webRecognition = new SR();
      this.webRecognition.lang = 'en-US';
      this.webRecognition.interimResults = false;
      this.webRecognition.maxAlternatives = 1;
      this.webRecognition.onresult = (event: any) => {
        const transcript = event.results[0][0].transcript.trim();
        this.ngZone.run(() => this.emitUserMessage(transcript));
      };
      this.webRecognition.onend = () => {
        // Stop listening state when recognition ends
        this.isListening = false;
      };
      this.webRecognition.onerror = () => {
        // Reset listening state on error
        this.isListening = false;
      };
    }
  }

  /** Activate voice-chat mode and start listening */
  activateVoiceMode(): void {
    this.isVoiceModeActive = true;
    this.startListening();
  }

  /** Exit voice-chat mode and stop listening */
  exitVoiceMode(): void {
    this.isVoiceModeActive = false;
    this.stopListening();
  }

  /** Toggle listening state in voice-chat mode */
  async toggleVoiceChat(): Promise<void> {
    if (!this.isVoiceModeActive) {
      // First tap enters voice mode
      this.activateVoiceMode();
    } else {
      // Toggle listening on subsequent taps
      if (this.isListening) {
        await this.stopListening();
      } else {
        await this.startListening();
      }
    }
  }

  /** Start speech recognition using native plugin or web API */
  private async startListening(): Promise<void> {
    this.isListening = true;

    if (this.platform.is('hybrid')) {
      // Ensure permissions on native platforms
      const perm = await SpeechRecognition.checkPermissions();
      if (perm.speechRecognition !== 'granted') {
        await SpeechRecognition.requestPermissions();
      }
      try {
        const { matches } = await SpeechRecognition.start({
          language: 'en-US',
          maxResults: 1,
          partialResults: false,
          popup: false
        });
        if (matches?.length) {
          this.ngZone.run(() => this.emitUserMessage(matches[0]));
        }
      } catch (e) {
        console.warn('SpeechRecognition error', e);
      }
      // End listening after native recognition completes
      this.isListening = false;

    } else if (this.webRecognition) {
      // Fallback to browser recognition
      this.webRecognition.start();
    } else {
      alert('Speech recognition not supported on this platform');
      this.isListening = false;
    }
  }

  /** Stop speech recognition without exiting voice mode */
  private async stopListening(): Promise<void> {
    if (this.platform.is('hybrid')) {
      await SpeechRecognition.stop();
    } else if (this.webRecognition) {
      this.webRecognition.stop();
    }
    this.isListening = false;
  }

  /** Handle text message send from input */
  onSendMessage(): void {
    const txt = this.newMessage.trim();
    if (!txt) return;
    this.emitUserMessage(txt);
    this.newMessage = '';
  }

  /** Emit user message to parent component */
  private emitUserMessage(text: string): void {
    this.sendMessageEvent.emit(text);
  }

  /** Scroll chat container to bottom */
  private scrollToBottom(): void {
    if (!this.chatContainer) return;
    this.chatContainer.nativeElement.scrollTop = this.chatContainer.nativeElement.scrollHeight;
  }

  /** Read aloud the last message from bot */
  private readLastBotMessage(): void {
    const last = this._messages[this._messages.length - 1];
    if (!last || last.sender === 'student') return;

    if (this.platform.is('hybrid')) {
      // Use native TTS on mobile
      TextToSpeech.speak({ text: last.text, lang: 'en-US', rate: 1.0 })
        .catch(err => console.warn('TTS error', err));
    } else {
      // Use Web Speech API for synthesis in browser
      const u = new SpeechSynthesisUtterance(last.text);
      u.lang = 'en-US';
      window.speechSynthesis.speak(u);
    }
  }
}