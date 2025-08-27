import { ComponentFixture, TestBed } from '@angular/core/testing';
import { IonicModule } from '@ionic/angular';
import { FormsModule } from '@angular/forms';
import { RouterTestingModule } from '@angular/router/testing';

import { VersionHistoryModalComponent } from './version-history-modal.component';

describe('VersionHistoryModalComponent', () => {
  let component: VersionHistoryModalComponent;
  let fixture: ComponentFixture<VersionHistoryModalComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [IonicModule.forRoot(), FormsModule, RouterTestingModule, VersionHistoryModalComponent],
    }).compileComponents();

    fixture = TestBed.createComponent(VersionHistoryModalComponent);
    component = fixture.componentInstance;
  });

  it('should create', () => {
    fixture.detectChanges();
    expect(component).toBeTruthy();
  });

  it('should render provided versions content', () => {
    component.versions = [
      { id: 'v1', versionNo: 0, createdAt: { toDate: () => new Date() } as any, content: 'First version content' } as any,
      { id: 'v2', versionNo: 1, createdAt: { toDate: () => new Date() } as any, content: 'Second version content' } as any,
    ];

    fixture.detectChanges();

    const text = fixture.nativeElement.textContent as string;
    expect(text).toContain('First version content');
    expect(text).toContain('Second version content');
  });
});