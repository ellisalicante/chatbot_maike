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
  providers: [ModalController, ToastController],
  templateUrl: './version-history-modal.component.html',
  styleUrls: ['./version-history-modal.component.scss']
})
export class VersionHistoryModalComponent implements OnInit {
  @Input() versions: EssayVersion[] = [];    // Input list of essay versions
  selectedVersion: EssayVersion | null = null;

  private modalCtrl = inject(ModalController);
  private toastCtrl = inject(ToastController);

  ngOnInit(): void {
    // Select first version by default if available
    if (this.versions && this.versions.length > 0) {
      this.selectedVersion = this.versions[0];
    }
  }

  // Dismiss the modal dialog
  dismiss(): void {
    this.modalCtrl.dismiss();
  }

  // Mark a version as selected
  selectVersion(version: EssayVersion): void {
    this.selectedVersion = version;
  }

  // Copy selected version content to clipboard and show confirmation
  async copyToClipboard(): Promise<void> {
    if (!this.selectedVersion) {
      return;
    }
    await navigator.clipboard.writeText(this.selectedVersion.content);
    const toast = await this.toastCtrl.create({
      message: 'Version content copied successfully.',
      duration: 2000,
      position: 'bottom'
    });
    await toast.present();
  }
}