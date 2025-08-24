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
   * List user essays ordered by lastModified (desc) on the server.
   * Having Firestore order here avoids client-side sorting and keeps things consistent.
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
   * Create a new essay document.
   * - Initializes `lastModified` with server time (if not passed).
   * - Initializes `lastMemory` as JSON string '{}' (Option C) to avoid nested arrays later.
   */
  async addEssay(
    uid: string,
    essayData: Omit<Essay, 'id'>
  ): Promise<DocumentReference> {
    const essaysCol = collection(db, 'users', uid, 'essays');

    const payload = {
      ...essayData,
      lastModified: (essayData as any).lastModified ?? (serverTimestamp() as any),
      lastMemory: (essayData as any).lastMemory ?? '{}', // keep as JSON string
    };

    return await addDoc(essaysCol, payload as any);
  }

  /**
   * Update an essay with partial data (e.g., versionsCount, lastModified, lastMemory).
   * Accepts a Partial of the Essay (excluding id).
   */
  async updateEssay(
    uid: string,
    essayId: string,
    data: Partial<Omit<Essay, 'id'>>
  ): Promise<void> {
    const essayRef = doc(db, 'users', uid, 'essays', essayId);
    await updateDoc(essayRef, data as any);
  }

  /**
   * Update essay memory and bump lastModified.
   * - Forces memory to a JSON string (Option C) to avoid nested array path issues.
   * - Also updates lastModified (single source of "last activity").
   */
  async updateEssayMemory(uid: string, essayId: string, memory: any): Promise<void> {
    const essayRef = doc(db, 'users', uid, 'essays', essayId);

    const serialized =
      typeof memory === 'string' ? memory : JSON.stringify(memory ?? {});

    await updateDoc(essayRef, {
      lastMemory: serialized,
      lastModified: serverTimestamp(),
    } as any);
  }

  /**
   * Delete an essay (does not delete subcollections).
   * If you need recursive delete, do it from backend or use callable functions.
   */
  async deleteEssay(uid: string, essayId: string): Promise<void> {
    const essayRef = doc(db, 'users', uid, 'essays', essayId);
    await deleteDoc(essayRef);
  }

  //#endregion

  //#region Versions

  /**
   * List versions ordered by createdAt (desc) to show the newest version first.
   */
  async getEssayVersions(uid: string, essayId: string): Promise<any[]> {
    const versionsCol = collection(db, 'users', uid, 'essays', essayId, 'versions');
    const q = query(versionsCol, orderBy('createdAt', 'desc'));
    const snap = await getDocs(q);

    const versions: any[] = [];
    snap.forEach(d => versions.push({ id: d.id, ...d.data() }));
    return versions;
  }

  /**
   * Create a new version.
   * NOTE:
   *  - We intentionally DO NOT update parent essay (versionsCount / lastModified) here,
   *    because your ChatPage already calls `updateEssay` right after `addVersion`.
   *    This avoids double-incrementing and keeps all parent updates in one place.
   */
  async addVersion(
    uid: string,
    essayId: string,
    versionData: {
      versionNo: number;
      createdAt?: any;           // ignored; we set serverTimestamp()
      content: string;
      analysis?: ModelOutput;
    }
  ): Promise<DocumentReference> {
    const versionsCol = collection(db, 'users', uid, 'essays', essayId, 'versions');

    const ref = await addDoc(
      versionsCol,
      {
        versionNo: versionData.versionNo,
        content: versionData.content,
        analysis: versionData.analysis ?? null,
        createdAt: serverTimestamp(), // enforce server time
      } as any
    );

    return ref;
  }

  /**
   * Update a version document (content/analysis).
   */
  async updateVersion(
    uid: string,
    essayId: string,
    versionId: string,
    data: Partial<{ versionNo: number; content: string; analysis: ModelOutput }>
  ): Promise<void> {
    const versionRef = doc(db, 'users', uid, 'essays', essayId, 'versions', versionId);
    await updateDoc(versionRef, data as any);
  }

  /**
   * Delete a version (counter is not auto-adjusted).
   * If you need to maintain `versionsCount`, do it in the caller.
   */
  async deleteVersion(uid: string, essayId: string, versionId: string): Promise<void> {
    const versionRef = doc(db, 'users', uid, 'essays', essayId, 'versions', versionId);
    await deleteDoc(versionRef);
  }

  //#endregion

  //#region Messages (essay-level)

  /**
   * List chat messages ordered by `timestamp` (asc) for natural reading order.
   * Keep the field name consistent with ChatPage to avoid confusion.
   */
  async getChatMessages(uid: string, essayId: string): Promise<any[]> {
    const msgsCol = collection(db, 'users', uid, 'essays', essayId, 'messages');
    const q = query(msgsCol, orderBy('timestamp', 'asc'));
    const snap = await getDocs(q);

    const messages: any[] = [];
    snap.forEach(d => messages.push({ id: d.id, ...d.data() }));
    return messages;
  }

  /**
   * Create a chat message.
   * - Sets `timestamp` with server time.
   * - Never writes `createdAt` (we standardize on `timestamp`).
   */
  async addChatMessage(
    uid: string,
    essayId: string,
    messageData: ChatMessage
  ): Promise<DocumentReference> {
    const msgsCol = collection(db, 'users', uid, 'essays', essayId, 'messages');
    return await addDoc(
      msgsCol,
      {
        ...messageData,
        timestamp: serverTimestamp(),
      } as any
    );
  }

  /**
   * Update a chat message.
   */
  async updateChatMessage(
    uid: string,
    essayId: string,
    messageId: string,
    data: Partial<ChatMessage>
  ): Promise<void> {
    const msgRef = doc(db, 'users', uid, 'essays', essayId, 'messages', messageId);
    await updateDoc(msgRef, data as any);
  }

  /**
   * Delete a chat message.
   */
  async deleteChatMessage(uid: string, essayId: string, messageId: string): Promise<void> {
    const msgRef = doc(db, 'users', uid, 'essays', essayId, 'messages', messageId);
    await deleteDoc(msgRef);
  }

  //#endregion
}