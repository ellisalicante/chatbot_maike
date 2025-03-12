import { Injectable } from '@angular/core';
import { db } from 'src/main'; 
import {
  collection,
  getDocs,
  addDoc,
  updateDoc,
  deleteDoc,
  doc
} from 'firebase/firestore';

@Injectable({
  providedIn: 'root'
})
export class FirestoreService {

  // Get data from a Firestore collection
  async getCollectionData(collectionName: string): Promise<any[]> {
    const querySnapshot = await getDocs(collection(db, collectionName));
    const data: any[] = [];
    querySnapshot.forEach((docSnapshot) => {
      data.push({ id: docSnapshot.id, ...docSnapshot.data() });
    });
    return data;
  }

  // Add a new document to a collection
  async addDocument(collectionName: string, document: any): Promise<void> {
    await addDoc(collection(db, collectionName), document);
  }

  // Update an existing document by id
  async updateDocument(collectionName: string, id: string, data: any): Promise<void> {
    const docRef = doc(db, collectionName, id);
    await updateDoc(docRef, data);
  }

  // Delete a document by id
  async deleteDocument(collectionName: string, id: string): Promise<void> {
    const docRef = doc(db, collectionName, id);
    await deleteDoc(docRef);
  }

  async addDocumentPath(path: [string, ...string[]], document: any): Promise<void> {
    await addDoc(collection(db, ...path), document);
  }
}
