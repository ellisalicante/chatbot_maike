import { Timestamp } from 'firebase/firestore';

export interface Essay {
  /** Auto-generated Firestore document ID */
  id: string;
  /** Title of the essay */
  title: string;
  /** How many versions exist for this essay */
  versionsCount: number;
  /** Last activity timestamp */
  lastModified: Timestamp;
  /** Latest memory snapshot for this essay */
  lastMemory?: any;
}