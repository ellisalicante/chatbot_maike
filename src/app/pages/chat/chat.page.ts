import { CommonModule } from '@angular/common';
import { Component, OnInit, HostListener, AfterViewInit } from '@angular/core';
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
  IonLabel,
  IonPopover
} from '@ionic/angular/standalone';
import { Router } from '@angular/router';
import { MenuController } from '@ionic/angular';
import { ChatContentComponent } from '../../components/chat-content/chat-content.component';
import { EssayInputComponent } from '../../components/essay-input/essay-input.component';
import { EssayVersionsComponent } from '../../components/essay-versions/essay-versions.component';
import { ChatService } from 'src/app/services/chat.service';
import { AuthService } from 'src/app/services/auth.service';
import { getAuth } from 'firebase/auth';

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
    IonPopover,
    ChatContentComponent,
    EssayInputComponent,
    EssayVersionsComponent
  ],
  providers: [MenuController]
})
export class ChatPage implements OnInit, AfterViewInit {
  // Side menu state
  menuCollapsed = true;
  // Desktop flag based on window width
  isDesktop: boolean = window.innerWidth >= 769;
  // Show chat if messages exist
  showChat: boolean = false;
  // Essay title shown in header
  essayTitle?: string;
  // Chat messages array
  messages: any[] = [];
  // Essay versions array
  essayVersions: any[] = [];
  // Loading flag
  isLoading: boolean = true;
  // Selected mobile tab: 'chat' or 'versions'
  selectedTab: string = 'chat';
  // Toggle for essay versions panel (desktop)
  showEssayVersions: boolean = false;
  // Profile picture (default or from authenticated Google account)
  profilePicture: string = 'assets/avatar.png';
  // Properties for IonPopover
  isPopoverOpen: boolean = false;
  popoverEvent: any;

  constructor(
    private menuController: MenuController,
    private chatService: ChatService,
    private authService: AuthService,
    private router: Router
  ) {}

  ngOnInit(): void {
    const username = localStorage.getItem('username') || 'Anonymous';
    // Subscribe to chat messages
    this.chatService.getMessages(username).subscribe((msgs) => {
      this.messages = msgs;
      this.isLoading = false;
      if (this.messages.length > 0) {
        this.showChat = true;
        // On desktop, open the side menu if chat exists
        if (this.isDesktop) {
          this.menuCollapsed = false;
          this.menuController.open('main-menu');
        }
      }
    });
  }

  ngAfterViewInit(): void {
    const auth = getAuth();
    // If the current user has a photoURL from Google, use it
    if (auth.currentUser && auth.currentUser.photoURL) {
      this.profilePicture = auth.currentUser.photoURL;
      localStorage.setItem('profilePicture', auth.currentUser.photoURL);
    } else {
      this.profilePicture = 'assets/avatar.png';
    }
  }

  // Update isDesktop flag on window resize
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

  // Close the menu after selecting an option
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
      expanded: false,
    };
    // Send essay as a message
    this.chatService.sendMessage(message).subscribe((response) => {
      console.log('Essay message sent:', response);
      this.messages.push(message, response);
    });
    this.showChat = true;
    // On desktop, open the menu after submission
    if (this.isDesktop) {
      this.menuCollapsed = false;
      this.menuController.open('main-menu');
    }
  }

  // Toggle essay versions panel (desktop)
  toggleEssayVersions(): void {
    this.showEssayVersions = !this.showEssayVersions;
  }

  // Reset state for a new chat
  newChat(): void {
    this.showEssayVersions = false;
    this.showChat = false;
    this.messages = [];
    this.essayVersions = [];
  }

  // Open popover when profile image is clicked
  presentPopover(ev: any): void {
    this.popoverEvent = ev;
    this.isPopoverOpen = true;
  }

  // Logout and navigate to login page
  logout(): void {
    this.authService.signOut().then(() => {
      localStorage.removeItem('username');
      localStorage.removeItem('profilePicture');
      this.router.navigate(['/login']);
    }).catch(error => {
      console.error('Logout error:', error);
    });
  }
}
