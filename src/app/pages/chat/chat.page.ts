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
import { doc, getDoc, serverTimestamp, Timestamp } from 'firebase/firestore';

import { UserProfile } from 'src/app/interfaces/user-profile.interface';
import { ChatMessage } from 'src/app/interfaces/chat-message.interface';
import { EssayVersion } from 'src/app/interfaces/essay-version.interface';
import { Essay } from 'src/app/interfaces/essay.interface';
import { EssayArgument } from '../../interfaces/essay-argument.interface';

import { AuthService } from 'src/app/services/auth.service';
import { ChatService } from 'src/app/services/chat.service';
import { FirestoreService } from 'src/app/services/firestore.service';
import { db } from 'src/main'; // Firestore instance

import { ChatContentComponent } from '../../components/chat-content/chat-content.component';
import { EssayAnalysisComponent } from '../../components/essay-analysis/essay-analysis.component';
import { EssayEditorComponent } from '../../components/essay-editor/essay-editor.component';
import { EssayInputComponent } from '../../components/essay-input/essay-input.component';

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
  // Layout & UI
  menuCollapsed = true;
  isDesktop = window.innerWidth >= 769;
  showChat = false;
  isLoading = true;
  selectedTab: 'chat' | 'editor' = 'chat';
  selectedEssaySegment: 'analysis' | 'editor' = 'analysis';

  // Auth & profile
  uid = '';
  userProfile: UserProfile | null = null;

  // Essays & chat state
  currentEssayId: string | null = null;
  currentVersionId: string | null = null;
  essayTitle = 'New essay';
  submittedEssay = '';
  messages: ChatMessage[] = [];
  essayVersions: EssayVersion[] = [];
  userEssays: Essay[] = [];

  // Popover state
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
        this.openMenuIfDesktop();
      }
    });
  }

  ngAfterViewInit(): void {
    // Once auth is ready, grab profile + essays
    const auth = getAuth();
    if (auth.currentUser) {
      this.uid = auth.currentUser.uid;
      this.loadUserProfile();
      this.loadUserEssays();
    }
  }

  @HostListener('window:resize')
  onResize(): void {
    this.isDesktop = window.innerWidth >= 769;
    this.openMenuIfDesktop();
  }

  /** Opens side‐menu on desktop if user has essays */
  private openMenuIfDesktop(): void {
    if (this.isDesktop && this.userEssays.length > 0) {
      this.menuCollapsed = false;
      this.menuController.open('main-menu');
    }
  }

  /** Load the authenticated user’s profile document */
  private async loadUserProfile(): Promise<void> {
    if (!this.uid) return;
    const ref = doc(db, 'users', this.uid);
    const snap = await getDoc(ref);
    if (!snap.exists()) return;

    const data = snap.data() as Omit<UserProfile, 'id'>;
    this.userProfile = { id: snap.id, ...data };
  }

  /** Fetch all essays authored by the current user, sorted by lastModified desc */
  private async loadUserEssays(): Promise<void> {
    if (!this.uid) return;
    const essays = await this.firestoreService.getUserEssays(this.uid);
    this.userEssays = essays
      .map(e => ({
        id: e.id,
        title: e.title,
        versionsCount: e.versionsCount,
        lastModified: e.lastModified
      }))
      .sort((a, b) => (b.lastModified.toMillis() - a.lastModified.toMillis()));
    this.openMenuIfDesktop();
  }

  /** Toggle side‐menu open/closed */
  toggleMenu(): void {
    this.menuCollapsed = !this.menuCollapsed;
    this.menuController.toggle('main-menu');
  }

  /** Switch to a particular essay from the list */
  async selectEssay(essay: Essay): Promise<void> {
    this.currentEssayId = essay.id;
    this.essayTitle = essay.title;
    await this.loadVersions();
    const last = this.essayVersions[this.essayVersions.length - 1];
    this.submittedEssay = last?.content ?? '';
    this.currentVersionId = last?.id ?? null;
    this.showChat = true;
    this.openMenuIfDesktop();
  }

  /** Load all versions for the currently selected essay */
  private async loadVersions(): Promise<void> {
    if (!this.uid || !this.currentEssayId) return;
    this.essayVersions = await this.firestoreService.getEssayVersions(this.uid, this.currentEssayId);
  }

  /** Send a chat message and persist the student’s part */
  onSendChatMessage(text: string): void {
    if (!text) return;
    const outgoing: ChatMessage = {
      id: '',
      sender: 'student',
      text,
      timestamp: serverTimestamp() as any
    };
    this.chatService.sendMessage(outgoing).subscribe(
      resp => {
        this.messages.push(outgoing, resp);
        if (this.uid && this.currentEssayId && this.currentVersionId) {
          this.firestoreService
            .addMessage(this.uid, this.currentEssayId, this.currentVersionId, resp as ChatMessage)
            .catch(console.error);
        }
        this.showChat = true;
        this.openMenuIfDesktop();
      },
      console.error
    );
  }

  /** Create a new essay or append a new version */
  async onEssaySubmit(content: string): Promise<void> {
    this.submittedEssay = content;
    const ts = serverTimestamp();
    if (!this.uid) return;
    try {
      if (!this.currentEssayId) {
        // First essay creation
        const ref = await this.firestoreService.addEssay(this.uid, {
          title: this.essayTitle,
          versionsCount: 1,
          lastModified: ts as Timestamp
        });
        this.currentEssayId = ref.id;
        await this.loadUserEssays();
        const vref = await this.firestoreService.addVersion(
          this.uid,
          this.currentEssayId,
          { versionNo: 0, createdAt: ts as any, content }
        );
        this.currentVersionId = vref.id;
      } else {
        // Subsequent version
        const next = this.essayVersions.length;
        const vref = await this.firestoreService.addVersion(
          this.uid,
          this.currentEssayId,
          { versionNo: next, createdAt: ts as any, content }
        );
        this.currentVersionId = vref.id;
        // bump lastModified on essay doc
        await this.firestoreService.updateEssay(this.uid, this.currentEssayId, {
          versionsCount: next + 1,
          lastModified: ts as Timestamp
        });
      }
      await this.loadVersions();
      this.showChat = true;
      this.openMenuIfDesktop();
    } catch (e) {
      console.error('Error saving essay/version:', e);
    }
  }

  /** Handler for the very first essay submission */
  async onCreateEssay(data: { title: string; content: string }): Promise<void> {
    this.essayTitle = data.title;
    await this.onEssaySubmit(data.content);
  }

  /** Handler for adding a version from the editor */
  async onAddVersion(content: string): Promise<void> {
    await this.onEssaySubmit(content);
  }

  /** Reset everything for a brand-new chat session */
  newChat(): void {
    this.showChat = false;
    this.messages = [];
    this.essayVersions = [];
    this.submittedEssay = '';
    this.currentEssayId = null;
    this.currentVersionId = null;
  }

  /** Show the profile popover */
  presentPopover(event: any): void {
    this.popoverEvent = event;
    this.isPopoverOpen = true;
  }

  /** Log out the current user */
  logout(): void {
    this.authService.signOut()
      .then(() => {
        localStorage.clear();
        this.router.navigate(['/login']);
      })
      .catch(console.error);
  }

  /** Mocked arguments passed to the analysis component */
  mockedArguments: EssayArgument[] = [
    {
      id: '1a2b3c4d-0000-0000-0000-000000000001',
      essayId: 'essay-1234',
      content: 'In today’s digital age, a strong thesis statement is crucial to guide the reader.',
      argumentType: 'lead',
      quality: 'effective',
      order: 1
    },
    {
      id: '1a2b3c4d-0000-0000-0000-000000000002',
      essayId: 'essay-1234',
      content: 'The author takes the position that technology enhances human communication.',
      argumentType: 'position',
      quality: 'adequate',
      order: 2
    },
    {
      id: '1a2b3c4d-0000-0000-0000-000000000003',
      essayId: 'essay-1234',
      content: 'Research shows social media platforms foster global connections.',
      argumentType: 'claim',
      quality: 'ineffective',
      order: 3
    },
    {
      id: '1a2b3c4d-0000-0000-0000-000000000004',
      essayId: 'essay-1234',
      content: 'However, critics argue that online interactions are superficial.',
      argumentType: 'counterclaim',
      quality: 'effective',
      order: 4
    },
    {
      id: '1a2b3c4d-0000-0000-0000-000000000005',
      essayId: 'essay-1234',
      content: 'Yet this criticism overlooks meaningful communities formed around niche interests.',
      argumentType: 'rebuttal',
      quality: 'adequate',
      order: 5
    },
    {
      id: '1a2b3c4d-0000-0000-0000-000000000006',
      essayId: 'essay-1234',
      content:
        'A 2021 survey found 82% of users report deeper engagement than before.',
      argumentType: 'evidence',
      quality: 'effective',
      order: 6,
    },
    {
      id: '1a2b3c4d-0000-0000-0000-000000000007',
      essayId: 'essay-1234',
      content: 'In conclusion, digital platforms significantly strengthen human bonds.',
      argumentType: 'concluding-statement',
      quality: 'adequate',
      order: 7
    }
  ];
}