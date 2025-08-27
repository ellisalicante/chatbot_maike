import { ComponentFixture, TestBed } from '@angular/core/testing';
import { IonicModule } from '@ionic/angular';
import { FormsModule } from '@angular/forms';
import { of } from 'rxjs';

import { EssayAnalysisComponent } from './essay-analysis.component';
import { ConfigService } from 'src/app/services/config.service';
import { ModelOutput } from 'src/app/models/launch_main/model-output.model';

describe('EssayAnalysisComponent', () => {
  let component: EssayAnalysisComponent;
  let fixture: ComponentFixture<EssayAnalysisComponent>;

  const mockConfig = {
    arg_type: {
      claim: { color: '#f00', show: true },
      evidence: { color: '#0f0', show: false },
    },
    arg_eff: {
      '0': { label: 'Weak', show: true, color: '#aaa' },
      '1': { label: 'Strong', show: false, color: '#bbb' },
    },
  };

  const modelOutput: ModelOutput = {
    arg_id: ['a1', 'a2'],
    arg_text: ['First arg', 'Second arg'],
    arg_type: ['claim', 'evidence'],
    arg_eff: [0, 1],
    final_output: '',
    memory: {},
  } as any;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [IonicModule.forRoot(), FormsModule, EssayAnalysisComponent],
      providers: [
        {
          provide: ConfigService,
          useValue: {
            loadArgumentConfig: () => of(mockConfig),
          },
        },
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(EssayAnalysisComponent);
    component = fixture.componentInstance;
    component.modelOutput = modelOutput;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should load config and initialize keys/filters/indices', () => {
    expect(component.config).toBeTruthy();
    expect(component.typeKeys).toEqual(['claim', 'evidence']);
    expect(component.effKeys).toEqual(['0', '1']);
    expect(component.selectedTypeFilters).toEqual(['claim']);
    expect(component.selectedQualityFilters).toEqual(['weak']);
    expect(component.indices).toEqual([0, 1]);
  });

  it('getters should return content/type/quality correctly', () => {
    expect(component.getContent(0)).toBe('First arg');
    expect(component.getType(1)).toBe('evidence');
    expect(component.getEffKey(0)).toBe('0');
    expect(component.getQuality(0)).toBe('weak');
  });

  it('getArgClasses should return base classes when no filters active', () => {
    component.clearFilters();
    const cls = component.getArgClasses(0);
    expect(cls['arg']).toBeTrue();
    expect(cls['highlight']).toBeTrue();
    expect(cls['no-type-bg']).toBeFalsy();
    expect(cls['no-quality-badge']).toBeFalsy();
  });

  it('getArgClasses should hide non-matching when only type filter is active', () => {
    component.selectedTypeFilters = ['claim'];
    component.selectedQualityFilters = [];
    const cls0 = component.getArgClasses(0);
    const cls1 = component.getArgClasses(1);
    expect(cls0['no-type-bg']).toBeFalsy();
    expect(cls0['no-quality-badge']).toBeFalsy();
    expect(cls1['no-type-bg']).toBeTrue();
    expect(cls1['no-quality-badge']).toBeTrue();
  });

  it('getArgClasses should hide non-matching when only quality filter is active', () => {
    component.selectedTypeFilters = [];
    component.selectedQualityFilters = ['weak'];
    const cls0 = component.getArgClasses(0);
    const cls1 = component.getArgClasses(1);
    expect(cls0['no-type-bg']).toBeFalsy();
    expect(cls0['no-quality-badge']).toBeFalsy();
    expect(cls1['no-type-bg']).toBeTrue();
    expect(cls1['no-quality-badge']).toBeTrue();
  });

  it('toggleTypeFilter/toggleQualityFilter should add/remove filters', () => {
    component.selectedTypeFilters = [];
    component.toggleTypeFilter('claim');
    expect(component.isTypeSelected('claim')).toBeTrue();
    component.toggleTypeFilter('claim');
    expect(component.isTypeSelected('claim')).toBeFalse();

    component.selectedQualityFilters = [];
    component.toggleQualityFilter('weak');
    expect(component.isQualitySelected('weak')).toBeTrue();
    component.toggleQualityFilter('weak');
    expect(component.isQualitySelected('weak')).toBeFalse();
  });

  it('selectAllTypes/selectAllQualities should select all options', () => {
    component.selectAllTypes();
    expect(component.selectedTypeFilters.sort()).toEqual(['claim', 'evidence'].sort());

    component.selectAllQualities();
    expect(component.selectedQualityFilters.sort()).toEqual(['weak', 'strong'].sort());
  });
});