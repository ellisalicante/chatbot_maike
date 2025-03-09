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
  IonImg,
  IonSpinner
} from '@ionic/angular/standalone';
import { MenuController } from '@ionic/angular';
import { ChatContentComponent } from '../../components/chat-content/chat-content.component';
import { EssayInputComponent } from '../../components/essay-input/essay-input.component';
import { ChatService } from 'src/app/services/chat.service';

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
    IonSpinner,
    ChatContentComponent,
    EssayInputComponent
  ],
  providers: [MenuController]
})
export class ChatPage implements OnInit {
  // Initially, the menu is collapsed and essay input is shown until messages exist.
  menuCollapsed = true;
  isDesktop: boolean = window.innerWidth >= 769;
  showChat: boolean = false;
  essayTitle: string | undefined;
  messages: any[] = [];
  isLoading: boolean = true;

  constructor(
    private menuController: MenuController,
    private chatService: ChatService
  ) {}

  ngOnInit(): void {
    const username = localStorage.getItem('username') || 'Anonymous';
    // Subscribe to chat messages
    this.chatService.getMessages(username).subscribe((msgs) => {
      this.messages = msgs;
      this.isLoading = false;
      if (this.messages && this.messages.length > 0) {
        this.showChat = true;
        // For desktop, open the menu when chat is visible
        if (this.isDesktop) {
          this.menuCollapsed = false;
          this.menuController.open('main-menu');
        }
      }
    });
  }

  @HostListener('window:resize')
  onResize(): void {
    this.isDesktop = window.innerWidth >= 769;
  }

  // Toggle the side menu open/close
  toggleMenu(): void {
    this.menuCollapsed = !this.menuCollapsed;
    if (this.menuCollapsed) {
      this.menuController.close('main-menu');
    } else {
      this.menuController.open('main-menu');
    }
  }

  // Close menu after selecting an option
  selectOption(option: string): void {
    console.log('Selected option:', option);
    this.menuController.close('main-menu');
  }

  // Called when the EssayInputComponent submits an essay.
  onEssaySubmit(essayData: { title: string, content: string }): void {
    console.log('Essay submitted:', essayData);
    this.essayTitle = essayData.title;
    const username = localStorage.getItem('username') || 'Anonymous';
    const essayMessage = `Essay Title: ${essayData.title}\nEssay Content: ${essayData.content}`;
    const message = {
      text: essayMessage,
      sent: true,
      username: username,
      expanded: false
    };
    // Send the essay as a message
    this.chatService.sendMessage(message).subscribe(response => {
      console.log('Essay message sent:', response);
      this.messages.push(message, response);
    });
    this.showChat = true;
    // For desktop, open the side menu automatically
    if (this.isDesktop) {
      this.menuCollapsed = false;
      this.menuController.open('main-menu');
    }
  }
}
