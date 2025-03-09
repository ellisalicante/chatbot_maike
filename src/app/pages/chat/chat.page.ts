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
  IonSpinner,
  IonTabs,
  IonTabBar,
  IonTabButton,
  IonLabel
} from '@ionic/angular/standalone';
import { MenuController } from '@ionic/angular';
import { ChatContentComponent } from '../../components/chat-content/chat-content.component';
import { EssayInputComponent } from '../../components/essay-input/essay-input.component';
import { EssayVersionsComponent } from '../../components/essay-versions/essay-versions.component';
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
    IonTabs,
    IonTabBar,
    IonTabButton,
    IonLabel,
    ChatContentComponent,
    EssayInputComponent,
    EssayVersionsComponent
  ],
  providers: [MenuController]
})
export class ChatPage implements OnInit {
  // Controls the side menu state
  menuCollapsed = true;
  // Detect if device is desktop based on window width
  isDesktop: boolean = window.innerWidth >= 769;
  // Flag to show chat if messages exist
  showChat: boolean = false;
  // Essay title to display in header
  essayTitle?: string;
  // Array of chat messages
  messages: any[] = [];
  // Array of essay versions
  essayVersions: any[] = [];
  // Loading flag
  isLoading: boolean = true;
  // Selected tab for mobile view ('chat' or 'versions')
  selectedTab: string = 'chat';
  // Toggle for showing essay versions panel on desktop
  showEssayVersions: boolean = false;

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
      if (this.messages.length > 0) {
        this.showChat = true;
        // Open side menu automatically on desktop if chat exists
        if (this.isDesktop) {
          this.menuCollapsed = false;
          this.menuController.open('main-menu');
        }
      }
    });
  }

  // Update isDesktop flag on window resize
  @HostListener('window:resize')
  onResize(): void {
    this.isDesktop = window.innerWidth >= 769;
  }

  // Toggle side menu open/close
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

  // Handle essay submission
  onEssaySubmit(essayData: { title: string; content: string }): void {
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
    // Send essay as a message
    this.chatService.sendMessage(message).subscribe((response) => {
      console.log('Essay message sent:', response);
      this.messages.push(message, response);
    });
    this.showChat = true;
    // Open menu on desktop after essay submission
    if (this.isDesktop) {
      this.menuCollapsed = false;
      this.menuController.open('main-menu');
    }
  }

  // Toggle essay versions panel on desktop
  toggleEssayVersions(): void {
    this.showEssayVersions = !this.showEssayVersions;
  }

  // Reset state to start a new chat
  newChat(): void {
    this.showEssayVersions = false;
    this.showChat = false;
    this.messages = [];
    this.essayVersions = [];
  }
}
