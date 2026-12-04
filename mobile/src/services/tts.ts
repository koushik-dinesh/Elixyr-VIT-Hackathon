/**
 * Android TextToSpeech foundation.
 * Phase 1: NativeModule stub — ready to wire Kotlin TtsModule in Phase 4.
 * When TtsModule is linked, replace the stub implementation below.
 */
import {NativeModules, Platform, Alert} from 'react-native';

interface TtsModuleInterface {
  speak(text: string): Promise<void>;
  stop(): Promise<void>;
  isSpeaking(): Promise<boolean>;
}

const {TtsModule} = NativeModules as {TtsModule?: TtsModuleInterface};

export const tts = {
  async speak(text: string): Promise<void> {
    if (Platform.OS !== 'android') {
      return;
    }
    if (TtsModule) {
      await TtsModule.speak(text);
    } else {
      // Kotlin TtsModule not yet linked — visual fallback only
      // Real TTS wires up in Phase 4 (ObserverService + NativeBridge)
    }
  },

  async stop(): Promise<void> {
    if (TtsModule) {
      await TtsModule.stop();
    }
  },

  async isSpeaking(): Promise<boolean> {
    if (TtsModule) {
      return TtsModule.isSpeaking();
    }
    return false;
  },

  isAvailable(): boolean {
    return Platform.OS === 'android' && !!TtsModule;
  },
};
