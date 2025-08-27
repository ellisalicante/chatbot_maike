import { ComponentFixture, TestBed, fakeAsync, tick } from '@angular/core/testing';
import { IonicModule, Platform } from '@ionic/angular';
import { FormsModule } from '@angular/forms';
import { ChatContentComponent } from './chat-content.component';

describe('ChatContentComponent', () => {
  let component: ChatContentComponent;
  let fixture: ComponentFixture<ChatContentComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [IonicModule.forRoot(), FormsModule, ChatContentComponent],
      providers: [
        { provide: Platform, useValue: { is: () => false } }
      ]
    }).compileComponents();

    fixture = TestBed.createComponent(ChatContentComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('onSendMessage should emit trimmed message and reset newMessage', () => {
    spyOn(component.sendMessageEvent, 'emit');
    component.newMessage = ' hello ';
    component.onSendMessage();
    expect(component.sendMessageEvent.emit).toHaveBeenCalledWith('hello');
    expect(component.newMessage).toBe('');
  });

  it('onSendMessage should not emit when newMessage is empty', () => {
    spyOn(component.sendMessageEvent, 'emit');
    component.newMessage = '   ';
    component.onSendMessage();
    expect(component.sendMessageEvent.emit).not.toHaveBeenCalled();
  });

  it('messages setter should update internal array and call scrollToBottom', fakeAsync(() => {
    const spy = spyOn<any>(component, 'scrollToBottom');
    component.messages = [{ text: 'Test', sender: 'AI' }];
    tick();
    expect(component.messages.length).toBe(1);
    expect(spy).toHaveBeenCalled();
  }));

  it('activateVoiceMode should set flag and call startListening', () => {
    const spy = spyOn<any>(component, 'startListening');
    component.activateVoiceMode();
    expect(component.isVoiceModeActive).toBeTrue();
    expect(spy).toHaveBeenCalled();
  });

  it('exitVoiceMode should unset flag and call stopListening', () => {
    const spy = spyOn<any>(component, 'stopListening');
    component.isVoiceModeActive = true;
    component.exitVoiceMode();
    expect(component.isVoiceModeActive).toBeFalse();
    expect(spy).toHaveBeenCalled();
  });
});