import { Timestamp } from 'firebase/firestore';

export interface ChatMessage {
  /** Auto-generated Firestore document ID */
  id: string;
  /** Who sent it: 'user' or 'IA' */
  sender: 'user' | 'IA';
  /** The message text */
  text: string;
  /** When this message was sent */
  timestamp: Timestamp;
}
