import { ComponentFixture, TestBed, waitForAsync } from '@angular/core/testing';

import { EssayInputComponent } from './essay-input.component';

describe('EssayInputComponent', () => {
  let component: EssayInputComponent;
  let fixture: ComponentFixture<EssayInputComponent>;

  beforeEach(waitForAsync(() => {
    TestBed.configureTestingModule({
      imports: [EssayInputComponent],
    }).compileComponents();

    fixture = TestBed.createComponent(EssayInputComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  }));

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
