import { CommonModule } from '@angular/common';
import { HttpClientModule } from '@angular/common/http';
import { Component, OnInit, HostListener } from '@angular/core';
import { FormsModule } from '@angular/forms';
import {
  IonButton,
  IonButtons,
  IonContent,
  IonHeader,
  IonInput,
  IonItem,
  IonList,
  IonMenu,
  IonSplitPane,
  IonTitle,
  IonToolbar,
  IonApp,
  IonIcon,
  IonMenuToggle
} from '@ionic/angular/standalone';
import { ChatService } from '../../services/chat.service';
import { MenuController } from '@ionic/angular';

@Component({
  selector: 'app-chat',
  templateUrl: 'chat.page.html',
  styleUrls: ['chat.page.scss'],
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    HttpClientModule,
    IonInput,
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
    IonMenuToggle
  ],
  providers: [MenuController]
})
export class ChatPage implements OnInit {
  messages: any[] = [];
  newMessage = '';
  username: string = '';
  menuCollapsed = false;
  isDesktop: boolean = window.innerWidth >= 769;

  constructor(
    private chatService: ChatService,
    private menuController: MenuController
  ) {}

  ngOnInit(): void {
    this.username = localStorage.getItem('username') || 'Anonymous';
    this.loadMessages();
  }

  @HostListener('window:resize')
  onResize(): void {
    this.isDesktop = window.innerWidth >= 769;
  }

  loadMessages(): void {
    this.chatService.getMessages(this.username).subscribe(messages => {
      this.messages = messages;
    });
  }

  sendMessage(): void {
    if (this.newMessage.trim().length > 0) {
      const message = { text: this.newMessage, sent: true, username: this.username };
      this.chatService.sendMessage(message).subscribe(response => {
        this.messages.push(message, response);
        this.newMessage = '';
      });
    }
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
  }
}
