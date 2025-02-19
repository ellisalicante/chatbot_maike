import { bootstrapApplication } from '@angular/platform-browser';
import { RouteReuseStrategy, provideRouter, withPreloading, PreloadAllModules } from '@angular/router';
import { IonicRouteStrategy, provideIonicAngular } from '@ionic/angular/standalone';
import { provideHttpClient } from "@angular/common/http";

// Importa addIcons y los íconos que necesitas
import { addIcons } from 'ionicons';
import { menuOutline, closeOutline, searchOutline, addCircleOutline, sendOutline } from 'ionicons/icons';

import { routes } from './app/app.routes';
import { AppComponent } from './app/app.component';

// Registra los iconos
addIcons({
  'menu-outline': menuOutline,
  'close-outline': closeOutline,
  'search-outline': searchOutline,
  'add-circle-outline': addCircleOutline,
  'send-outline': sendOutline
});

bootstrapApplication(AppComponent, {
  providers: [
    { provide: RouteReuseStrategy, useClass: IonicRouteStrategy },
    provideIonicAngular(),
    provideRouter(routes, withPreloading(PreloadAllModules)),
    provideHttpClient()
  ],
});
