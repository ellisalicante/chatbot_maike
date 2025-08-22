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
} from 'firebase/firestore';
import { ModelOutput } from 'src/app/models/launch_main/model-output.model';
import { ChatMessage } from '../interfaces/chat-message.model';
import { db } from 'src/main';

@Injectable({ providedIn: 'root' })
export class FirestoreService {
  //#region Essays

  /**
   * List all essays for a user, sorted by lastModified (desc).
   * Path: /users/{uid}/essays
   */
  async getUserEssays(uid: string): Promise<any[]> {
    const snap: QuerySnapshot = await getDocs(collection(db, 'users', uid, 'essays'));
    const essays: any[] = [];
    snap.forEach((docSnap: QueryDocumentSnapshot) => {
      essays.push({ id: docSnap.id, ...docSnap.data() });
    });
    essays.sort((a, b) => {
      const aTs = a.lastModified?.toMillis?.() ?? a.lastModified;
      const bTs = b.lastModified?.toMillis?.() ?? b.lastModified;
      return bTs - aTs;
    });
    return essays;
  }

  /**
   * Create a new essay.
   * Path: /users/{uid}/essays
   */
  async addEssay(
    uid: string,
    essayData: { title: string; versionsCount: number; lastModified: any }
  ): Promise<DocumentReference> {
    return await addDoc(collection(db, 'users', uid, 'essays'), essayData);
  }

  /**
   * Update an existing essay.
   * Path: /users/{uid}/essays/{essayId}
   */
  async updateEssay(
    uid: string,
    essayId: string,
    data: Partial<{ title: string; versionsCount: number; lastModified: any }>
  ): Promise<void> {
    const essayRef = doc(db, 'users', uid, 'essays', essayId);
    await updateDoc(essayRef, data);
  }

  /**
   * Delete an essay (does not delete subcollections).
   * Path: /users/{uid}/essays/{essayId}
   */
  async deleteEssay(uid: string, essayId: string): Promise<void> {
    const essayRef = doc(db, 'users', uid, 'essays', essayId);
    await deleteDoc(essayRef);
  }

  //#endregion

  //#region Versions

  /**
   * List all versions for an essay.
   * Path: /users/{uid}/essays/{essayId}/versions
   */
  async getEssayVersions(uid: string, essayId: string): Promise<any[]> {
    const snap = await getDocs(collection(db, 'users', uid, 'essays', essayId, 'versions'));
    const versions: any[] = [];
    snap.forEach(d => versions.push({ id: d.id, ...d.data() }));
    return versions;
  }

  /**
   * Create a new version for an essay.
   * Path: /users/{uid}/essays/{essayId}/versions
   */
  async addVersion(
    uid: string,
    essayId: string,
    versionData: {
      versionNo: number;
      createdAt: any;
      content: string;
      analysis?: ModelOutput;
    }
  ): Promise<DocumentReference> {
    return await addDoc(collection(db, 'users', uid, 'essays', essayId, 'versions'), versionData);
  }

  /**
   * Update a version document.
   * Path: /users/{uid}/essays/{essayId}/versions/{versionId}
   */
  async updateVersion(
    uid: string,
    essayId: string,
    versionId: string,
    data: Partial<{ versionNo: number; content: string; analysis: ModelOutput }>
  ): Promise<void> {
    const versionRef = doc(db, 'users', uid, 'essays', essayId, 'versions', versionId);
    await updateDoc(versionRef, data);
  }

  /**
   * Delete a version.
   * Path: /users/{uid}/essays/{essayId}/versions/{versionId}
   */
  async deleteVersion(uid: string, essayId: string, versionId: string): Promise<void> {
    const versionRef = doc(db, 'users', uid, 'essays', essayId, 'versions', versionId);
    await deleteDoc(versionRef);
  }

  //#endregion

  //#region Messages (essay-level)

  /**
   * List all chat messages for an essay.
   * Path: /users/{uid}/essays/{essayId}/messages
   */
  async getChatMessages(uid: string, essayId: string): Promise<any[]> {
    const snap = await getDocs(collection(db, 'users', uid, 'essays', essayId, 'messages'));
    const messages: any[] = [];
    snap.forEach(d => messages.push({ id: d.id, ...d.data() }));
    return messages;
  }

  /**
   * Create a chat message at essay level.
   * Path: /users/{uid}/essays/{essayId}/messages
   */
  async addChatMessage(
    uid: string,
    essayId: string,
    messageData: ChatMessage
  ): Promise<DocumentReference> {
    return await addDoc(collection(db, 'users', uid, 'essays', essayId, 'messages'), messageData);
  }

  /**
   * Update a chat message at essay level.
   * Path: /users/{uid}/essays/{essayId}/messages/{messageId}
   */
  async updateChatMessage(
    uid: string,
    essayId: string,
    messageId: string,
    data: Partial<ChatMessage>
  ): Promise<void> {
    const msgRef = doc(db, 'users', uid, 'essays', essayId, 'messages', messageId);
    await updateDoc(msgRef, data);
  }

  /**
   * Delete a chat message at essay level.
   * Path: /users/{uid}/essays/{essayId}/messages/{messageId}
   */
  async deleteChatMessage(uid: string, essayId: string, messageId: string): Promise<void> {
    const msgRef = doc(db, 'users', uid, 'essays', essayId, 'messages', messageId);
    await deleteDoc(msgRef);
  }

  //#endregion
}