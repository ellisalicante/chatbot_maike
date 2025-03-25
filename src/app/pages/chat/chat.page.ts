import { CommonModule } from '@angular/common';
import { AfterViewInit, Component, HostListener, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { MenuController } from '@ionic/angular';
import {
  IonApp,
  IonButton,
  IonButtons,
  IonContent,
  IonHeader,
  IonIcon,
  IonImg,
  IonItem,
  IonLabel,
  IonList,
  IonMenu,
  IonMenuToggle,
  IonPopover,
  IonSpinner,
  IonSplitPane,
  IonTabBar,
  IonTabButton,
  IonTabs,
  IonTitle,
  IonToolbar,
  IonSegment,
  IonSegmentButton
} from '@ionic/angular/standalone';
import { getAuth } from 'firebase/auth';
import { AuthService } from 'src/app/services/auth.service';
import { ChatService } from 'src/app/services/chat.service';
import { FirestoreService } from 'src/app/services/firestore.service';
import { ChatContentComponent } from '../../components/chat-content/chat-content.component';
import { EssayEditorComponent } from '../../components/essay-editor/essay-editor.component';
import { EssayInputComponent } from '../../components/essay-input/essay-input.component';
import { EssayAnalysisComponent } from '../../components/essay-analysis/essay-analysis.component';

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
    IonSegment,
    IonSegmentButton,
    ChatContentComponent,
    EssayInputComponent,
    EssayEditorComponent,
    EssayAnalysisComponent
  ],
  providers: [MenuController]
})
export class ChatPage implements OnInit, AfterViewInit {
  // State Variables
  menuCollapsed = true;
  isDesktop: boolean = window.innerWidth >= 769;
  showChat: boolean = false;
  essayTitle?: string = 'Default title';
  messages: any[] = [];
  essayVersions: any[] = [];
  isLoading: boolean = true;
  selectedTab: string = 'chat';
  profilePicture: string = 'assets/avatar.png';
  uid: string = '';
  isPopoverOpen: boolean = false;
  popoverEvent: any;
  newMessage: string | undefined = '';
  selectedEssaySegment: string = 'analysis';

  constructor(
    private menuController: MenuController,
    private chatService: ChatService,
    private authService: AuthService,
    private firestoreService: FirestoreService,
    private router: Router
  ) {}

  ngOnInit(): void {
    // Retrieve username from localStorage or default to 'Anonymous'
    const username = localStorage.getItem('username') || 'Anonymous';
    this.chatService.getMessages(username).subscribe((msgs) => {
      this.messages = msgs;
      this.isLoading = false;
      if (this.messages.length > 0) {
        this.showChat = true;
        // On desktop, open the side menu if messages exist
        if (this.isDesktop) {
          this.menuCollapsed = false;
          this.menuController.open('main-menu');
        }
      }
    });
  }

  ngAfterViewInit(): void {
    // Set authenticated user's UID and profile picture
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

  // Toggle the side menu open/close state
  toggleMenu(): void {
    this.menuCollapsed = !this.menuCollapsed;
    if (this.menuCollapsed) {
      this.menuController.close('main-menu');
    } else {
      this.menuController.open('main-menu');
    }
  }

  // Handle option selection from the side menu
  selectOption(option: string): void {
    console.log('Selected option:', option);
    this.menuController.close('main-menu');
  }

  /**
   * Sends a message from the ChatContent component.
   * Adds the message to the messages array and stores it in Firestore.
   */
  sendMessageFromChild(messageText: string): void {
    if (!messageText) return;
    const username = localStorage.getItem('username') || 'Anonymous';
    const message = { text: messageText, sent: true, username, expanded: false };

    this.chatService.sendMessage(message).subscribe(
      (response) => {
        console.log('Message sent via API:', response);
        // Push both the sent message and the server response
        this.messages.push(message, response);
        if (this.uid) {
          const collectionPath = `users/${this.uid}/conversations/default/messages`;
          this.firestoreService.addDocument(collectionPath, message)
            .then(() => console.log('Message saved in Firestore'))
            .catch((error) => console.error('Error saving message in Firestore:', error));
        }
        // Activate chat and open side menu on desktop
        this.showChat = true;
        if (this.isDesktop) {
          this.menuCollapsed = false;
          this.menuController.open('main-menu');
        }
      },
      (error) => {
        console.error('Error sending message via API:', error);
      }
    );
  }

  /**
   * Handles essay submission.
   * Constructs an essay message from title and content, then sends it.
   */
  onEssaySubmit(essayData: { title: string; content: string }): void {
    console.log('Essay submitted:', essayData);
    this.essayTitle = essayData.title;
    const username = localStorage.getItem('username') || 'Anonymous';
    const essayMessage = `Essay Title: ${essayData.title}\nEssay Content: ${essayData.content}`;
    const message = { text: essayMessage, sent: true, username, expanded: false };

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
    // Activate chat and open side menu on desktop after essay submission
    this.showChat = true;
    if (this.isDesktop) {
      this.menuCollapsed = false;
      this.menuController.open('main-menu');
    }
  }

  // Reset the chat state to start a new conversation
  newChat(): void {
    this.showChat = false;
    this.messages = [];
    this.essayVersions = [];
  }

  // Show the profile popover
  presentPopover(ev: any): void {
    this.popoverEvent = ev;
    this.isPopoverOpen = true;
  }

  // Logout the user and navigate to the login page
  logout(): void {
    this.authService.signOut().then(() => {
      localStorage.removeItem('username');
      localStorage.removeItem('profilePicture');
      this.router.navigate(['/login']);
    }).catch((error) => {
      console.error('Logout error:', error);
    });
  }
}
