// Import Firebase functions
import { initializeApp } from "firebase/app";
// import { getAnalytics } from "firebase/analytics";
import { getFirestore } from 'firebase/firestore';

// Your Firebase configuration
const firebaseConfig = {
  apiKey: "AIzaSyDhHoKW-eqaId1fwHFKHJNyaM3InW1BgLE",
  authDomain: "chatbotmaikeapp.firebaseapp.com",
  projectId: "chatbotmaikeapp",
  storageBucket: "chatbotmaikeapp.firebasestorage.app",
  messagingSenderId: "748299725539",
  appId: "1:748299725539:web:70c71986dff956067473d6",
  measurementId: "G-F70YY5QE1P"
};

// Initialize Firebase
const app = initializeApp(firebaseConfig);
// const analytics = getAnalytics(app);
export const db = getFirestore(app);

import { bootstrapApplication } from '@angular/platform-browser';
import { RouteReuseStrategy, provideRouter, withPreloading, PreloadAllModules } from '@angular/router';
import { IonicRouteStrategy, provideIonicAngular } from '@ionic/angular/standalone';
import { provideHttpClient } from "@angular/common/http";

// Import icons and register them
import { addIcons } from 'ionicons';
import {
  menuOutline,
  closeOutline,
  addCircleOutline,
  sendOutline,
  eyeOutline,
  eyeOffOutline,
  chatbubbleOutline,
  logOutOutline,
  micOutline,
  createOutline,
  checkmarkCircleOutline,
  closeCircleOutline,
  alertCircleOutline
} from 'ionicons/icons';

import { routes } from './app/app.routes';
import { AppComponent } from './app/app.component';

addIcons({
  'menu-outline': menuOutline,
  'close-outline': closeOutline,
  'add-circle-outline': addCircleOutline,
  'send-outline': sendOutline,
  'eye-outline': eyeOutline,
  'eye-off-outline': eyeOffOutline,
  'chatbubble-outline': chatbubbleOutline,
  'log-out-outline': logOutOutline,
  'mic-outline': micOutline,
  'create-outline': createOutline,
  'checkmark-circle-outline': checkmarkCircleOutline,
  'alert-circle-outline': alertCircleOutline,
  'close-circle-outline': closeCircleOutline
});

bootstrapApplication(AppComponent, {
  providers: [
    { provide: RouteReuseStrategy, useClass: IonicRouteStrategy },
    provideIonicAngular(),
    provideRouter(routes, withPreloading(PreloadAllModules)),
    provideHttpClient()
  ],
});
