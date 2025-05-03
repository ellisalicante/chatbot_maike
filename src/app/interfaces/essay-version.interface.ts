import { Timestamp } from 'firebase/firestore';

export interface EssayVersion {
  /** Auto-generated Firestore document ID */
  id: string;
  /** Sequential version number, starting at 0 */
  versionNo: number;
  /** When this version was created */
  createdAt: Timestamp;
  /** Full text content of the version */
  content: string;
}