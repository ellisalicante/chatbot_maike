// Import Firebase functions
import { initializeApp } from "firebase/app";
// import { getAnalytics } from "firebase/analytics";
import { getFirestore } from 'firebase/firestore';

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

// Import Angular i18n utilities
import { registerLocaleData } from '@angular/common';
import localeEs from '@angular/common/locales/es';
import { LOCALE_ID } from '@angular/core';

// Register Spanish locale so Angular pipes (date, number, currency) use it globally
registerLocaleData(localeEs);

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
  laptopOutline,
  logOutOutline,
  menuOutline,
  micOutline,
  moonOutline,
  phonePortraitOutline,
  sendOutline,
  sunnyOutline,
  trashOutline
} from 'ionicons/icons';

import { AppComponent } from './app/app.component';
import { routes } from './app/app.routes';

// Register custom icons for Ionicons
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
  'copy-outline': copyOutline,
  'phone-portrait-outline': phonePortraitOutline,
  'laptop-outline': laptopOutline,
  'sunny-outline': sunnyOutline,
  'moon-outline': moonOutline
});

// Bootstrap the Angular/Ionic application
bootstrapApplication(AppComponent, {
  providers: [
    { provide: RouteReuseStrategy, useClass: IonicRouteStrategy },
    provideIonicAngular(),
    provideRouter(routes, withPreloading(PreloadAllModules)),
    provideHttpClient(),

    // Set the default locale for the entire app (affects date/number formatting)
    { provide: LOCALE_ID, useValue: 'es-ES' }
  ],
});
