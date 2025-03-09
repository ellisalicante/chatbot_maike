import { ComponentFixture, TestBed, waitForAsync } from '@angular/core/testing';

import { EssayVersionsComponent } from './essay-versions.component';

describe('EssayVersionsComponent', () => {
  let component: EssayVersionsComponent;
  let fixture: ComponentFixture<EssayVersionsComponent>;

  beforeEach(waitForAsync(() => {
    TestBed.configureTestingModule({
      imports: [EssayVersionsComponent],
    }).compileComponents();

    fixture = TestBed.createComponent(EssayVersionsComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  }));

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
