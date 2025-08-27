import { ComponentFixture, TestBed } from '@angular/core/testing';
import { IonicModule } from '@ionic/angular';
import { FormsModule } from '@angular/forms';

import { EssayInputComponent } from './essay-input.component';

describe('EssayInputComponent', () => {
  let component: EssayInputComponent;
  let fixture: ComponentFixture<EssayInputComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [IonicModule.forRoot(), FormsModule, EssayInputComponent],
    }).compileComponents();

    fixture = TestBed.createComponent(EssayInputComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('submitEssay should emit when title and content are provided (trimmed)', () => {
    spyOn(component.essaySubmit, 'emit');

    component.essayTitle = '  My Title  ';
    component.essayContent = '  My Content  ';
    component.submitEssay();

    expect(component.essaySubmit.emit).toHaveBeenCalledOnceWith({
      title: 'My Title',
      content: 'My Content',
    });
  });

  it('submitEssay should NOT emit when title is empty', () => {
    spyOn(component.essaySubmit, 'emit');

    component.essayTitle = '   ';
    component.essayContent = 'Some content';
    component.submitEssay();

    expect(component.essaySubmit.emit).not.toHaveBeenCalled();
  });

  it('submitEssay should NOT emit when content is empty', () => {
    spyOn(component.essaySubmit, 'emit');

    component.essayTitle = 'Some title';
    component.essayContent = '   ';
    component.submitEssay();

    expect(component.essaySubmit.emit).not.toHaveBeenCalled();
  });
});