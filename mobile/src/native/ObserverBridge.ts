/**
 * JavaScript bridge to the Kotlin ObserverModule native module.
 *
 * Usage:
 *   const bridge = ObserverBridge.getInstance();
 *   await bridge.requestPermission();
 *   bridge.start(sessionId, sessionToken, onFrame);
 *   bridge.stop();
 *
 * Falls back gracefully when the native module is unavailable (Expo/simulator/web).
 * All frame callbacks are for the pipeline — never retained or logged.
 */
import {NativeModules, NativeEventEmitter, Platform} from 'react-native';
import type {ObserverNativeModule} from '../types/observer';

const OBSERVER_MODULE_NAME = 'ObserverModule';

type FrameCallback = (frameB64: string, width: number, height: number, sessionId: string) => void;
type ErrorCallback = (error: string, sessionId: string) => void;

class ObserverBridge {
  private static _instance: ObserverBridge;
  private _module: ObserverNativeModule | null = null;
  private _emitter: NativeEventEmitter | null = null;
  private _frameSubscription: ReturnType<NativeEventEmitter['addListener']> | null = null;
  private _errorSubscription: ReturnType<NativeEventEmitter['addListener']> | null = null;
  private _stoppedSubscription: ReturnType<NativeEventEmitter['addListener']> | null = null;

  private constructor() {
    // Module only available on Android; not on iOS, Expo Go, or web
    if (Platform.OS === 'android' && NativeModules[OBSERVER_MODULE_NAME]) {
      this._module = NativeModules[OBSERVER_MODULE_NAME] as ObserverNativeModule;
      this._emitter = new NativeEventEmitter(NativeModules[OBSERVER_MODULE_NAME]);
    }
  }

  static getInstance(): ObserverBridge {
    if (!ObserverBridge._instance) {
      ObserverBridge._instance = new ObserverBridge();
    }
    return ObserverBridge._instance;
  }

  get isAvailable(): boolean {
    return this._module !== null;
  }

  async requestPermission(): Promise<boolean> {
    if (!this._module) return false;
    try {
      await this._module.requestScreenCapture();
      return true;
    } catch (e) {
      console.warn('[ObserverBridge] Permission request failed:', e);
      return false;
    }
  }

  start(
    sessionId: string,
    sessionToken: string,
    onFrame?: FrameCallback,
    onError?: ErrorCallback,
  ): void {
    if (!this._module || !this._emitter) {
      console.warn('[ObserverBridge] Native module not available — observer disabled');
      return;
    }

    this._removeSubscriptions();

    if (onFrame) {
      this._frameSubscription = this._emitter.addListener(
        'ObserverFrameReady',
        (event: unknown) => {
          const e = event as {frameB64: string; width: number; height: number; sessionId: string};
          onFrame(e.frameB64, e.width, e.height, e.sessionId);
        },
      );
    }

    if (onError) {
      this._errorSubscription = this._emitter.addListener(
        'ObserverError',
        (event: unknown) => {
          const e = event as {error: string; sessionId: string};
          onError(e.error, e.sessionId);
        },
      );
    }

    this._module.startObserver(sessionId, sessionToken);
  }

  stop(): void {
    this._module?.stopObserver();
    this._removeSubscriptions();
  }

  async getStatus(): Promise<{is_running: boolean; session_id?: string}> {
    if (!this._module) return {is_running: false};
    return this._module.getObserverStatus();
  }

  private _removeSubscriptions(): void {
    this._frameSubscription?.remove();
    this._errorSubscription?.remove();
    this._stoppedSubscription?.remove();
    this._frameSubscription = null;
    this._errorSubscription = null;
    this._stoppedSubscription = null;
  }
}

export const observerBridge = ObserverBridge.getInstance();
export default ObserverBridge;
