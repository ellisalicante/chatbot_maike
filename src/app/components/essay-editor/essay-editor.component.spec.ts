import { ComponentFixture, TestBed } from '@angular/core/testing';
import { IonicModule } from '@ionic/angular';
import { FormsModule } from '@angular/forms';

import { EssayEditorComponent } from './essay-editor.component';

describe('EssayEditorComponent', () => {
  let component: EssayEditorComponent;
  let fixture: ComponentFixture<EssayEditorComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [IonicModule.forRoot(), FormsModule, EssayEditorComponent],
    }).compileComponents();

    fixture = TestBed.createComponent(EssayEditorComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should emit essayContentChange when content changes', () => {
    spyOn(component.essayContentChange, 'emit');
    component.essayContent = 'New content';
    fixture.detectChanges();

    component.essayContentChange.emit(component.essayContent);

    expect(component.essayContentChange.emit).toHaveBeenCalledWith('New content');
  });

  it('submitEssay should emit essaySubmit when essayContent is valid', () => {
    spyOn(component.essaySubmit, 'emit');
    component.essayContent = 'Some essay text';
    component.submitEssay();
    expect(component.essaySubmit.emit).toHaveBeenCalledWith('Some essay text');
  });

  it('submitEssay should NOT emit essaySubmit when essayContent is empty', () => {
    spyOn(component.essaySubmit, 'emit');
    component.essayContent = '   ';
    component.submitEssay();
    expect(component.essaySubmit.emit).not.toHaveBeenCalled();
  });
});