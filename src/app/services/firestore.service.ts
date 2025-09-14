import { Injectable } from '@angular/core';
import {
  addDoc,
  collection,
  deleteDoc,
  doc,
  DocumentReference,
  getDocs,
  QueryDocumentSnapshot,
  QuerySnapshot,
  updateDoc,
  serverTimestamp,
  query,
  orderBy,
} from 'firebase/firestore';
import { db } from 'src/main';
import { ChatMessage } from '../interfaces/chat-message.model';
import { ModelOutput } from 'src/app/models/launch_main/model-output.model';
import { Essay } from 'src/app/interfaces/essay.model';

@Injectable({ providedIn: 'root' })
export class FirestoreService {

  //#region Essays

  /** 
   * Get all essays for a user, ordered by lastModified descending.
   * @param uid User ID
   * @returns Promise resolving to array of Essay
   */
  async getUserEssays(uid: string): Promise<Essay[]> {
    const essaysCol = collection(db, 'users', uid, 'essays');
    const q = query(essaysCol, orderBy('lastModified', 'desc'));
    const snap: QuerySnapshot = await getDocs(q);

    const essays: Essay[] = [];
    snap.forEach((docSnap: QueryDocumentSnapshot) => {
      const data = docSnap.data() as any;
      essays.push({ id: docSnap.id, ...data });
    });
    return essays;
  }

  /**
   * Add a new essay with server timestamp and optional JSON memory.
   * @param uid User ID
   * @param essayData Essay fields without `id`
   * @returns DocumentReference of the created essay
   */
  async addEssay(uid: string, essayData: Omit<Essay, 'id'>): Promise<DocumentReference> {
    const essaysCol = collection(db, 'users', uid, 'essays');
    const payload = {
      ...essayData,
      lastModified: (essayData as any).lastModified ?? (serverTimestamp() as any),
      lastMemory: (essayData as any).lastMemory ?? '{}',
    };
    return await addDoc(essaysCol, payload as any);
  }

  /** Update an existing essay with partial fields. */
  async updateEssay(uid: string, essayId: string, data: Partial<Omit<Essay, 'id'>>): Promise<void> {
    const essayRef = doc(db, 'users', uid, 'essays', essayId);
    await updateDoc(essayRef, data as any);
  }

  /** Delete an essay. */
  async deleteEssay(uid: string, essayId: string): Promise<void> {
    const essayRef = doc(db, 'users', uid, 'essays', essayId);
    await deleteDoc(essayRef);
  }

  //#endregion

  //#region Versions

  /** Get all versions for an essay, ordered by createdAt descending. */
  async getEssayVersions(uid: string, essayId: string): Promise<any[]> {
    const versionsCol = collection(db, 'users', uid, 'essays', essayId, 'versions');
    const q = query(versionsCol, orderBy('createdAt', 'desc'));
    const snap = await getDocs(q);

    const versions: any[] = [];
    snap.forEach(d => versions.push({ id: d.id, ...d.data() }));
    return versions;
  }

  /**
   * Add a new version for an essay.
   * @param uid User ID
   * @param essayId Essay ID
   * @param versionData Version content and optional analysis
   * @returns DocumentReference of the created version
   */
  async addVersion(
    uid: string,
    essayId: string,
    versionData: { versionNo: number; content: string; analysis?: ModelOutput }
  ): Promise<DocumentReference> {
    const versionsCol = collection(db, 'users', uid, 'essays', essayId, 'versions');
    return await addDoc(versionsCol, {
      versionNo: versionData.versionNo,
      content: versionData.content,
      analysis: versionData.analysis ?? null,
      createdAt: serverTimestamp(),
    } as any);
  }

  /** Update version content or analysis. */
  async updateVersion(
    uid: string,
    essayId: string,
    versionId: string,
    data: Partial<{ versionNo: number; content: string; analysis: ModelOutput }>
  ): Promise<void> {
    const versionRef = doc(db, 'users', uid, 'essays', essayId, 'versions', versionId);
    await updateDoc(versionRef, data as any);
  }

  //#endregion

  //#region Messages

  /** Get chat messages for an essay, ordered by timestamp ascending. */
  async getChatMessages(uid: string, essayId: string): Promise<any[]> {
    const msgsCol = collection(db, 'users', uid, 'essays', essayId, 'messages');
    const q = query(msgsCol, orderBy('timestamp', 'asc'));
    const snap = await getDocs(q);

    const messages: any[] = [];
    snap.forEach(d => messages.push({ id: d.id, ...d.data() }));
    return messages;
  }

  /** Add a chat message with server timestamp. */
  async addChatMessage(uid: string, essayId: string, messageData: ChatMessage): Promise<DocumentReference> {
    const msgsCol = collection(db, 'users', uid, 'essays', essayId, 'messages');
    return await addDoc(msgsCol, {
      ...messageData,
      timestamp: serverTimestamp(),
    } as any);
  }

  //#endregion
}