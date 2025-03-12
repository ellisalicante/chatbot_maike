import { CommonModule } from '@angular/common';
import { Component, OnInit, HostListener, AfterViewInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import {
  IonApp,
  IonButton,
  IonButtons,
  IonContent,
  IonHeader,
  IonToolbar,
  IonTitle,
  IonItem,
  IonList,
  IonMenu,
  IonSplitPane,
  IonIcon,
  IonMenuToggle,
  IonImg,
  IonSpinner,
  IonTabs,
  IonTabBar,
  IonTabButton,
  IonLabel,
  IonPopover,
  IonTextarea
} from '@ionic/angular/standalone';
import { Router } from '@angular/router';
import { MenuController } from '@ionic/angular';
import { ChatContentComponent } from '../../components/chat-content/chat-content.component';
import { EssayInputComponent } from '../../components/essay-input/essay-input.component';
import { EssayVersionsComponent } from '../../components/essay-versions/essay-versions.component';
import { ChatService } from 'src/app/services/chat.service';
import { AuthService } from 'src/app/services/auth.service';
import { FirestoreService } from 'src/app/services/firestore.service';
import { getAuth } from 'firebase/auth';

@Component({
  selector: 'app-chat',
  templateUrl: 'chat.page.html',
  styleUrls: ['chat.page.scss'],
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    IonApp,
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
    IonImg,
    IonIcon,
    IonMenuToggle,
    IonSpinner,
    IonTabs,
    IonTabBar,
    IonTabButton,
    IonLabel,
    IonPopover,
    IonTextarea,
    ChatContentComponent,
    EssayInputComponent,
    EssayVersionsComponent
  ],
  providers: [MenuController]
})
export class ChatPage implements OnInit, AfterViewInit {
  // State variables for layout and data
  menuCollapsed = true; // Indicates if the side menu is collapsed
  isDesktop: boolean = window.innerWidth >= 769; // True for desktop view based on window width
  showChat: boolean = false; // True if chat messages exist
  essayTitle?: string; // Essay title displayed in header
  messages: any[] = []; // Array of messages from API
  essayVersions: any[] = []; // Array of essay versions (history)
  isLoading: boolean = true; // Loading flag while data is fetched
  selectedTab: string = 'chat'; // Selected tab for mobile view ('chat' or 'versions')
  showEssayVersions: boolean = false; // Toggle for showing essay versions panel (desktop)
  profilePicture: string = 'assets/avatar.png'; // Profile image (default or from Google)
  uid: string = ''; // Current user's UID
  isPopoverOpen: boolean = false; // Controls profile popover visibility
  popoverEvent: any; // Stores the event for the popover
  newMessage: string | undefined = ''; // New message input value

  constructor(
    private menuController: MenuController,
    private chatService: ChatService,
    private authService: AuthService,
    private firestoreService: FirestoreService,
    private router: Router
  ) {}

  ngOnInit(): void {
    // Retrieve username from localStorage and fetch messages from API
    const username = localStorage.getItem('username') || 'Anonymous';
    this.chatService.getMessages(username).subscribe((msgs) => {
      this.messages = msgs;
      this.isLoading = false;
      if (this.messages.length > 0) {
        this.showChat = true;
        // For desktop, auto-open side menu if messages exist
        if (this.isDesktop) {
          this.menuCollapsed = false;
          this.menuController.open('main-menu');
        }
      }
    });
  }

  ngAfterViewInit(): void {
    // Get authenticated user's UID and profile picture
    const auth = getAuth();
    if (auth.currentUser) {
      this.uid = auth.currentUser.uid;
      this.profilePicture = auth.currentUser.photoURL ? auth.currentUser.photoURL : 'assets/avatar.png';
      if (auth.currentUser.photoURL) {
        localStorage.setItem('profilePicture', auth.currentUser.photoURL);
      }
    } else {
      this.profilePicture = 'assets/avatar.png';
    }
  }

  @HostListener('window:resize')
  onResize(): void {
    // Update desktop flag on window resize
    this.isDesktop = window.innerWidth >= 769;
  }

  toggleMenu(): void {
    // Toggle side menu open/close
    this.menuCollapsed = !this.menuCollapsed;
    if (this.menuCollapsed) {
      this.menuController.close('main-menu');
    } else {
      this.menuController.open('main-menu');
    }
  }

  selectOption(option: string): void {
    // Log selected option and close side menu
    console.log('Selected option:', option);
    this.menuController.close('main-menu');
  }

  /**
   * Send a new chat message.
   * Sends the message via the API and saves it in Firestore.
   */
  sendMessage(): void {
    const text = this.newMessage?.trim();
    if (!text) return;
    const username = localStorage.getItem('username') || 'Anonymous';
    const message = { text, sent: true, username, expanded: false };

    // Send message via API
    this.chatService.sendMessage(message).subscribe(
      (response) => {
        console.log('Message sent via API:', response);
        // Add both user message and API response to messages array
        this.messages.push(message, response);
        // Save message in Firestore if UID is available
        if (this.uid) {
          const collectionPath = `users/${this.uid}/conversations/default/messages`;
          this.firestoreService.addDocument(collectionPath, message)
            .then(() => console.log('Message saved in Firestore'))
            .catch((error) => console.error('Error saving message in Firestore:', error));
        }
        this.newMessage = '';
      },
      (error) => {
        console.error('Error sending message via API:', error);
      }
    );
  }

  /**
   * Handle essay submission.
   * Sends the essay message via the API and saves it in Firestore.
   */
  onEssaySubmit(essayData: { title: string; content: string }): void {
    console.log('Essay submitted:', essayData);
    this.essayTitle = essayData.title;
    const username = localStorage.getItem('username') || 'Anonymous';
    const essayMessage = `Essay Title: ${essayData.title}\nEssay Content: ${essayData.content}`;
    const message = { text: essayMessage, sent: true, username, expanded: false };

    // Send essay message via API
    this.chatService.sendMessage(message).subscribe(
      (response) => {
        console.log('Essay message sent via API:', response);
        this.messages.push(message, response);
        if (this.uid) {
          const collectionPath = `users/${this.uid}/conversations/default/messages`;
          this.firestoreService.addDocument(collectionPath, message)
            .then(() => console.log('Essay message saved in Firestore'))
            .catch((error) => console.error('Error saving essay message in Firestore:', error));
        }
      },
      (error) => {
        console.error('Error sending essay message via API:', error);
      }
    );
    this.showChat = true;
    if (this.isDesktop) {
      this.menuCollapsed = false;
      this.menuController.open('main-menu');
    }
  }

  toggleEssayVersions(): void {
    // Toggle essay versions panel visibility
    this.showEssayVersions = !this.showEssayVersions;
  }

  newChat(): void {
    // Reset chat state for a new conversation
    this.showEssayVersions = false;
    this.showChat = false;
    this.messages = [];
    this.essayVersions = [];
  }

  presentPopover(ev: any): void {
    // Show the popover with profile options
    this.popoverEvent = ev;
    this.isPopoverOpen = true;
  }

  logout(): void {
    // Log out and navigate to the login page
    this.authService.signOut().then(() => {
      localStorage.removeItem('username');
      localStorage.removeItem('profilePicture');
      this.router.navigate(['/login']);
    }).catch((error) => {
      console.error('Logout error:', error);
    });
  }

  // Placeholder: Activate voice chat
  activateVoiceChat(): void {
    console.log('Voice chat activated');
  }

  // Placeholder: Redo the essay initial
  redoEssay(): void {
    console.log('Redo essay action triggered');
  }

  onInputChange(): void {
    // Trim extra spaces from newMessage on input change
    this.newMessage = this.newMessage?.trim() || '';
  }
}
