import { CommonModule, Location } from '@angular/common';
import { Component, HostListener, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router } from '@angular/router';
import { AlertController, MenuController } from '@ionic/angular';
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
import { db } from 'src/main';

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
export class ChatPage implements OnInit {
  menuCollapsed = true;                   // whether side menu is collapsed
  isDesktop = window.innerWidth >= 769;   // detect desktop view
  showChat = false;                       // flag to show chat pane
  isLoading = true;                       // global loading spinner
  loadingEssay = false;                   // essay-specific loading
  selectedTab: 'chat' | 'editor' = 'chat';
  selectedEssaySegment: 'analysis' | 'editor' = 'analysis';

  uid = '';                               // current user ID
  userProfile: UserProfile | null = null; // user profile data

  currentEssayId: string | null = null;   // selected essay ID
  currentVersionId: string | null = null; // selected version ID
  essayTitle = '';               // essay title
  submittedEssay = '';                    // content of the essay
  messages: ChatMessage[] = [];           // chat messages
  essayVersions: EssayVersion[] = [];     // all versions of selected essay
  userEssays: Essay[] = [];               // list of user's essays

  popoverEvent: any;
  isPopoverOpen = false;

  constructor(
    private menuController: MenuController,
    private alertController: AlertController,
    private chatService: ChatService,
    private authService: AuthService,
    private firestoreService: FirestoreService,
    private route: ActivatedRoute,
    private router: Router,
    private location: Location
  ) {}

  async ngOnInit(): Promise<void> {
    await this.initUser();
    this.openMenuIfDesktop();
    this.isLoading = false;

    // Subscribe to generic chat only until user selects an essay version
    const username = localStorage.getItem('username') || 'Anonymous';
    this.chatService.getMessages(username).subscribe(msgs => {
      if (!this.currentVersionId) {
        this.messages = msgs.sort((a, b) =>
          (a.timestamp as any).toMillis() - (b.timestamp as any).toMillis()
        );
        this.showChat = msgs.length > 0;
        this.openMenuIfDesktop();
      }
    });

    this.route.paramMap.subscribe(params => {
      const essayId = params.get('id');
      if (essayId) {
        this.loadEssayById(essayId);
      } else {
        this.newChat();
      }
    });
  }

  @HostListener('window:resize')
  onResize(): void {
    // Update desktop detection on window resize
    this.isDesktop = window.innerWidth >= 769;
    this.openMenuIfDesktop();
  }

  /** Ensure user ID, profile, and essay list are loaded */
  private async initUser(): Promise<void> {
    if (!this.uid) {
      const auth = getAuth();
      this.uid = auth.currentUser?.uid || '';
    }
    if (!this.uid) return;
    if (!this.userProfile) await this.loadUserProfile();
    if (!this.userEssays.length) await this.loadUserEssays();
  }

  /** Open side menu automatically on desktop if essays exist */
  private openMenuIfDesktop(): void {
    if (this.isDesktop && this.userEssays.length > 0) {
      this.menuCollapsed = false;
      this.menuController.open('main-menu');
    }
  }

  /** Load user profile from Firestore */
  private async loadUserProfile(): Promise<void> {
    if (!this.uid) return;
    const ref = doc(db, 'users', this.uid);
    const snap = await getDoc(ref);
    if (!snap.exists()) return;
    this.userProfile = { id: snap.id, ...(snap.data() as Omit<UserProfile, 'id'>) };
  }

  /** Load all essays authored by the user */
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
      .sort((a, b) => b.lastModified.toMillis() - a.lastModified.toMillis());
    this.openMenuIfDesktop();
  }

  /** Toggle side menu open/closed */
  toggleMenu(): void {
    this.menuCollapsed = !this.menuCollapsed;
    this.menuController.toggle('main-menu');
  }

  /**
   * Handle essay selection:
   * - Close menu on mobile
   * - Update URL and load essay contents
   */
  async selectEssay(essay: Essay): Promise<void> {
    if (!this.isDesktop) {
      this.menuCollapsed = true;
      await this.menuController.close('main-menu');
    }
    this.location.replaceState(`/chat/${essay.id}`);
    await this.loadEssayById(essay.id);
  }

  /**
   * Load essay by ID:
   * - Ensure user data is ready
   * - Fetch versions and pick the latest
   */
  private async loadEssayById(id: string): Promise<void> {
    this.loadingEssay = true;
    try {
      await this.initUser();
      this.currentEssayId = id;
      const essay = this.userEssays.find(e => e.id === id);
      if (!essay) return;
      this.essayTitle = essay.title;
      await this.loadVersions();
      this.essayVersions.sort((a, b) => a.versionNo - b.versionNo);
      const last = this.essayVersions[this.essayVersions.length - 1];
      this.submittedEssay = last?.content ?? '';
      this.currentVersionId = last?.id ?? null;
      this.showChat = true;
      // load and sort messages for this version
      await this.loadMessages();
    } finally {
      this.loadingEssay = false;
    }
  }

  /** Fetch all versions for the current essay */
  private async loadVersions(): Promise<void> {
    if (!this.uid || !this.currentEssayId) return;
    this.essayVersions = await this.firestoreService.getEssayVersions(
      this.uid,
      this.currentEssayId
    );
  }

  /** Load messages for the current version, sorted ascending */
  private async loadMessages(): Promise<void> {
    if (!this.uid || !this.currentEssayId || !this.currentVersionId) {
      this.messages = [];
      return;
    }
    const msgs = await this.firestoreService.getVersionMessages(
      this.uid,
      this.currentEssayId,
      this.currentVersionId
    );
    this.messages = msgs.sort((a, b) => {
      const tA = typeof a.timestamp?.toMillis === 'function'
        ? (a.timestamp as any).toMillis() : 0;
      const tB = typeof b.timestamp?.toMillis === 'function'
        ? (b.timestamp as any).toMillis() : 0;
      return tA - tB;
    });
  }

  async onSendChatMessage(text: string): Promise<void> {
    if (!text || !this.uid || !this.currentEssayId || !this.currentVersionId) {
      return;
    }
    const studentMsg: ChatMessage = {
      id: '',
      sender: 'student',
      text,
      timestamp: serverTimestamp() as any
    };
    // persist student message
    await this.firestoreService.addMessage(
      this.uid,
      this.currentEssayId,
      this.currentVersionId,
      studentMsg
    );
    // reload all messages (including this one)
    await this.loadMessages();

    // get and persist bot reply
    this.chatService.sendMessage(studentMsg).subscribe(
      async (resp) => {
        const botMsg = resp as ChatMessage;
        await this.firestoreService.addMessage(
          this.uid,
          this.currentEssayId!,
          this.currentVersionId!,
          botMsg
        );
        await this.loadMessages();
      },
      console.error
    );
  }

    /**
   * Handle essay submission:
   * - Create new essay or add version
   * - Refresh menu and navigate to essay
   */
    async onEssaySubmit(content: string): Promise<void> {
      this.submittedEssay = content;
      const ts = serverTimestamp();
      if (!this.uid) return;
      try {
        if (!this.currentEssayId) {
          const ref = await this.firestoreService.addEssay(this.uid, {
            title: this.essayTitle,
            versionsCount: 1,
            lastModified: ts as Timestamp
          });
          this.currentEssayId = ref.id;
          const vref = await this.firestoreService.addVersion(
            this.uid,
            this.currentEssayId,
            { versionNo: 0, createdAt: ts as any, content }
          );
          this.currentVersionId = vref.id;
          await this.loadUserEssays();
          await this.selectEssay({
            id: ref.id,
            title: this.essayTitle,
            versionsCount: 1,
            lastModified: ts
          } as Essay);
        } else {
          const next = this.essayVersions.length;
          const vref = await this.firestoreService.addVersion(
            this.uid,
            this.currentEssayId,
            { versionNo: next, createdAt: ts as any, content }
          );
          this.currentVersionId = vref.id;
          await this.firestoreService.updateEssay(this.uid, this.currentEssayId, {
            versionsCount: next + 1,
            lastModified: ts as Timestamp
          });
          await this.loadUserEssays();
          await this.selectEssay({
            id: this.currentEssayId!,
            title: this.essayTitle,
            versionsCount: next + 1,
            lastModified: ts
          } as Essay);
        }
        await this.loadVersions();
        this.showChat = true;
      } catch (e) {
      console.error(e);
      }
    }  

  /** Create a new essay, closing menu on mobile first */
  async onCreateEssay(data: { title: string; content: string }): Promise<void> {
    this.essayTitle = data.title;
    if (!this.isDesktop) {
      this.menuCollapsed = true;
      await this.menuController.close('main-menu');
    }
    await this.onEssaySubmit(data.content);
    this.selectedEssaySegment = 'editor';
    this.selectedTab = 'editor';
  }

  /** Add a new version via editor component */
  async onAddVersion(content: string): Promise<void> {
    await this.onEssaySubmit(content);
  }

   /**
   * Show an IonAlert to confirm deletion.  If the deleted essay
   * was selected, pick the next one down (or the previous if
   * it was the last), or clear the view.
   */
  async onDeleteEssay(essay: Essay) {
    // 1) Create the alert
    const alert = await this.alertController.create({
      header: 'Delete essay',
      message: `Are you sure you want to delete “${essay.title}”? This action cannot be undone.`,
      buttons: [
        { text: 'Cancel', role: 'cancel' },
        {
          text: 'Delete',
          role: 'destructive',
          handler: async () => {
            // 2) Figure out which essay comes next
            const idx = this.userEssays.findIndex(e => e.id === essay.id);
            let nextEssay: Essay | undefined;
            if (idx !== -1) {
              if (idx < this.userEssays.length - 1) {
                nextEssay = this.userEssays[idx + 1];
              } else if (idx > 0) {
                nextEssay = this.userEssays[idx - 1];
              }
            }

            // 3) Perform deletion in Firestore
            await this.firestoreService.deleteEssay(this.uid, essay.id);

            // 4) Reload the list
            await this.loadUserEssays();

            // 5) If the deleted essay was active, switch
            if (this.currentEssayId === essay.id) {
              if (nextEssay) {
                await this.selectEssay(nextEssay);
              } else {
                this.newChat();
              }
            }
          }
        }
      ]
    });

    // 6) Present the dialog
    await alert.present();
  }

  /** Reset state for a brand new chat session */
  newChat(): void {
    if (!this.isDesktop) {
      this.menuCollapsed = true;
      this.menuController.close('main-menu');
    }
    this.loadingEssay = false;
    this.showChat = false;
    this.messages = [];
    this.essayVersions = [];
    this.submittedEssay = '';
    this.currentEssayId = null;
    this.currentVersionId = null;
    this.essayTitle = '';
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
      .catch(console.error);
  }

  // Mocked arguments passed to the analysis component
  mockedArguments: EssayArgument[] = [
    { id: '1a2b3c4d-0000-0000-0000-000000000001', essayId: 'essay-1234', content: 'In today’s digital age, a strong thesis statement is crucial to guide the reader.', argumentType: 'lead', quality: 'effective', order: 1 },
    { id: '1a2b3c4d-0000-0000-0000-000000000002', essayId: 'essay-1234', content: 'The author takes the position that technology enhances human communication.', argumentType: 'position', quality: 'adequate', order: 2 },
    { id: '1a2b3c4d-0000-0000-0000-000000000003', essayId: 'essay-1234', content: 'Research shows social media platforms foster global connections.', argumentType: 'claim', quality: 'ineffective', order: 3 },
    { id: '1a2b3c4d-0000-0000-0000-000000000004', essayId: 'essay-1234', content: 'However, critics argue that online interactions are superficial.', argumentType: 'counterclaim', quality: 'effective', order: 4 },
    { id: '1a2b3c4d-0000-0000-0000-000000000005', essayId: 'essay-1234', content: 'Yet this criticism overlooks meaningful communities formed around niche interests.', argumentType: 'rebuttal', quality: 'adequate', order: 5 },
    { id: '1a2b3c4d-0000-0000-0000-000000000006', essayId: 'essay-1234', content: 'A 2021 survey found 82% of users report deeper engagement than before.', argumentType: 'evidence', quality: 'effective', order: 6 },
    { id: '1a2b3c4d-0000-0000-0000-000000000007', essayId: 'essay-1234', content: 'In conclusion, digital platforms significantly strengthen human bonds.', argumentType: 'concluding-statement', quality: 'adequate', order: 7 }
  ];
}