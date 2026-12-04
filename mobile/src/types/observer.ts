import {ScreenType} from './api';

export type DataProvenance = 'ocr' | 'gemini' | 'heuristic' | 'replay' | 'manual';

export interface NormalizedPoint {
  x: number; // 0.0–1.0
  y: number; // 0.0–1.0
}

export interface VisualRegion {
  top_left: NormalizedPoint;
  bottom_right: NormalizedPoint;
  structure_id?: string;
  label?: string;
}

export interface VisualStructureObservation {
  structure_id: string;
  structure_type: string;
  label?: string;
  normalized_position: NormalizedPoint;
  region?: VisualRegion;
  confidence: number;
  attributes: Record<string, unknown>;
}

export interface OCRBlock {
  text: string;
  normalized_position: NormalizedPoint;
  region?: VisualRegion;
  confidence: number;
  parsed_value?: Record<string, unknown>;
}

export interface ObservedResources {
  gold?: number;
  elixir?: number;
  dark_elixir?: number;
  builder_potions?: number;
  observation_confidence: number;
}

export interface GameObservation {
  observation_id: string;
  event_id?: string;
  player_tag: string;
  session_id: string;
  frame_id: string;
  screen_state: ScreenType;
  contextual_sub_state?: string;
  timestamp: string;
  extracted_values: Record<string, unknown>;
  visual_structures: VisualStructureObservation[];
  ocr_blocks: OCRBlock[];
  resources?: ObservedResources;
  data_provenance: DataProvenance;
  confidence: number;
  missing_information: string[];
  processing_errors: string[];
  is_replay: boolean;
  frame_width?: number;
  frame_height?: number;
}

export interface ObserverStatus {
  is_running: boolean;
  current_screen: ScreenType;
  session_id?: string;
  frames_processed: number;
  last_observation_at?: string;
  is_replay: boolean;
  errors: string[];
}

// Native module interface (NativeModules.ObserverModule)
export interface ObserverNativeModule {
  isAvailable(): Promise<boolean>;
  requestScreenCapture(): Promise<void>;
  startObserver(sessionId: string, sessionToken: string): void;
  stopObserver(): void;
  getObserverStatus(): Promise<{is_running: boolean; session_id?: string}>;
}
