import { CommonModule, Location } from '@angular/common';
import { Component, HostListener, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router } from '@angular/router';

import { AlertController, MenuController, ModalController } from '@ionic/angular';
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
  IonLoading,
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
  IonToolbar,
} from '@ionic/angular/standalone';

import { getAuth } from 'firebase/auth';
import { doc, getDoc, serverTimestamp, Timestamp } from 'firebase/firestore';

import { ChatMessage } from 'src/app/interfaces/chat-message.model';
import { EssayVersion } from 'src/app/interfaces/essay-version.model';
import { Essay } from 'src/app/interfaces/essay.model';
import { UserProfile } from 'src/app/interfaces/user-profile.model';
import { ModelInput } from 'src/app/models/launch_main/model-input.model';
import { ModelOutput } from 'src/app/models/launch_main/model-output.model';

import { AnalysisService } from 'src/app/services/analysis.service';
import { AuthService } from 'src/app/services/auth.service';
import { ChatService } from 'src/app/services/chat.service';
import { FirestoreService } from 'src/app/services/firestore.service';

import { ChatContentComponent } from '../../components/chat-content/chat-content.component';
import { EssayAnalysisComponent } from '../../components/essay-analysis/essay-analysis.component';
import { EssayEditorComponent } from '../../components/essay-editor/essay-editor.component';
import { EssayInputComponent } from '../../components/essay-input/essay-input.component';
import { VersionHistoryModalComponent } from '../../components/version-history-modal/version-history-modal.component';

import { db } from 'src/main';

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
    IonLoading,
    ChatContentComponent,
    EssayInputComponent,
    EssayEditorComponent,
    EssayAnalysisComponent,
    VersionHistoryModalComponent,
  ],
  providers: [MenuController, ModalController],
})
export class ChatPage implements OnInit {
  //#region State

  // UI
  menuCollapsed = true;
  isDesktop = window.innerWidth >= 769;
  isLoading = true;
  loadingEssay = false;
  showChat = false;
  selectedTab: 'chat' | 'editor' = 'chat';
  selectedEssaySegment: 'analysis' | 'editor' = 'analysis';

  // User
  uid = '';
  userProfile: UserProfile | null = null;
  userEssays: Essay[] = [];

  // Essay & versions
  currentEssayId: string | null = null;
  currentVersionId: string | null = null;
  essayTitle = '';
  submittedEssay = ''; // UI-only (unwrapped)
  essayVersions: EssayVersion[] = []; // DB versions (wrapped)

  // Chat
  messages: ChatMessage[] = [];

  // Popover
  popoverEvent: any;
  isPopoverOpen = false;

  // Analysis
  analysisResult: ModelOutput | null = null;
  analysisLoading = false;
  analysisError: string | null = null;

  //#endregion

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

  //#region Lifecycle

  /** Initialize user and route handling. */
  async ngOnInit(): Promise<void> {
    await this.initUser();
    this.openMenuIfDesktop();
    this.isLoading = false;

    this.route.paramMap.subscribe(params => {
      const essayId = params.get('id');
      essayId ? this.loadEssayById(essayId) : this.newChat();
    });
  }

  /** Keep responsive state updated. */
  @HostListener('window:resize')
  onResize(): void {
    this.isDesktop = window.innerWidth >= 769;
    this.openMenuIfDesktop();
  }

  //#endregion

  //#region Chat actions

  /** Bridge from child component. */
  sendMessageFromChild(text: string): Promise<void> {
    return this.onSendChatMessage(text);
  }

  /**
   * Store user message at essay level and (if possible) request bot reply.
   * Path: /users/{uid}/essays/{essayId}/messages
   */
  async onSendChatMessage(text: string): Promise<void> {
    if (!text.trim() || !this.uid || !this.currentEssayId) return;

    const userMsg: ChatMessage = {
      id: '',
      sender: 'user',
      text,
      // Cast to Timestamp to match interface (Firestore resolves serverTimestamp later).
      timestamp: serverTimestamp() as unknown as Timestamp,
    };
    await this.firestoreService.addChatMessage(this.uid, this.currentEssayId, userMsg);
    await this.loadMessages();

    if (!this.currentVersionId) return;

    this.chatService
      .sendMessage(this.uid, this.currentEssayId!, this.currentVersionId!, text)
      .subscribe(
        async resp => {
          const botMsg: ChatMessage = {
            id: resp.id,
            sender: 'IA',
            text: resp.text,
            timestamp: serverTimestamp() as unknown as Timestamp,
          };
          await this.firestoreService.addChatMessage(this.uid!, this.currentEssayId!, botMsg);
          await this.loadMessages();
        },
        console.error
      );
  }

  //#endregion

  //#region Essay flow (create/append + analysis)

  /** Create the first version or append a new one, then trigger analysis. */
  async onEssaySubmit(content: string): Promise<void> {
    // Persist draft in state and prepare server timestamp
    this.submittedEssay = content; // unwrapped for the editor
    const ts = serverTimestamp();
    if (!this.uid) return;

    try {
      // Create essay + first version OR append a new version
      if (!this.currentEssayId) {
        // New essay
        const essayRef = await this.firestoreService.addEssay(this.uid, {
          title: this.essayTitle,
          versionsCount: 1,
          lastModified: ts as Timestamp,
        });
        this.currentEssayId = essayRef.id;

        // First version (store WRAPPED content)
        const vref = await this.firestoreService.addVersion(this.uid, this.currentEssayId, {
          versionNo: 0,
          createdAt: ts as any,
          content: this.wrapEssayForStorage(content),
        });
        this.currentVersionId = vref.id;

        // Refresh lists and select the newly created essay
        await this.loadUserEssays();
        await this.selectEssay({
          id: essayRef.id,
          title: this.essayTitle,
          versionsCount: 1,
          lastModified: ts,
        } as Essay);
      } else {
        // Append version to existing essay (store WRAPPED content)
        const next = this.essayVersions.length;
        const vref = await this.firestoreService.addVersion(this.uid, this.currentEssayId, {
          versionNo: next,
          createdAt: ts as any,
          content: this.wrapEssayForStorage(content),
        });
        this.currentVersionId = vref.id;

        // Keep essay metadata up to date
        await this.firestoreService.updateEssay(this.uid, this.currentEssayId, {
          versionsCount: next + 1,
          lastModified: ts as Timestamp,
        });
        await this.loadUserEssays();
        await this.selectEssay({
          id: this.currentEssayId,
          title: this.essayTitle,
          versionsCount: next + 1,
          lastModified: ts,
        } as Essay);
      }

      // Sync local state for editor/analysis panes
      await this.loadVersions();
      this.showChat = true;

      // Show blocking overlay and reset error state
      this.analysisLoading = true;
      this.analysisError = null;

      // Build analysis payload (send WRAPPED essay to the model)
      const payload: ModelInput = {
        question_essay: this.essayTitle,
        essay: this.wrapEssayForStorage(this.submittedEssay),
        chat_history: {},
        essay_versions: {}, // when you collect versions, you can pass them wrapped from DB
        perf_AM: true,
        memory: {},
      };

      // Call analysis service
      this.analysisService.analyze(payload).subscribe(
        async (out: ModelOutput) => {
          // Update UI state with analysis result
          this.analysisLoading = false;
          this.analysisResult = out;

          // Send final_output as an AI chat message at essay level
          const analysisMsg: ChatMessage = {
            id: '',
            sender: 'IA',
            text: out.final_output ?? '[No final output]',
            timestamp: serverTimestamp() as unknown as Timestamp,
          };
          await this.firestoreService.addChatMessage(this.uid!, this.currentEssayId!, analysisMsg);
          await this.loadMessages();

          // Persist a compact snapshot of the analysis in the version document
          const cleanAnalysis = {
            arg_id: out.arg_id,
            arg_text: out.arg_text,
            arg_type: out.arg_type,
            arg_eff: out.arg_eff,
            final_output: out.final_output,
            memory: JSON.stringify(out.memory),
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
          // Close overlay and surface a friendly error
          this.analysisLoading = false;
          this.analysisError = 'Analysis failed. Please try again.';
          console.error('❌ AnalysisService error:', err);
        }
      );
    } catch (e) {
      // Non-service errors (e.g., Firestore writes)
      console.error(e);
    }
  }

  /** From the EssayInput form: submit and switch to editor tab. */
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

  //#endregion

  //#region Essay management (select / delete / versions modal)

  /** Select an essay and load its data. */
  async selectEssay(essay: Essay): Promise<void> {
    if (!this.isDesktop) {
      this.menuCollapsed = true;
      await this.menuController.close('main-menu');
    }
    this.location.replaceState(`/chat/${essay.id}`);
    await this.loadEssayById(essay.id);
  }

  /** Delete an essay with confirmation; navigate to neighbor or reset. */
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
            const nextEssay = idx >= 0 ? this.userEssays[idx + 1] || this.userEssays[idx - 1] : undefined;

            await this.firestoreService.deleteEssay(this.uid, essay.id);
            await this.loadUserEssays();

            if (this.currentEssayId === essay.id) {
              nextEssay ? await this.selectEssay(nextEssay) : this.newChat();
            }
          },
        },
      ],
    });
    await alert.present();
  }

  /** Open the version history modal (UI receives UNWRAPPED content). */
  async openVersionHistory(): Promise<void> {
    if (!this.currentEssayId) return;

    // Clone with unwrapped content for UI
    const versionsForUI = this.essayVersions.map(v => ({
      ...v,
      content: this.unwrapEssayForUI(v.content),
    }));

    const modal = await this.modalController.create({
      component: VersionHistoryModalComponent,
      componentProps: { versions: versionsForUI },
      cssClass: 'version-history-modal',
    });

    modal.onDidDismiss().then(({ data }) => data && this.onVersionSelected(data));
    await modal.present();
  }

  /** Handle a selected version from the modal (editor shows UNWRAPPED). */
  private async onVersionSelected(version: EssayVersion): Promise<void> {
    this.currentVersionId = version.id;
    this.submittedEssay = this.unwrapEssayForUI(version.content);
    await this.loadVersions();
  }

  //#endregion

  //#region Utility (session / UI / auth)

  /** Reset component state for a new chat. */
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

  /** Toggle side menu. */
  toggleMenu(): void {
    this.menuCollapsed = !this.menuCollapsed;
    this.menuController.toggle('main-menu');
  }

  /** Show profile popover. */
  presentPopover(event: any): void {
    this.popoverEvent = event;
    this.isPopoverOpen = true;
  }

  /** Sign out and navigate to login. */
  logout(): void {
    this.authService
      .signOut()
      .then(() => {
        localStorage.clear();
        this.router.navigate(['/login']);
      })
      .catch(console.error);
  }

  //#endregion

  //#region Data loading (private)

  /** Ensure UID, profile, and essays exist before proceeding. */
  private async initUser(): Promise<void> {
    if (!this.uid) {
      const auth = getAuth();
      this.uid = auth.currentUser?.uid || '';
    }
    if (!this.uid) return;
    if (!this.userProfile) await this.loadUserProfile();
    if (!this.userEssays.length) await this.loadUserEssays();
  }

  /** Open side menu on desktop when essays are available. */
  private openMenuIfDesktop(): void {
    if (this.isDesktop && this.userEssays.length > 0) {
      this.menuCollapsed = false;
      this.menuController.open('main-menu');
    }
  }

  /** Load user profile from Firestore. */
  private async loadUserProfile(): Promise<void> {
    if (!this.uid) return;
    const ref = doc(db, 'users', this.uid);
    const snap = await getDoc(ref);
    if (snap.exists()) {
      this.userProfile = { id: snap.id, ...(snap.data() as Omit<UserProfile, 'id'>) };
    }
  }

  /** Load and sort user essays by lastModified desc. */
  private async loadUserEssays(): Promise<void> {
    if (!this.uid) return;

    const essays = await this.firestoreService.getUserEssays(this.uid);
    this.userEssays = essays
      .map(e => ({
        id: e.id,
        title: e.title,
        versionsCount: e.versionsCount,
        lastModified: e.lastModified,
      }))
      .sort((a, b) => b.lastModified.toMillis() - a.lastModified.toMillis());

    this.openMenuIfDesktop();
  }

  /** Load an essay by ID, hydrate latest version and messages (UI sees UNWRAPPED). */
  private async loadEssayById(id: string): Promise<void> {
    this.loadingEssay = true;
    try {
      await this.initUser();
      this.currentEssayId = id;

      const essay = this.userEssays.find(e => e.id === id);
      if (!essay) return;

      this.essayTitle = essay.title;

      await this.loadVersions();

      const latest = this.essayVersions[0];
      this.currentVersionId = latest?.id || null;
      this.submittedEssay = this.unwrapEssayForUI(latest?.content || '');
      this.showChat = true;

      if (latest?.analysis) {
        const raw: any = latest.analysis;
        let parsedMemory: any;
        try {
          parsedMemory = JSON.parse(raw.memory);
        } catch {
          parsedMemory = raw.memory;
        }
        this.analysisResult = {
          arg_id: raw.arg_id,
          arg_text: raw.arg_text,
          arg_type: raw.arg_type,
          arg_eff: raw.arg_eff,
          final_output: raw.final_output,
          memory: parsedMemory,
        };
      } else {
        this.analysisResult = null;
      }

      await this.loadMessages();
    } finally {
      this.loadingEssay = false;
    }
  }

  /** Load versions for the current essay and hydrate analysis if present. */
  private async loadVersions(): Promise<void> {
    const versions = await this.firestoreService.getEssayVersions(this.uid!, this.currentEssayId!);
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
        arg_id: raw.arg_id,
        arg_text: raw.arg_text,
        arg_type: raw.arg_type,
        arg_eff: raw.arg_eff,
        final_output: raw.final_output,
        memory: parsedMemory,
      };
    } else {
      this.analysisResult = null;
    }
  }

  /** Load essay-level messages and sort by timestamp ascending. */
  private async loadMessages(): Promise<void> {
    if (!this.uid || !this.currentEssayId) {
      this.messages = [];
      return;
    }

    const msgs = await this.firestoreService.getChatMessages(this.uid, this.currentEssayId);
    this.messages = msgs.sort((a, b) => {
      const tA = typeof a.timestamp?.toMillis === 'function' ? a.timestamp.toMillis() : 0;
      const tB = typeof b.timestamp?.toMillis === 'function' ? b.timestamp.toMillis() : 0;
      return tA - tB;
    });
  }

  /** Wrap plain text with <para-body>…</para-body> for DB/model. */
  private wrapEssayForStorage(plain: string): string {
    const txt = plain ?? '';
    if (/^\s*<para-body>[\s\S]*<\/para-body>\s*$/i.test(txt)) return txt;
    return `<para-body>${txt}</para-body>`;
  }

  /** Unwrap stored text so the UI shows clean text. */
  private unwrapEssayForUI(stored: string): string {
    if (!stored) return '';
    const m = stored.match(/^\s*<para-body>([\s\S]*?)<\/para-body>\s*$/i);
    return m ? m[1] : stored;
  }

  //#endregion
}
