import { Component, Input, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import {
  IonButtons,
  IonButton,
  IonContent,
  IonHeader,
  IonIcon,
  IonItem,
  IonLabel,
  IonList,
  IonTitle,
  IonToolbar,
  ToastController,
  ModalController
} from '@ionic/angular/standalone';
import { EssayVersion } from '../../interfaces/essay-version.model';

@Component({
  selector: 'app-version-history-modal',
  standalone: true,
  imports: [
    CommonModule,
    IonContent,
    IonHeader,
    IonToolbar,
    IonTitle,
    IonButtons,
    IonButton,
    IonIcon,
    IonList,
    IonItem,
    IonLabel
  ],
  templateUrl: './version-history-modal.component.html',
  styleUrls: ['./version-history-modal.component.scss']
})
export class VersionHistoryModalComponent implements OnInit {
  /** Input list of essay versions */
  @Input() versions: EssayVersion[] = [];

  /** Currently selected version */
  selectedVersion: EssayVersion | null = null;

  /** Modal controller for dismissing the modal */
  private modalCtrl = inject(ModalController);

  /** Toast controller for showing copy confirmation */
  private toastCtrl = inject(ToastController);

  /** Initialize component and select first version by default */
  ngOnInit(): void {
    if (this.versions && this.versions.length > 0) {
      this.selectedVersion = this.versions[0];
    }
  }

  /** Dismiss the modal dialog */
  dismiss(): void {
    this.modalCtrl.dismiss();
  }

  /** Mark a version as selected */
  selectVersion(version: EssayVersion): void {
    this.selectedVersion = version;
  }

  /**
   * Copy selected version content to clipboard
   * Shows a toast confirmation on success
   */
  async copyToClipboard(): Promise<void> {
    if (!this.selectedVersion) return;

    await navigator.clipboard.writeText(this.selectedVersion.content);

    const toast = await this.toastCtrl.create({
      message: 'Version content copied successfully.',
      duration: 2000,
      position: 'bottom'
    });

    await toast.present();
  }
}