import { Component, EventEmitter, Input, Output, ViewChild, ElementRef, NgZone } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Platform } from '@ionic/angular';
import { IonButton, IonContent, IonIcon, IonItem, IonTextarea } from '@ionic/angular/standalone';
import { SpeechRecognition } from '@capacitor-community/speech-recognition';
import { TextToSpeech } from '@capacitor-community/text-to-speech';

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

  /** Internal storage of chat messages */
  private _messages: Array<{ text: string; sender: string }> = [];

  @Input()
  set messages(msgs: Array<{ text: string; sender: string }>) {
    this._messages = msgs;
    // Scroll to bottom and optionally read last bot message
    setTimeout(() => {
      this.scrollToBottom();
      if (this.isVoiceModeActive) {
        this.readLastBotMessage();
      }
    }, 0);
  }
  get messages() { return this._messages; }

  @Output() sendMessageEvent = new EventEmitter<string>();
  newMessage = '';

  /** Currently selected essay ID; exit voice mode on change */
  private _selectedEssayId: string | null = null;

  @Input()
  set selectedEssayId(id: string | null) {
    if (id !== this._selectedEssayId && this.isVoiceModeActive) {
      this.exitVoiceMode();
    }
    this._selectedEssayId = id;
  }
  get selectedEssayId(): string | null { return this._selectedEssayId; }

  /** Indicates if voice-chat overlay is active */
  isVoiceModeActive = false;

  /** Indicates if microphone is currently listening */
  isListening = false;

  /** Web Speech API fallback for browser */
  private webRecognition: any;

  constructor(private ngZone: NgZone, private platform: Platform) {
    // Initialize Web Speech API if available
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
      this.webRecognition.onend = () => { this.isListening = false; };
      this.webRecognition.onerror = () => { this.isListening = false; };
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

  /** Toggle listening state within voice-chat mode */
  async toggleVoiceChat(): Promise<void> {
    if (!this.isVoiceModeActive) {
      // Enter voice mode on first tap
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
      this.isListening = false;

    } else if (this.webRecognition) {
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

  /** Handle sending a text message from input */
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

  /** Scroll chat container to the bottom */
  private scrollToBottom(): void {
    if (!this.chatContainer) return;
    this.chatContainer.nativeElement.scrollTop =
      this.chatContainer.nativeElement.scrollHeight;
  }

  /**
   * Read aloud the last bot message when voice-chat is active,
   * then resume listening for the student after speaking.
   */
  private async readLastBotMessage(): Promise<void> {
    const last = this._messages[this._messages.length - 1];
    if (!last || last.sender === 'user') return;

    if (this.platform.is('hybrid')) {
      try {
        // Speak using native TTS plugin
        await TextToSpeech.speak({ text: last.text, lang: 'en-US', rate: 1.0 });
      } catch (err) {
        console.warn('TTS error', err);
      }
      // Resume listening if still in voice mode
      if (this.isVoiceModeActive) {
        await this.startListening();
      }

    } else {
      // Use Web Speech API for browser TTS
      const utterance = new SpeechSynthesisUtterance(last.text);
      utterance.lang = 'en-US';
      // Resume listening when TTS ends
      utterance.onend = () => {
        if (this.isVoiceModeActive) {
          this.startListening();
        }
      };
      window.speechSynthesis.speak(utterance);
    }
  }
}