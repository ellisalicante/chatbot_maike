import { bootstrapApplication } from '@angular/platform-browser';
import { RouteReuseStrategy, provideRouter, withPreloading, PreloadAllModules } from '@angular/router';
import { IonicRouteStrategy, provideIonicAngular } from '@ionic/angular/standalone';
import { provideHttpClient } from "@angular/common/http";

// Importa addIcons y los íconos que necesitas
import { addIcons } from 'ionicons';
import { menuOutline, closeOutline, addCircleOutline, sendOutline, eyeOutline, chatbubbleOutline } from 'ionicons/icons';

import { routes } from './app/app.routes';
import { AppComponent } from './app/app.component';

// Registra los iconos
addIcons({
  'menu-outline': menuOutline,
  'close-outline': closeOutline,
  'add-circle-outline': addCircleOutline,
  'send-outline': sendOutline,
  'eye-outline' : eyeOutline,
  'chatbubble-outline': chatbubbleOutline
});

bootstrapApplication(AppComponent, {
  providers: [
    { provide: RouteReuseStrategy, useClass: IonicRouteStrategy },
    provideIonicAngular(),
    provideRouter(routes, withPreloading(PreloadAllModules)),
    provideHttpClient()
  ],
});
