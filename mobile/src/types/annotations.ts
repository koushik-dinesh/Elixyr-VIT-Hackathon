export type PointerType = 'arrow' | 'circle' | 'region' | 'numbered_marker' | 'label';
export type ValidationStatus = 'verified' | 'unverified' | 'disputed';

export interface NormalizedPoint {
  x: number; // 0.0–1.0
  y: number; // 0.0–1.0
}

export interface Annotation {
  id: string;
  pointer_type: PointerType;
  origin: NormalizedPoint;
  target?: NormalizedPoint;
  radius?: number;
  number?: number;
  color: string;
  label?: string;
  tooltip_text: string;
  advice_line?: string;
  agent: string;
  confidence: number; // 0.0–1.0
  validation_status: ValidationStatus;
  structure_id?: string;
  frame_id: string;
  game_state_hash: string;
}

export interface AnnotationSet {
  frame_id: string;
  frame_width: number;
  frame_height: number;
  session_id: string;
  annotations: Annotation[];
  advice_line?: string;
  generated_at: string;
  workflow_id: string;
  is_replay: boolean;
}
