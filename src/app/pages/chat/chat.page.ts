import { CommonModule, Location } from '@angular/common';
import { Component, HostListener, OnDestroy, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router } from '@angular/router';

import { AlertController, MenuController, ModalController } from '@ionic/angular/standalone';
import {
  IonApp,
  IonAvatar,
  IonButton,
  IonButtons,
  IonContent,
  IonHeader,
  IonIcon,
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
  SegmentChangeEventDetail
} from '@ionic/angular/standalone';

import { getAuth } from 'firebase/auth';
import { doc, getDoc, serverTimestamp, Timestamp } from 'firebase/firestore';
import { firstValueFrom, Subject, takeUntil } from 'rxjs';

import { ChatMessage } from 'src/app/interfaces/chat-message.model';
import { EssayVersion } from 'src/app/interfaces/essay-version.model';
import { Essay } from 'src/app/interfaces/essay.model';
import { UserProfile } from 'src/app/interfaces/user-profile.model';
import { ModelOutput } from 'src/app/models/launch_main/model-output.model';

import { AuthService } from 'src/app/services/auth.service';
import { FirestoreService } from 'src/app/services/firestore.service';
import { ModelApiService } from 'src/app/services/model-api.service';
import { ThemeMode, ThemeService } from 'src/app/services/theme.service';

import { ChatContentComponent } from '../../components/chat-content/chat-content.component';
import { EssayAnalysisComponent } from '../../components/essay-analysis/essay-analysis.component';
import { EssayEditorComponent } from '../../components/essay-editor/essay-editor.component';
import { EssayInputComponent } from '../../components/essay-input/essay-input.component';
import { VersionHistoryModalComponent } from '../../components/version-history-modal/version-history-modal.component';

import { db } from 'src/main';

import {
  analysisFromVersion,
  mergeModelOutput,
  orderMessagesAscending,
  parseMaybeJson,
  pickFreshMemory,
  sortVersionsDesc,
  stringifyMaybeJson,
  toMillis,
  toModelInputForAnalyze,
  toModelInputForMessage,
  unwrapParaBody,
  wrapParaBody
} from 'src/app/utils/ai-payload-util';

@Component({
  selector: 'app-chat',
  templateUrl: 'chat.page.html',
  styleUrls: ['chat.page.scss'],
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    IonApp,
    IonAvatar,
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
    VersionHistoryModalComponent
  ]
})
export class ChatPage implements OnInit, OnDestroy {
  // #region Constants
  /** Desktop breakpoint used to drive responsive UI state. */
  private static readonly DESKTOP_MIN_WIDTH = 769;
  /** Sender label used by the chat UI for AI messages. */
  private readonly BOT_SENDER: ChatMessage['sender'] = 'AI';
  // #endregion

  // #region UI state
  /** Collapsed state of the side menu (mobile-first). */
  menuCollapsed = true;
  /** Responsive flag used to conditionally open the menu on desktop. */
  isDesktop = window.innerWidth >= ChatPage.DESKTOP_MIN_WIDTH;
  /** Initial full-page loading while fetching profile/essays. */
  isLoading = true;
  /** Spinner for essay-level loading states (e.g., switching essay). */
  loadingEssay = false;
  /** Selected tab at the bottom (mobile). */
  selectedTab: 'chat' | 'editor' = 'chat';
  /** Selected segment inside the essay panel. */
  selectedEssaySegment: 'analysis' | 'editor' = 'editor';
  /** Overlay loader visibility. */
  showLoader = false;
  /** Overlay loader message. */
  loaderMessage = 'Thinking...';
  // #endregion

  // #region User state
  /** Firebase auth user id. */
  uid = '';
  /** User profile document. */
  userProfile: UserProfile | null = null;
  /** Cached list of user essays (for the sidebar). */
  userEssays: Essay[] = [];
  // #endregion

  // #region Avatar state
  /** Resolved avatar src used by the template; falls back to local placeholder. */
  avatarSrc: string = 'assets/images/avatar.png';
  // #endregion

  // #region Essay / Chat state
  /** Current essay Firestore id. */
  currentEssayId: string | null = null;
  /** Current version Firestore id. */
  currentVersionId: string | null = null;
  /** Essay title shown in header and sent to the model. */
  essayTitle = '';
  /** Live draft bound to editor (prevents losing edits when switching tabs). */
  draftEssayContent = '';
  /** Last submitted essay (used for analysis, versions, etc.). */
  submittedEssay = '';
  /** All versions for the current essay (newest first). */
  essayVersions: EssayVersion[] = [];
  /** Chat messages for the current essay. */
  messages: ChatMessage[] = [];
  // #endregion

  // #region Popover
  /** Anchor event for the profile popover. */
  popoverEvent: any;
  /** Popover visibility flag. */
  isPopoverOpen = false;
  // #endregion

  // #region Analysis
  /** Latest analysis result used by the analysis panel. */
  analysisResult: ModelOutput | null = null;
  /** Cached essay-level memory (mirrors essay.lastMemory in Firestore). */
  private lastMemory: any = {};
  // #endregion

  // #region Theme state
  /** Current theme selection shown in the UI. */
  themeMode: ThemeMode = 'system';
  // #endregion

  // #region Lifecycle helpers
  /** Notifier to clean up subscriptions on destroy. */
  private readonly destroy$ = new Subject<void>();
  // #endregion

  constructor(
    private readonly menuController: MenuController,
    private readonly alertController: AlertController,
    private readonly modalController: ModalController,
    private readonly authService: AuthService,
    private readonly firestoreService: FirestoreService,
    private readonly analysisService: ModelApiService,
    private readonly route: ActivatedRoute,
    private readonly router: Router,
    private readonly location: Location,
    private readonly theme: ThemeService
  ) {}

  // #region Lifecycle
  /** Initialize user/profile/essays and subscribe to route changes. */
  async ngOnInit(): Promise<void> {
    // Read effective theme (light/dark)
    this.themeMode = this.theme.getEffective();

    await this.initUser();
    this.openMenuIfDesktop();
    this.isLoading = false;

    // Subscribe to :id changes and load the appropriate essay
    this.route.paramMap
      .pipe(takeUntil(this.destroy$))
      .subscribe(async (params) => {
        const essayId = params.get('id');

        if (essayId) {
          await this.loadEssayById(essayId);
          return;
        }

        // If no id in URL, pick the most recently modified essay if any
        if (!this.userEssays.length) {
          await this.loadUserEssays();
        }

        if (this.userEssays.length) {
          const latest = [...this.userEssays].sort(
            (a, b) => toMillis(b.lastModified) - toMillis(a.lastModified)
          )[0];
          await this.selectEssay(latest);
        } else {
          this.newChat();
        }
      });
  }

  /** Clean up subscriptions. */
  ngOnDestroy(): void {
    this.destroy$.next();
    this.destroy$.complete();
  }

  /** Keep desktop/mobile state in sync with window size. */
  @HostListener('window:resize')
  onResize(): void {
    this.isDesktop = window.innerWidth >= ChatPage.DESKTOP_MIN_WIDTH;
    this.openMenuIfDesktop();
  }
  // #endregion

  // #region Loader helpers
  /** Open the overlay loader with custom message. */
  private startLoader(msg: string): void {
    this.loaderMessage = msg;
    this.showLoader = true;
  }

  /** Close the overlay loader. */
  private stopLoader(): void {
    this.showLoader = false;
  }

  /**
   * Run an async block while showing an overlay loader.
   * Ensures loader is closed even on error.
   */
  private async withLoader<T>(msg: string, work: () => Promise<T>): Promise<T> {
    this.startLoader(msg);
    try {
      return await work();
    } finally {
      this.stopLoader();
    }
  }
  // #endregion

  // #region Error helper
  /** Show an alert to the user when an error occurs. */
  private async showError(message: string): Promise<void> {
    const alert = await this.alertController.create({
      header: 'Error',
      message,
      buttons: ['OK'],
    });
    await alert.present();
  }
  // #endregion

  // #region Chat flow
  /**
   * Persist a user message, request AI reply, update analysis and memory.
   * Uses the freshest memory and the current essay context.
   */
  async onSendChatMessage(text: string): Promise<void> {
    if (!text.trim() || !this.uid || !this.currentEssayId) return;

    try {
      await this.withLoader('Thinking...', async () => {
        await this.addMessage({ sender: 'user', text });
        await this.loadMessages();

        const input = toModelInputForMessage({
          question: this.essayTitle,
          essayRaw: this.submittedEssay,
          messages: this.messages,
          versions: this.essayVersions,
          memory: this.getLastMemory(),
        });

        const out = await firstValueFrom(this.analysisService.sendMessage(input));
        await this.postAIMessage(out.final_output ?? '');
        this.analysisResult = mergeModelOutput(this.analysisResult, out);
        await this.persistLastMemory(out.memory);
      });
    } catch (err) {
      console.error('Chat API error:', err);
      await this.showError('An error occurred while processing your message.');
    }
  }
  // #endregion

  // #region Essay flow
  /**
   * Create the first version or append a new one, then run analysis on it.
   * The first analysis sends empty versions payload; subsequent runs reuse it.
   */
  async onEssaySubmit(content: string): Promise<void> {
    this.submittedEssay = content;
    this.draftEssayContent = content;
    if (!this.uid) return;

    try {
      await this.withLoader('Analyzing essay...', async () => {
        const ts = serverTimestamp() as Timestamp;
        const isFirstSubmission = !this.currentEssayId;

        await this.upsertVersion(isFirstSubmission, content, ts);
        await this.loadVersions();

        const versionsForPayload: EssayVersion[] = isFirstSubmission ? [] : this.essayVersions;

        const out = await firstValueFrom(
          this.analysisService.analyze(
            toModelInputForAnalyze({
              question: this.essayTitle,
              essayRaw: this.submittedEssay,
              messages: this.messages,
              versions: versionsForPayload,
              memory: this.getLastMemory(),
            })
          )
        );

        await this.postAIMessage(out.final_output ?? 'No final output');
        this.analysisResult = mergeModelOutput(this.analysisResult, out);
        await this.saveAnalysisSnapshot(out);
        await this.persistLastMemory(out.memory);
        this.selectedEssaySegment = 'analysis';
      });
    } catch (err) {
      console.error('Analysis error:', err);
      await this.showError('An error occurred while analyzing the essay.');
    }
  }
  // #endregion

  /**
   * Create initial version (and essay doc) or append the next version.
   * Also updates counters and lastModified, and syncs the sidebar state.
   */
  private async upsertVersion(
    isFirst: boolean,
    content: string,
    ts: Timestamp
  ): Promise<void> {
    if (isFirst) {
      const essayRef = await this.firestoreService.addEssay(this.uid!, {
        title: this.essayTitle,
        versionsCount: 1,
        lastModified: ts,
      } as any);
      this.currentEssayId = essayRef.id;

      const vref = await this.firestoreService.addVersion(
        this.uid!,
        this.currentEssayId,
        {
          versionNo: 0,
          content: wrapParaBody(content),
        }
      );
      this.currentVersionId = vref.id;

      await this.loadUserEssays();
      await this.applyEssaySelection({
        id: essayRef.id,
        title: this.essayTitle,
        versionsCount: 1,
        lastModified: ts,
      } as Essay);
    } else {
      const next = this.essayVersions.length;
      const vref = await this.firestoreService.addVersion(
        this.uid!,
        this.currentEssayId!,
        {
          versionNo: next,
          content: wrapParaBody(content),
        }
      );
      this.currentVersionId = vref.id;

      await this.firestoreService.updateEssay(this.uid!, this.currentEssayId!, {
        versionsCount: next + 1,
        lastModified: serverTimestamp() as any,
      });

      await this.loadUserEssays();
      await this.applyEssaySelection({
        id: this.currentEssayId!,
        title: this.essayTitle,
        versionsCount: next + 1,
        lastModified: ts,
      } as Essay);
    }
  }
  // #endregion

  // #region Selection / navigation helpers
  /**
   * Apply selected essay into the URL and header without routing push.
   * Keeps the address bar in sync and updates the title.
   */
  private async applyEssaySelection(essay: Essay): Promise<void> {
    if (essay?.id && this.currentEssayId !== essay.id) {
      this.location.replaceState(`/chat/${essay.id}`);
    }
    this.essayTitle = essay.title;
  }

  /**
   * Handle form submission to create a brand new essay and switch to editor.
   * Closes the side menu on mobile to focus on the editor.
   */
  async onCreateEssay(data: { title: string; content: string }): Promise<void> {
    this.essayTitle = data.title;

    if (!this.isDesktop) {
      this.menuCollapsed = true;
      await this.menuController.close('main-menu');
    }

    // Start in the editor and mirror both draft and submitted states
    this.selectedEssaySegment = 'editor';
    this.selectedTab = 'editor';
    this.draftEssayContent = data.content;
    await this.onEssaySubmit(data.content);
  }

  /**
   * Select an existing essay from the sidebar and load all its data.
   * Uses replaceState to avoid polluting navigation history.
   */
  async selectEssay(essay: Essay): Promise<void> {
    if (!essay?.id) return;

    if (!this.isDesktop) {
      this.menuCollapsed = true;
      await this.menuController.close('main-menu');
    }

    this.location.replaceState(`/chat/${essay.id}`);
    await this.loadEssayById(essay.id);
  }
  // #endregion

  // #region Deletion / modal
  /**
   * Ask for confirmation and delete the essay.
   * After deletion, navigates to a neighbor essay or resets to a new chat.
   */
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
            const idx = this.userEssays.findIndex((e) => e.id === essay.id);
            const nextEssay = idx >= 0 ? this.userEssays[idx + 1] || this.userEssays[idx - 1] : undefined;

            await this.firestoreService.deleteEssay(this.uid!, essay.id);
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

  /**
   * Open a modal to display version history of the current essay.
   * Sends unwrapped content to the modal for a clean editor preview.
   */
  async openVersionHistory(): Promise<void> {
    if (!this.currentEssayId) return;

    const versionsForUI = this.essayVersions.map((v) => ({
      ...v,
      content: unwrapParaBody(v.content),
    }));

    const modal = await this.modalController.create({
      component: VersionHistoryModalComponent,
      componentProps: { versions: versionsForUI },
      cssClass: 'version-history-modal',
    });

    await modal.present();
  }
  // #endregion

  // #region UI actions
  /** Reset all in-memory state to start a brand-new chat/essay. */
  newChat(): void {
    if (!this.isDesktop) {
      this.menuCollapsed = true;
      this.menuController.close('main-menu');
    }

    this.loadingEssay = false;
    this.messages = [];
    this.essayVersions = [];
    this.submittedEssay = '';
    this.draftEssayContent = '';
    this.currentEssayId = null;
    this.currentVersionId = null;
    this.essayTitle = '';
    this.analysisResult = null;
    this.lastMemory = {};

    this.location.replaceState('/chat');
  }

  /** Toggle the side menu open/closed. */
  toggleMenu(): void {
    this.menuCollapsed = !this.menuCollapsed;
    this.menuController.toggle('main-menu');
  }

  /** Show the profile popover anchored to the provided event. */
  presentPopover(event: any): void {
    this.popoverEvent = event;
    this.isPopoverOpen = true;
  }

  /** Sign out of Firebase, clear local storage and route to login. */
  logout(): void {
    this.authService.signOut()
      .then(() => {
        this.router.navigate(['/login']);
      })
      .catch(console.error);
  }

  /** Handle theme segment change, defaulting to "system". */
  onThemeSegmentChange(ev: CustomEvent<SegmentChangeEventDetail>): void {
    const value = ev.detail.value as ThemeMode | undefined;
    const mode: ThemeMode = value ?? 'system';
    this.setThemeMode(mode);
  }

  /** Apply theme mode via ThemeService and update local state. */
  setThemeMode(mode: ThemeMode): void {
    this.theme.setMode(mode);
    this.themeMode = mode;
  }
  // #endregion

  // #region Data loading
  /**
   * Ensure we have uid, profile and essays loaded.
   * No-ops if already present in memory.
   */
  private async initUser(): Promise<void> {
    if (!this.uid) {
      const auth = getAuth();
      this.uid = auth.currentUser?.uid || '';
    }
    if (!this.uid) return;
    if (!this.userProfile) await this.loadUserProfile();
    if (!this.userEssays.length) await this.loadUserEssays();
  }

  /** Auto-open side menu on desktop when essays exist. */
  private openMenuIfDesktop(): void {
    if (this.isDesktop && this.userEssays.length > 0) {
      this.menuCollapsed = false;
      this.menuController.open('main-menu');
    }
  }

  /**
   * Normalize photo URLs (e.g., Google photoURL) to a stable size.
   * This helps prevent intermittent 302/resize issues that can break loaders.
   */
  private normalizePhotoUrl(url?: string | null): string | null {
    if (!url) return null;
    if (/^https?:\/\/.*googleusercontent\.com\//.test(url)) {
      if (!/[?&]sz=/.test(url) && !/=s\d+-c$/.test(url)) {
        url += (url.includes('?') ? '&' : '?') + 'sz=64';
      }
    }
    return url;
  }

  /**
   * Preload and verify that an image URL is reachable.
   * If it fails (load error or timeout), caller can fallback to a placeholder.
   */
  private validatePhotoUrl(url: string, timeoutMs = 7000): Promise<boolean> {
    return new Promise<boolean>((resolve) => {
      try {
        const img = new Image();
        const timer = setTimeout(() => cleanup(false), timeoutMs);

        const cleanup = (ok: boolean) => {
          clearTimeout(timer);
          img.onload = null;
          img.onerror = null;
          resolve(ok);
        };

        img.onload = () => cleanup(true);
        img.onerror = () => cleanup(false);
        img.src = url;
      } catch {
        resolve(false);
      }
    });
  }

  /** Load the `users/{uid}` profile document once at boot. */
  private async loadUserProfile(): Promise<void> {
    if (!this.uid) return;

    const ref = doc(db, 'users', this.uid);
    const snap = await getDoc(ref);

    if (!snap.exists()) {
      // No profile doc: use placeholder
      this.avatarSrc = 'assets/images/avatar.png';
      return;
    }

    // Keep the full object shape but normalize/verify photoUrl for robustness
    const rawData = snap.data() as Omit<UserProfile, 'id'>;
    const normalizedPhoto = this.normalizePhotoUrl((rawData as any).photoUrl);

    let finalPhoto: string | null = normalizedPhoto ?? null;

    // Try to pre-validate the avatar URL; if it fails, fallback to null
    if (finalPhoto) {
      const ok = await this.validatePhotoUrl(finalPhoto);
      if (!ok) finalPhoto = null;
    }

    this.userProfile = {
      id: snap.id,
      ...rawData,
      // Override photoUrl with a normalized/verified value.
      photoUrl: finalPhoto,
    } as UserProfile;

    // Update the bound avatar src (fallback to local asset if null)
    this.avatarSrc = this.userProfile.photoUrl || 'assets/images/avatar.png';
  }

  /** Load and cache the list of essays for the sidebar. */
  private async loadUserEssays(): Promise<void> {
    if (!this.uid) return;

    const essays = await this.firestoreService.getUserEssays(this.uid);
    this.userEssays = essays.map((e) => ({
      id: e.id,
      title: e.title,
      versionsCount: e.versionsCount,
      lastModified: e.lastModified,
    }));
    this.openMenuIfDesktop();
  }

  /**
   * Load a specific essay:
   * - versions (and hydrate analysis if present),
   * - messages (chronological),
   * - essay-level memory (preferred over version snapshot).
   */
  private async loadEssayById(id: string): Promise<void> {
    this.loadingEssay = true;
    this.currentEssayId = id;
    this.currentVersionId = null;

    this.selectedEssaySegment = 'editor';
    this.selectedTab = 'editor';

    try {
      await this.initUser();

      const essay = this.userEssays.find((e) => e.id === id);
      if (!essay) return;
      this.essayTitle = essay.title;

      // Load versions and let loadVersions set/keep currentVersionId and analysisResult
      await this.loadVersions();

      // Sync editor content with the selected (or latest) version
      const selected = this.essayVersions.find(v => v.id === this.currentVersionId) ?? this.essayVersions[0] ?? null;

      this.currentVersionId = selected?.id ?? this.currentVersionId;

      // Unwrap text for editor and keep both draft and submitted in sync
      this.submittedEssay = unwrapParaBody(selected?.content || '');
      this.draftEssayContent = this.submittedEssay;

      // Messages
      await this.loadMessages();

      // Essay-level memory (preferred)
      let docLastMemory: any = undefined;
      if (this.uid && this.currentEssayId) {
        const essayRef = doc(db, 'users', this.uid, 'essays', this.currentEssayId);
        const essaySnap = await getDoc(essayRef);
        if (essaySnap.exists()) {
          const data: any = essaySnap.data();
          docLastMemory = parseMaybeJson(data?.lastMemory);
        }
      }

      // Keep freshest memory in component and analysis result
      this.lastMemory = pickFreshMemory(docLastMemory, this.analysisResult);
      if (this.analysisResult) {
        this.analysisResult = { ...this.analysisResult, memory: this.lastMemory };
      }
    } finally {
      this.loadingEssay = false;
    }
  }

  /**
   * Load versions (newest first) and hydrate analysis for the selected version.
   * If no currentVersionId, fallback to latest automatically.
   */
  private async loadVersions(): Promise<void> {
    if (!this.uid || !this.currentEssayId) {
      this.essayVersions = [];
      this.analysisResult = null;
      return;
    }

    const versions = await this.firestoreService.getEssayVersions(this.uid, this.currentEssayId);

    // Keep newest first
    this.essayVersions = sortVersionsDesc(versions);

    // If nothing selected yet, pick the latest
    if (!this.currentVersionId && this.essayVersions.length) {
      this.currentVersionId = this.essayVersions[0].id!;
    }

    // Hydrate analysis for the selected version (if any)
    const current = this.essayVersions.find(v => v.id === this.currentVersionId) ?? null;
    const hydrated = analysisFromVersion(current);
    this.analysisResult = hydrated ?? null;
  }

  /**
   * Load all chat messages for the current essay in ascending order.
   * Provides stable order for the chat UI and model payload.
   */
  private async loadMessages(): Promise<void> {
    if (!this.uid || !this.currentEssayId) {
      this.messages = [];
      return;
    }
    const msgs = await this.firestoreService.getChatMessages(this.uid, this.currentEssayId);
    this.messages = orderMessagesAscending(msgs);
  }
  // #endregion

  // #region Persistence helpers
  /** Persist an AI message and then refresh the in-memory message list. */
  private async postAIMessage(text: string): Promise<void> {
    await this.addMessage({ sender: this.BOT_SENDER, text });
    await this.loadMessages();
  }

  /**
   * Persist a single message with server timestamp into Firestore.
   * Works for both 'user' and 'AI' senders.
   */
  private async addMessage(
    partial: Pick<ChatMessage, 'sender' | 'text'>
  ): Promise<void> {
    if (!this.uid || !this.currentEssayId) return;

    const msg: ChatMessage = {
      ...partial,
      timestamp: serverTimestamp() as unknown as Timestamp,
    };
    await this.firestoreService.addChatMessage(this.uid, this.currentEssayId, msg);
  }

  /**
   * Save the analysis into the current version.
   * We keep `ModelOutput` shape but stringify `memory` for Firestore predictability.
   */
  private async saveAnalysisSnapshot(out: ModelOutput): Promise<void> {
    if (!this.uid || !this.currentEssayId || !this.currentVersionId) return;

    // Store ModelOutput but with memory as JSON string for Firestore simplicity
    const analysis: ModelOutput = {
      arg_id: out.arg_id ?? [],
      arg_text: out.arg_text ?? [],
      arg_type: out.arg_type ?? [],
      arg_eff: out.arg_eff ?? [],
      final_output: out.final_output ?? '',
      memory: stringifyMaybeJson(out.memory),
    };

    await this.firestoreService.updateVersion(
      this.uid,
      this.currentEssayId,
      this.currentVersionId,
      { analysis }
    );
  }

  /**
   * Return the freshest memory available (essay-level preferred, else analysis).
   * Avoids repeating nullish checks throughout the component.
   */
  private getLastMemory(): any {
    return pickFreshMemory(this.lastMemory, this.analysisResult);
  }

  /**
   * Persist essay-level memory on the essay doc and bump lastModified.
   * Stores memory as string to keep Firestore paths flat and predictable.
   */
  private async persistLastMemory(memory: any): Promise<void> {
    if (!this.uid || !this.currentEssayId) return;

    try {
      this.lastMemory = memory ?? {};
      await this.firestoreService.updateEssay(this.uid, this.currentEssayId, {
        lastMemory: stringifyMaybeJson(memory) as any,
        lastModified: serverTimestamp() as any,
      });
    } catch (e) {
      console.error('Failed to persist lastMemory:', e);
    }
  }
  // #endregion

  // #region Avatar helpers
  /** Fallback to local placeholder when the <img> errors. */
  onAvatarError(): void {
    if (this.avatarSrc !== 'assets/images/avatar.png') {
      this.avatarSrc = 'assets/images/avatar.png';
    }
  }
  // #endregion
}