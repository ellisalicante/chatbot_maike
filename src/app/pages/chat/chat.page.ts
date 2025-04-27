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
  IonSegment,
  IonSegmentButton,
  IonSpinner,
  IonSplitPane,
  IonTabBar,
  IonTabButton,
  IonTabs,
  IonTitle,
  IonToolbar
} from '@ionic/angular/standalone';
import { getAuth } from 'firebase/auth';
import { AuthService } from 'src/app/services/auth.service';
import { ChatService } from 'src/app/services/chat.service';
import { FirestoreService } from 'src/app/services/firestore.service';
import { ChatContentComponent } from '../../components/chat-content/chat-content.component';
import { EssayAnalysisComponent } from '../../components/essay-analysis/essay-analysis.component';
import { EssayEditorComponent } from '../../components/essay-editor/essay-editor.component';
import { EssayInputComponent } from '../../components/essay-input/essay-input.component';
import { EssayArgument } from '../../interfaces/essay-argument.interface';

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
  // Component state variables
  menuCollapsed = true;
  isDesktop: boolean = window.innerWidth >= 769;
  showChat = false;
  essayTitle?: string = 'Default title';
  messages: any[] = [];
  essayVersions: any[] = [];
  isLoading = true;
  selectedTab = 'chat';
  profilePicture = 'assets/avatar.png';
  uid = '';
  isPopoverOpen = false;
  popoverEvent: any;
  newMessage?: string = '';
  selectedEssaySegment = 'analysis';
  submittedEssay = ''; // Holds the submitted essay content

  constructor(
    private menuController: MenuController,
    private chatService: ChatService,
    private authService: AuthService,
    private firestoreService: FirestoreService,
    private router: Router
  ) {}

  ngOnInit(): void {
    // Retrieve username or default to 'Anonymous'
    const username = localStorage.getItem('username') || 'Anonymous';

    // Subscribe to chat messages for this user
    this.chatService.getMessages(username).subscribe((msgs) => {
      this.messages = msgs;
      this.isLoading = false;

      // Show chat and open menu on desktop if messages exist
      if (this.messages.length > 0) {
        this.showChat = true;
        if (this.isDesktop) {
          this.menuCollapsed = false;
          this.menuController.open('main-menu');
        }
      }
    });
  }

  ngAfterViewInit(): void {
    // Get current authenticated user and set UID and profile picture
    const auth = getAuth();
    if (auth.currentUser) {
      this.uid = auth.currentUser.uid;
      this.profilePicture = auth.currentUser.photoURL || 'assets/avatar.png';
      if (auth.currentUser.photoURL) {
        localStorage.setItem('profilePicture', auth.currentUser.photoURL);
      }
    }
  }

  @HostListener('window:resize')
  onResize(): void {
    // Update desktop flag on window resize
    this.isDesktop = window.innerWidth >= 769;
  }

  // Toggle the side menu open or closed
  toggleMenu(): void {
    this.menuCollapsed = !this.menuCollapsed;
    if (this.menuCollapsed) {
      this.menuController.close('main-menu');
    } else {
      this.menuController.open('main-menu');
    }
  }

  // Handle selection of a menu option
  selectOption(option: string): void {
    console.log('Selected option:', option);
    this.menuController.close('main-menu');
  }

  // Send a chat message from the child component
  sendMessageFromChild(messageText: string): void {
    if (!messageText) return;
    const username = localStorage.getItem('username') || 'Anonymous';
    const message = { text: messageText, sent: true, username };

    // Send message via API
    this.chatService.sendMessage(message).subscribe(
      (response) => {
        console.log('Message sent via API:', response);

        // Add both sent and received messages to the list
        this.messages.push(message, response);

        // Save message to Firestore if user is authenticated
        if (this.uid) {
          const path = `users/${this.uid}/conversations/default/messages`;
          this.firestoreService.addDocument(path, message)
            .then(() => console.log('Message saved in Firestore'))
            .catch((error) => console.error('Error saving message in Firestore:', error));
        }

        // Show chat and open menu on desktop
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

  // Handle essay submission from the EssayInput component
  onEssaySubmit(essayData: { title: string; content: string }): void {
    console.log('Essay submitted:', essayData);
    this.essayTitle = essayData.title;
    this.submittedEssay = essayData.content;

    // Show chat area and open menu on desktop
    this.showChat = true;
    if (this.isDesktop) {
      this.menuCollapsed = false;
      this.menuController.open('main-menu');
    }
  }

  // Reset chat state to start a new conversation
  newChat(): void {
    this.showChat = false;
    this.messages = [];
    this.essayVersions = [];
    // Optionally reset essay data:
    // this.submittedEssay = '';
    // this.essayTitle = '';
  }

  // Open the profile popover
  presentPopover(event: any): void {
    this.popoverEvent = event;
    this.isPopoverOpen = true;
  }

  // Sign out the user and navigate to login page
  logout(): void {
    this.authService.signOut()
      .then(() => {
        localStorage.removeItem('username');
        localStorage.removeItem('profilePicture');
        this.router.navigate(['/login']);
      })
      .catch((error) => {
        console.error('Logout error:', error);
      });
  }

  mockedArguments: EssayArgument[] = [
    {
      "id": "1a2b3c4d-0000-0000-0000-000000000001",
      "essayId": "essay-1234",
      "content": "In today’s digital age, a strong thesis statement is crucial to guide the reader.",
      "argumentType": "lead",
      "quality": "effective",
      "order": 1
    },
    {
      "id": "1a2b3c4d-0000-0000-0000-000000000002",
      "essayId": "essay-1234",
      "content": "The author takes the position that technology enhances human communication.",
      "argumentType": "position",
      "quality": "adequate",
      "order": 2
    },
    {
      "id": "1a2b3c4d-0000-0000-0000-000000000003",
      "essayId": "essay-1234",
      "content": "Research shows social media platforms foster global connections.",
      "argumentType": "claim",
      "quality": "ineffective",
      "order": 3
    },
    {
      "id": "1a2b3c4d-0000-0000-0000-000000000004",
      "essayId": "essay-1234",
      "content": "However, critics argue that online interactions are superficial.",
      "argumentType": "counterclaim",
      "quality": "effective",
      "order": 4
    },
    {
      "id": "1a2b3c4d-0000-0000-0000-000000000005",
      "essayId": "essay-1234",
      "content": "Yet this criticism overlooks meaningful communities formed around niche interests.",
      "argumentType": "rebuttal",
      "quality": "adequate",
      "order": 5
    },
    {
      "id": "1a2b3c4d-0000-0000-0000-000000000006",
      "essayId": "essay-1234",
      "content": "A 2021 survey found 82% of users report deeper engagement than before.",
      "argumentType": "evidence",
      "quality": "effective",
      "order": 6
    },
    {
      "id": "1a2b3c4d-0000-0000-0000-000000000007",
      "essayId": "essay-1234",
      "content": "In conclusion, digital platforms significantly strengthen human bonds.",
      "argumentType": "concluding-statement",
      "quality": "adequate",
      "order": 7
    }
  ]  
}
