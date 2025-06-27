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
  updateDoc
} from 'firebase/firestore';
import { AnalysisOutput } from 'src/app/services/analysis.service';
import { db } from 'src/main';

@Injectable({
  providedIn: 'root'
})
export class FirestoreService {

  /**
   * Get all essays for a specific user, ordered by lastModified descending.
   * Path: /users/{uid}/essays
   */
  async getUserEssays(uid: string): Promise<any[]> {
    const snap: QuerySnapshot = await getDocs(
      collection(db, 'users', uid, 'essays')
    );
    const essays: any[] = [];
    snap.forEach((docSnap: QueryDocumentSnapshot) => {
      essays.push({ id: docSnap.id, ...docSnap.data() });
    });
    // sort by lastModified (newest first)
    essays.sort((a, b) => {
      const aTs = a.lastModified?.toMillis?.() ?? a.lastModified;
      const bTs = b.lastModified?.toMillis?.() ?? b.lastModified;
      return bTs - aTs;
    });
    return essays;
  }

  /**
   * Add a new essay under the user's essays subcollection.
   * Returns the created DocumentReference so you can read .id
   * Path: /users/{uid}/essays
   */
  async addEssay(
    uid: string,
    essayData: { title: string; versionsCount: number; lastModified: any }
  ): Promise<DocumentReference> {
    const essayRef = await addDoc(
      collection(db, 'users', uid, 'essays'),
      essayData
    );
    return essayRef;
  }

  /**
   * Update an existing essay document, including lastModified.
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
   * Delete an essay document.
   * Path: /users/{uid}/essays/{essayId}
   */
  async deleteEssay(uid: string, essayId: string): Promise<void> {
    const essayRef = doc(db, 'users', uid, 'essays', essayId);
    await deleteDoc(essayRef);
  }

  /**
   * Get all versions for a specific essay.
   * Path: /users/{uid}/essays/{essayId}/versions
   */
  async getEssayVersions(uid: string, essayId: string): Promise<any[]> {
    const querySnapshot = await getDocs(
      collection(db, 'users', uid, 'essays', essayId, 'versions')
    );
    const versions: any[] = [];
    querySnapshot.forEach(docSnap => {
      versions.push({ id: docSnap.id, ...docSnap.data() });
    });
    return versions;
  }

  /**
   * Add a new version under the essay's versions subcollection.
   * Returns the created DocumentReference so you can read .id
   * Path: /users/{uid}/essays/{essayId}/versions
   */
  async addVersion(
    uid: string,
    essayId: string,
    versionData: {
      versionNo: number;
      createdAt: any;
      content: string;
      analysis?: AnalysisOutput;
    }
  ): Promise<DocumentReference> {
    const versionRef = await addDoc(
      collection(db, 'users', uid, 'essays', essayId, 'versions'),
      versionData
    );
    return versionRef;
  }

  /**
   * Update an existing version document.
   * Path: /users/{uid}/essays/{essayId}/versions/{versionId}
   */
  async updateVersion(
    uid: string,
    essayId: string,
    versionId: string,
    data: Partial<{
      versionNo: number;
      content: string;
      analysis: AnalysisOutput;
    }>
  ): Promise<void> {
    const versionRef = doc(
      db,
      'users',
      uid,
      'essays',
      essayId,
      'versions',
      versionId
    );
    await updateDoc(versionRef, data);
  }

  /**
   * Delete a version document.
   * Path: /users/{uid}/essays/{essayId}/versions/{versionId}
   */
  async deleteVersion(
    uid: string,
    essayId: string,
    versionId: string
  ): Promise<void> {
    const versionRef = doc(
      db,
      'users',
      uid,
      'essays',
      essayId,
      'versions',
      versionId
    );
    await deleteDoc(versionRef);
  }

  /**
   * Get all messages for a specific version.
   * Path: /users/{uid}/essays/{essayId}/versions/{versionId}/messages
   */
  async getVersionMessages(
    uid: string,
    essayId: string,
    versionId: string
  ): Promise<any[]> {
    const querySnapshot = await getDocs(
      collection(
        db,
        'users',
        uid,
        'essays',
        essayId,
        'versions',
        versionId,
        'messages'
      )
    );
    const messages: any[] = [];
    querySnapshot.forEach(docSnap => {
      messages.push({ id: docSnap.id, ...docSnap.data() });
    });
    return messages;
  }

  /**
   * Add a new message under the version's messages subcollection.
   * Path: /users/{uid}/essays/{essayId}/versions/{versionId}/messages
   */
  async addMessage(
    uid: string,
    essayId: string,
    versionId: string,
    messageData: { sender: string; text: string; timestamp: any }
  ): Promise<void> {
    await addDoc(
      collection(
        db,
        'users',
        uid,
        'essays',
        essayId,
        'versions',
        versionId,
        'messages'
      ),
      messageData
    );
  }

  /**
   * Update an existing message document.
   * Path: /users/{uid}/essays/{essayId}/versions/{versionId}/messages/{messageId}
   */
  async updateMessage(
    uid: string,
    essayId: string,
    versionId: string,
    messageId: string,
    data: Partial<{ sender: string; text: string }>
  ): Promise<void> {
    const msgRef = doc(
      db,
      'users',
      uid,
      'essays',
      essayId,
      'versions',
      versionId,
      'messages',
      messageId
    );
    await updateDoc(msgRef, data);
  }

  /**
   * Delete a message document.
   * Path: /users/{uid}/essays/{essayId}/versions/{versionId}/messages/{messageId}
   */
  async deleteMessage(
    uid: string,
    essayId: string,
    versionId: string,
    messageId: string
  ): Promise<void> {
    const msgRef = doc(
      db,
      'users',
      uid,
      'essays',
      essayId,
      'versions',
      versionId,
      'messages',
      messageId
    );
    await deleteDoc(msgRef);
  }
}