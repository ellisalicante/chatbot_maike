import { Timestamp } from 'firebase/firestore';

export interface UserProfile {
  /** Firestore document ID */
  id: string;
  /** The user's email address */
  email: string;
  /** URL to the user's profile picture */
  photoUrl: string;
  /** Display name (e.g. Google full name) */
  displayName: string;
  /** When the user first logged in / was created */
  createdAt: Timestamp;
}
