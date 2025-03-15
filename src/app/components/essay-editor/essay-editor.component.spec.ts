import { ComponentFixture, TestBed, waitForAsync } from '@angular/core/testing';

import { EssayEditorComponent } from './essay-editor.component';

describe('EssayEditorComponent', () => {
  let component: EssayEditorComponent;
  let fixture: ComponentFixture<EssayEditorComponent>;

  beforeEach(waitForAsync(() => {
    TestBed.configureTestingModule({
      imports: [EssayEditorComponent],
    }).compileComponents();

    fixture = TestBed.createComponent(EssayEditorComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  }));

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
