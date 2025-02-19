import { CommonModule } from '@angular/common';
import { Component, OnInit, HostListener } from '@angular/core';
import { FormsModule } from '@angular/forms';
import {
  IonButton,
  IonButtons,
  IonContent,
  IonHeader,
  IonItem,
  IonList,
  IonMenu,
  IonSplitPane,
  IonTitle,
  IonToolbar,
  IonApp,
  IonIcon,
  IonMenuToggle,
  IonImg
} from '@ionic/angular/standalone';
import { MenuController } from '@ionic/angular';
import { ChatContentComponent } from '../../components/chat-content/chat-content.component';

@Component({
  selector: 'app-chat',
  templateUrl: 'chat.page.html',
  styleUrls: ['chat.page.scss'],
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    IonContent,
    IonHeader,
    IonToolbar,
    IonTitle,
    IonItem,
    IonButton,
    IonMenu,
    IonList,
    IonSplitPane,
    IonButtons,
    IonApp,
    IonIcon,
    IonMenuToggle,
    IonImg,
    ChatContentComponent
  ],
  providers: [MenuController]
})
export class ChatPage implements OnInit {
  menuCollapsed = false;
  isDesktop: boolean = window.innerWidth >= 769;

  constructor(private menuController: MenuController) {}

  ngOnInit(): void {
    // La lógica de mensajes se maneja en ChatContentComponent
  }

  @HostListener('window:resize')
  onResize(): void {
    this.isDesktop = window.innerWidth >= 769;
  }

  toggleMenu(): void {
    this.menuCollapsed = !this.menuCollapsed;
    if (this.menuCollapsed) {
      this.menuController.close('main-menu');
    } else {
      this.menuController.open('main-menu');
    }
  }

  selectOption(option: string): void {
    console.log('Opción seleccionada:', option);
    this.menuController.close('main-menu');
  }
}
