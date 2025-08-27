import { ComponentFixture, TestBed } from '@angular/core/testing';
import { IonicModule, MenuController } from '@ionic/angular';
import { FormsModule } from '@angular/forms';
import { RouterTestingModule } from '@angular/router/testing';
import { ActivatedRoute, convertToParamMap } from '@angular/router';
import { Location } from '@angular/common';
import { of } from 'rxjs';

import { ChatPage } from './chat.page';

import { FirestoreService } from 'src/app/services/firestore.service';
import { ModelApiService } from 'src/app/services/model-api.service';
import { AuthService } from 'src/app/services/auth.service';

describe('ChatPage', () => {
  let component: ChatPage;
  let fixture: ComponentFixture<ChatPage>;
  let menuCtrl: MenuController;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [IonicModule.forRoot(), FormsModule, RouterTestingModule, ChatPage],
      providers: [
        { provide: ActivatedRoute, useValue: { paramMap: of(convertToParamMap({})) } },
        { provide: Location, useValue: { replaceState: () => {} } },
        { provide: FirestoreService, useValue: {} },
        { provide: ModelApiService, useValue: {} },
        { provide: AuthService, useValue: {} },
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(ChatPage);
    component = fixture.componentInstance;
    menuCtrl = TestBed.inject(MenuController);

    spyOn(menuCtrl, 'toggle').and.resolveTo(true as any);
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('toggleMenu should flip menuCollapsed', async () => {
    const initial = component.menuCollapsed;
    const toggleSpy = spyOn((component as any).menuController, 'toggle')
      .and.resolveTo(true as any);

    await component.toggleMenu();

    expect(component.menuCollapsed).toBe(!initial);
    expect(toggleSpy).toHaveBeenCalledWith('main-menu');
  });

  it('newChat should reset in-memory state', () => {
    component.currentEssayId = 'e1';
    component.currentVersionId = 'v1';
    component.essayTitle = 'Some title';
    component.submittedEssay = 'text';
    component.draftEssayContent = 'text';
    component.messages = [{ sender: 'user', text: 'hi', timestamp: {} as any }];
    component.essayVersions = [{} as any];
    component.analysisResult = {} as any;

    component.newChat();

    expect(component.currentEssayId).toBeNull();
    expect(component.currentVersionId).toBeNull();
    expect(component.essayTitle).toBe('');
    expect(component.submittedEssay).toBe('');
    expect(component.draftEssayContent).toBe('');
    expect(component.messages).toEqual([]);
    expect(component.essayVersions).toEqual([]);
    expect(component.analysisResult).toBeNull();
  });
});