import { Timestamp } from 'firebase/firestore';

export interface UserProfile {
  /** The user's email address */
  email: string;
  /** URL to the user's profile picture */
  photoUrl: string;
  /** Display name (e.g. Google full name) */
  displayName: string;
  /** When the user first logged in / was created */
  createdAt: Timestamp;
}
