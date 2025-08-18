import { CommonModule } from '@angular/common';
import { Location } from '@angular/common';
import { Component, HostListener, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router } from '@angular/router';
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
import { AlertController, MenuController, ModalController } from '@ionic/angular';
import { getAuth } from 'firebase/auth';
import { doc, getDoc, serverTimestamp, Timestamp } from 'firebase/firestore';

import { ChatMessage } from 'src/app/interfaces/chat-message.interface';
import { Essay } from 'src/app/interfaces/essay.interface';
import { EssayVersion } from 'src/app/interfaces/essay-version.interface';
import { UserProfile } from 'src/app/interfaces/user-profile.interface';

import { ChatService } from 'src/app/services/chat.service';
import { FirestoreService } from 'src/app/services/firestore.service';
import { AuthService } from 'src/app/services/auth.service';
import { AnalysisService, AnalysisInput, AnalysisOutput } from 'src/app/services/analysis.service'; 
import { db } from 'src/main';

import { ChatContentComponent } from '../../components/chat-content/chat-content.component';
import { EssayAnalysisComponent } from '../../components/essay-analysis/essay-analysis.component';
import { EssayEditorComponent } from '../../components/essay-editor/essay-editor.component';
import { EssayInputComponent } from '../../components/essay-input/essay-input.component';
import { VersionHistoryModalComponent } from '../../components/version-history-modal/version-history-modal.component';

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
    EssayAnalysisComponent,
    VersionHistoryModalComponent
  ],
  providers: [MenuController, ModalController]
})
export class ChatPage implements OnInit {
  // UI state
  menuCollapsed = true;
  isDesktop = window.innerWidth >= 769;
  showChat = false;
  isLoading = true;
  loadingEssay = false;
  selectedTab: 'chat' | 'editor' = 'chat';
  selectedEssaySegment: 'analysis' | 'editor' = 'analysis';

  // User data
  uid = '';
  userProfile: UserProfile | null = null;
  userEssays: Essay[] = [];

  // Essay and version data
  currentEssayId: string | null = null;
  currentVersionId: string | null = null;
  essayTitle = '';
  submittedEssay = '';
  analysisResult: AnalysisOutput | null = null;
  essayVersions: EssayVersion[] = [];

  // Chat messages
  messages: ChatMessage[] = [];

  // Popover state
  popoverEvent: any;
  isPopoverOpen = false;

  constructor(
    private menuController: MenuController,
    private alertController: AlertController,
    private modalController: ModalController,
    private chatService: ChatService,
    private authService: AuthService,
    private firestoreService: FirestoreService,
    private analysisService: AnalysisService,
    private route: ActivatedRoute,
    private router: Router,
    private location: Location
  ) {}

  /** Initializes user and loads essays on component init */
  async ngOnInit(): Promise<void> {
    await this.initUser();
    this.openMenuIfDesktop();
    this.isLoading = false;

    this.route.paramMap.subscribe(params => {
      const essayId = params.get('id');
      essayId ? this.loadEssayById(essayId) : this.newChat();
    });
  }

  /** Handles window resize events */
  @HostListener('window:resize')
  onResize(): void {
    this.isDesktop = window.innerWidth >= 769;
    this.openMenuIfDesktop();
  }

  /** Sends chat message from child component */
  sendMessageFromChild(text: string): Promise<void> {
    return this.onSendChatMessage(text);
  }

  /** Sends a new chat message and processes bot reply */
  async onSendChatMessage(text: string): Promise<void> {
    // If the text is empty or we lack identifiers, do nothing
    if (!text.trim() || !this.uid || !this.currentEssayId || !this.currentVersionId) {
      return;
    }

    // 1) Save the student's message with a server timestamp
    const studentMsg: ChatMessage = {
      id: '',                             // Firestore will auto-generate an ID
      sender: 'student',                  // Mark the sender as 'student'
      text,                               // The text the user entered
      timestamp: serverTimestamp() as any // Assign Firestore server timestamp
    };
    await this.firestoreService.addMessage(
      this.uid,
      this.currentEssayId,
      this.currentVersionId,
      studentMsg
    );
    await this.loadMessages();            // Refresh the chat view

    // 2) Send only the identifiers and text to the backend API
    this.chatService
      .sendMessage(
        this.uid,
        this.currentEssayId!,
        this.currentVersionId!,
        text
      )
      .subscribe(
        async (resp) => {
          // 3) Construct the bot's ChatMessage using serverTimestamp()
          const botMsg: ChatMessage = {
            id: resp.id,                   // UUID returned by the API
            sender: 'bot',                 // Mark the sender as 'bot'
            text: resp.text,               // The bot's reply text
            timestamp: serverTimestamp() as any // Assign Firestore server timestamp
          };

          // 4) Save the bot's message and refresh the chat
          await this.firestoreService.addMessage(
            this.uid!,
            this.currentEssayId!,
            this.currentVersionId!,
            botMsg
          );
          await this.loadMessages();
        },
        console.error                 
      );
  }

 /** Handles essay submission (new or new version), then calls the analysis service */
async onEssaySubmit(content: string): Promise<void> {
  this.submittedEssay = content;
  const ts = serverTimestamp();
  if (!this.uid) return;

  try {
    if (!this.currentEssayId) {
      // Create new essay and first version
      const ref = await this.firestoreService.addEssay(this.uid, {
        title: this.essayTitle,
        versionsCount: 1,
        lastModified: ts as Timestamp
      });
      this.currentEssayId = ref.id;

      const vref = await this.firestoreService.addVersion(this.uid, this.currentEssayId, {
        versionNo: 0,
        createdAt: ts as any,
        content
      });
      this.currentVersionId = vref.id;

      await this.loadUserEssays();
      await this.selectEssay({
        id: ref.id,
        title: this.essayTitle,
        versionsCount: 1,
        lastModified: ts
      } as Essay);
    } else {
      // Add a new version
      const next = this.essayVersions.length;
      const vref = await this.firestoreService.addVersion(this.uid, this.currentEssayId, {
        versionNo: next,
        createdAt: ts as any,
        content
      });
      this.currentVersionId = vref.id;

      await this.firestoreService.updateEssay(this.uid, this.currentEssayId, {
        versionsCount: next + 1,
        lastModified: ts as Timestamp
      });
      await this.loadUserEssays();
      await this.selectEssay({
        id: this.currentEssayId,
        title: this.essayTitle,
        versionsCount: next + 1,
        lastModified: ts
      } as Essay);
    }

    await this.loadVersions();
    this.showChat = true;

    // Invoke analysis service
    const payload: AnalysisInput = {
      question_essay: this.essayTitle,
      essay: this.submittedEssay,
      chat_history: {},
      essay_versions: {},
      perf_AM: true,
      memory: {}
    };
    this.analysisService.analyze(payload).subscribe(
      async (out: AnalysisOutput) => {
        console.log('🔍 Analysis result:', out);
        this.analysisResult = out;

        const cleanAnalysis = {
          arg_id: out.arg_id,
          arg_text: out.arg_text,
          arg_type: out.arg_type,
          arg_eff: out.arg_eff,
          final_output: out.final_output,
          memory: JSON.stringify(out.memory)  
        };

        try {
          await this.firestoreService.updateVersion(
            this.uid!,
            this.currentEssayId!,
            this.currentVersionId!,
            { analysis: cleanAnalysis }  
          );
          console.log('✅ Analysis saved to Firestore');
        } catch (err) {
          console.error('❌ Error saving analysis:', err);
        }
      },
      err => {
        console.error('❌ AnalysisService error:', err);
      }
    );

  } catch (e) {
    console.error(e);
  }
}

  /** Creates or selects an essay after form submission */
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

  /** Selects an essay and loads its data */
  async selectEssay(essay: Essay): Promise<void> {
    if (!this.isDesktop) {
      this.menuCollapsed = true;
      await this.menuController.close('main-menu');
    }
    this.location.replaceState(`/chat/${essay.id}`);
    await this.loadEssayById(essay.id);
  }

  /** Deletes an essay after confirmation */
  async onDeleteEssay(essay: Essay): Promise<void> {
    const alert = await this.alertController.create({
      header: 'Delete essay',
      message: `Are you sure you want to delete "${essay.title}"? This action cannot be undone.`,
      buttons: [
        { text: 'Cancel', role: 'cancel' },
        {
          text: 'Delete',
          role: 'destructive',
          handler: async () => {
            const idx = this.userEssays.findIndex(e => e.id === essay.id);
            let nextEssay: Essay | undefined;
            if (idx >= 0) {
              nextEssay = this.userEssays[idx + 1] || this.userEssays[idx - 1];
            }
            await this.firestoreService.deleteEssay(this.uid, essay.id);
            await this.loadUserEssays();
            if (this.currentEssayId === essay.id) {
              nextEssay ? await this.selectEssay(nextEssay) : this.newChat();
            }
          }
        }
      ]
    });
    await alert.present();
  }

  /** Opens version history modal */
  async openVersionHistory(): Promise<void> {
    if (!this.currentEssayId) return;
    const modal = await this.modalController.create({
      component: VersionHistoryModalComponent,
      componentProps: { versions: this.essayVersions },
      cssClass: 'version-history-modal'
    });
    modal.onDidDismiss().then(({ data }) => data && this.onVersionSelected(data));
    await modal.present();
  }

  /** Loads selected version content and messages */
  private async onVersionSelected(version: EssayVersion): Promise<void> {
    this.currentVersionId = version.id;
    this.submittedEssay = version.content;
    await this.loadVersions();
  }

  /** Resets state for a new chat session */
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

  /** Toggle side menu open/closed */
  toggleMenu(): void {
    this.menuCollapsed = !this.menuCollapsed;
    this.menuController.toggle('main-menu');
  }

  /** Presents user profile popover */
  presentPopover(event: any): void {
    this.popoverEvent = event;
    this.isPopoverOpen = true;
  }

  /** Logs out the user */
  logout(): void {
    this.authService.signOut()
      .then(() => {
        localStorage.clear();
        this.router.navigate(['/login']);
      })
      .catch(console.error);
  }

  // -- Private helper methods --

  /** Ensures user ID, profile, and essays are loaded */
  private async initUser(): Promise<void> {
    if (!this.uid) {
      const auth = getAuth();
      this.uid = auth.currentUser?.uid || '';
    }
    if (!this.uid) return;
    if (!this.userProfile) await this.loadUserProfile();
    if (!this.userEssays.length) await this.loadUserEssays();
  }

  /** Opens side menu on desktop when essays are available */
  private openMenuIfDesktop(): void {
    if (this.isDesktop && this.userEssays.length > 0) {
      this.menuCollapsed = false;
      this.menuController.open('main-menu');
    }
  }

  /** Loads user profile from Firestore */
  private async loadUserProfile(): Promise<void> {
    if (!this.uid) return;
    const ref = doc(db, 'users', this.uid);
    const snap = await getDoc(ref);
    if (snap.exists()) {
      this.userProfile = { id: snap.id, ...(snap.data() as Omit<UserProfile, 'id'>) };
    }
  }

  /** Loads all essays authored by the user */
  private async loadUserEssays(): Promise<void> {
    if (!this.uid) return;
    const essays = await this.firestoreService.getUserEssays(this.uid);
    this.userEssays = essays.map(e => ({
      id: e.id,
      title: e.title,
      versionsCount: e.versionsCount,
      lastModified: e.lastModified
    })).sort((a, b) => b.lastModified.toMillis() - a.lastModified.toMillis());
    this.openMenuIfDesktop();
  }

 /** Loads essay and its latest version by ID */
  private async loadEssayById(id: string): Promise<void> {
    this.loadingEssay = true;
    try {
      await this.initUser();
      this.currentEssayId = id;

      const essay = this.userEssays.find(e => e.id === id);
      if (!essay) return;

      this.essayTitle = essay.title;

      // 1) Load versions from Firestor
      await this.loadVersions();

      // 2) Select the latest version (first element in DESC sorted array)
      const latest = this.essayVersions[0];
      this.currentVersionId = latest?.id || null;
      this.submittedEssay = latest?.content || '';
      this.showChat = true;

      // 3) Hydrate analysisResult directly from the latest version
      if (latest?.analysis) {
        const raw: any = latest.analysis;
        let parsedMemory: any;
        try {
          parsedMemory = JSON.parse(raw.memory);
        } catch {
          parsedMemory = raw.memory;
        }

        this.analysisResult = {
          arg_id:       raw.arg_id,
          arg_text:     raw.arg_text,
          arg_type:     raw.arg_type,
          arg_eff:      raw.arg_eff,
          final_output: raw.final_output,
          memory:       parsedMemory
        };
      } else {
        this.analysisResult = null;
      }

      // 4) Load all chat messages for this selected version
      await this.loadMessages();

    } finally {
      this.loadingEssay = false;
    }
  }

  /** Fetches all versions for the current essay */
  private async loadVersions(): Promise<void> {
    const versions = await this.firestoreService.getEssayVersions(
      this.uid!, this.currentEssayId!
    );

    // Sort by versionNo DESC so newest version appears first
    this.essayVersions = versions.sort((a, b) => b.versionNo - a.versionNo);

    const current = versions.find(v => v.id === this.currentVersionId);
    if (current && current.analysis) {
      const raw = current.analysis as any;
      let parsedMemory: any;
      try {
        parsedMemory = JSON.parse(raw.memory);
      } catch {
        parsedMemory = raw.memory;
      }

      this.analysisResult = {
        arg_id:       raw.arg_id,
        arg_text:     raw.arg_text,
        arg_type:     raw.arg_type,
        arg_eff:      raw.arg_eff,
        final_output: raw.final_output,
        memory:       parsedMemory
      };
    } else {
      this.analysisResult = null;
    }
  }

  /** Loads chat messages for the current version */
  private async loadMessages(): Promise<void> {
    if (!this.uid || !this.currentEssayId || !this.currentVersionId) {
      this.messages = [];
      return;
    }
    const msgs = await this.firestoreService.getVersionMessages(this.uid, this.currentEssayId, this.currentVersionId);
    this.messages = msgs.sort((a, b) => {
      const tA = typeof a.timestamp?.toMillis === 'function' ? (a.timestamp as any).toMillis() : 0;
      const tB = typeof b.timestamp?.toMillis === 'function' ? (b.timestamp as any).toMillis() : 0;
      return tA - tB;
    });
  }
}