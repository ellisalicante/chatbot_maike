import { Timestamp } from 'firebase/firestore';

export interface Essay {
  /** Auto-generated Firestore document ID */
  id: string;
  /** Title of the essay */
  title: string;
  /** How many versions exist for this essay */
  versionsCount: number;
  /** When the essay was last modified (i.e. when its latest version was added) */
  lastModified: Timestamp;
}
