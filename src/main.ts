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

import { provideHttpClient } from "@angular/common/http";
import { bootstrapApplication } from '@angular/platform-browser';
import { PreloadAllModules, RouteReuseStrategy, provideRouter, withPreloading } from '@angular/router';
import { IonicRouteStrategy, provideIonicAngular } from '@ionic/angular/standalone';

// Import icons and register them
import { addIcons } from 'ionicons';
import {
  addCircleOutline,
  alertCircleOutline,
  chatbubbleOutline,
  checkmarkCircleOutline,
  closeCircleOutline,
  closeOutline,
  copyOutline,
  createOutline,
  eyeOffOutline,
  eyeOutline,
  logOutOutline,
  menuOutline,
  micOutline,
  sendOutline,
  trashOutline
} from 'ionicons/icons';

import { AppComponent } from './app/app.component';
import { routes } from './app/app.routes';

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
  'close-circle-outline': closeCircleOutline,
  'trash-outline': trashOutline,
  'copy-outline': copyOutline
});

bootstrapApplication(AppComponent, {
  providers: [
    { provide: RouteReuseStrategy, useClass: IonicRouteStrategy },
    provideIonicAngular(),
    provideRouter(routes, withPreloading(PreloadAllModules)),
    provideHttpClient()
  ],
});
