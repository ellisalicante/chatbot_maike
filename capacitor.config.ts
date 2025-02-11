import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'io.ionic.starter',
  appName: 'chatbotApp',
  webDir: 'www',
  plugins: {
    Keyboard: {
      resize: 'body', // Cambia a 'body' para probar si esto resuelve el problema
      resizeOnFullScreen: true // Asegúrate de que esta opción esté habilitada
    },
  },
};

export default config;
