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
import { serverTimestamp } from 'firebase/firestore';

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
  // Layout & UI state
  menuCollapsed = true;
  isDesktop = window.innerWidth >= 769;
  showChat = false;
  isLoading = true;
  selectedTab: 'chat' | 'editor' = 'chat';
  selectedEssaySegment: 'analysis' | 'editor' = 'analysis';

  // User & essay state
  uid = '';
  profilePicture = 'assets/avatar.png';
  currentEssayId: string | null = null;
  currentVersionId: string | null = null;

  // Data
  essayTitle = 'New essay';
  submittedEssay = '';
  messages: any[] = [];
  essayVersions: { id: string; versionNo: number; content: string; createdAt: any }[] = [];

  // List of essays for side-menu
  userEssays: { id: string; title: string }[] = [];

  popoverEvent: any;
  isPopoverOpen = false;

  constructor(
    private menuController: MenuController,
    private chatService: ChatService,
    private authService: AuthService,
    private firestoreService: FirestoreService,
    private router: Router
  ) {}

  ngOnInit(): void {
    // Load chat messages
    const username = localStorage.getItem('username') || 'Anonymous';
    this.chatService.getMessages(username).subscribe(msgs => {
      this.messages = msgs;
      this.isLoading = false;
      if (msgs.length) {
        this.showChat = true;
        if (this.isDesktop) {
          this.menuCollapsed = false;
          this.menuController.open('main-menu');
        }
      }
    });
  }

  ngAfterViewInit(): void {
    // Initialize Firebase Auth user and then load their essays
    const auth = getAuth();
    if (auth.currentUser) {
      this.uid = auth.currentUser.uid;
      this.profilePicture = auth.currentUser.photoURL ?? this.profilePicture;
      if (auth.currentUser.photoURL) {
        localStorage.setItem('profilePicture', auth.currentUser.photoURL);
      }
      this.loadUserEssays();
    }
  }

  @HostListener('window:resize')
  onResize(): void {
    this.isDesktop = window.innerWidth >= 769;
  }

  /** Load all essays belonging to the current user */
  private async loadUserEssays(): Promise<void> {
    if (!this.uid) return;
    const essays = await this.firestoreService.getUserEssays(this.uid);
    this.userEssays = essays.map(e => ({ id: e.id, title: e.title }));
  }

  /** Load all versions for the selected essay */
  private async loadVersions(): Promise<void> {
    if (!this.uid || !this.currentEssayId) return;
    const versions = await this.firestoreService.getEssayVersions(this.uid, this.currentEssayId);
    this.essayVersions = versions.map(v => ({
      id: v.id,
      versionNo: v.versionNo,
      content: v.content,
      createdAt: v.createdAt
    }));
  }

  /** Toggle the side menu */
  toggleMenu(): void {
    this.menuCollapsed = !this.menuCollapsed;
    this.menuController.toggle('main-menu');
  }

  /** Select an essay from the side menu */
  async selectEssay(essay: { id: string; title: string }) {
    this.currentEssayId = essay.id;
    this.essayTitle = essay.title;
    await this.loadVersions();
    const last = this.essayVersions[this.essayVersions.length - 1];
    this.submittedEssay = last?.content ?? '';
    this.currentVersionId = last?.id ?? null;
    this.showChat = true;
    if (this.isDesktop) {
      this.menuCollapsed = false;
      this.menuController.open('main-menu');
    }
  }

  /** Send a chat message via API and persist to Firestore */
  onSendChatMessage(messageText: string): void {
    if (!messageText) return;
    const outgoing = {
      text: messageText,
      sent: true,
      username: localStorage.getItem('username') || 'Anonymous'
    };
    this.chatService.sendMessage(outgoing).subscribe(
      response => {
        this.messages.push(outgoing, response);
        if (this.uid && this.currentEssayId && this.currentVersionId) {
          this.firestoreService
            .addMessage(this.uid, this.currentEssayId, this.currentVersionId, {
              sender: 'student',
              text: outgoing.text,
              timestamp: serverTimestamp()
            })
            .catch(err => console.error('Firestore.addMessage error:', err));
        }
        this.showChat = true;
        if (this.isDesktop) this.menuController.open('main-menu');
      },
      error => console.error('ChatService.sendMessage error:', error)
    );
  }

  /**
   * Create essay + initial version or append a new version.
   * Called by both the input and editor components.
   */
  async onEssaySubmit(content: string): Promise<void> {
    this.submittedEssay = content;
    const ts = serverTimestamp();
    if (!this.uid) return;

    try {
      if (!this.currentEssayId) {
        // First submission: create essay doc
        const essayRef = await this.firestoreService.addEssay(this.uid, {
          title: this.essayTitle,
          versionsCount: 1
        });
        this.currentEssayId = essayRef.id;
        await this.loadUserEssays();

        // Create version #0
        const versionRef = await this.firestoreService.addVersion(
          this.uid,
          this.currentEssayId,
          { versionNo: 0, createdAt: ts, content }
        );
        this.currentVersionId = versionRef.id;
      } else {
        // Append subsequent version
        const nextVersion = this.essayVersions.length;
        const versionRef = await this.firestoreService.addVersion(
          this.uid,
          this.currentEssayId,
          { versionNo: nextVersion, createdAt: ts, content }
        );
        this.currentVersionId = versionRef.id;
        await this.firestoreService.updateEssay(this.uid, this.currentEssayId, {
          versionsCount: nextVersion + 1
        });
      }

      await this.loadVersions();
      this.showChat = true;
      if (this.isDesktop) this.menuController.open('main-menu');
    } catch (err) {
      console.error('Error saving essay/version:', err);
    }
  }

  /** Shortcut for the initial create from the input component */
  async onCreateEssay(data: { title: string; content: string }) {
    this.essayTitle = data.title;
    await this.onEssaySubmit(data.content);
  }

  /** Add a subsequent version from the editor component */
  async onAddVersion(content: string): Promise<void> {
    await this.onEssaySubmit(content);
  }

  newChat(): void {
    this.showChat = false;
    this.messages = [];
    this.essayVersions = [];
    this.submittedEssay = '';
    this.currentEssayId = null;
    this.currentVersionId = null;
  }

  presentPopover(event: any): void {
    this.popoverEvent = event;
    this.isPopoverOpen = true;
  }

  logout(): void {
    this.authService.signOut()
      .then(() => {
        localStorage.clear();
        this.router.navigate(['/login']);
      })
      .catch(err => console.error('Logout error:', err));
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
