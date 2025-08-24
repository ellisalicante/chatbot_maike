import { Timestamp } from 'firebase/firestore';

export interface ChatMessage {
  /** Who sent it: 'user' or 'AI' */
  sender: 'user' | 'AI';
  /** The message text */
  text: string;
  /** When this message was sent */
  timestamp: Timestamp;
}