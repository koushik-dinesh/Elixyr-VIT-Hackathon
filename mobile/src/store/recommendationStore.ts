import {create} from 'zustand';
import {AnyRecommendation} from '../types/api';
import {AnnotationSet} from '../types/annotations';

interface RecommendationStoreState {
  latestRecommendation?: AnyRecommendation;
  recommendationHistory: AnyRecommendation[];
  currentAnnotationSet?: AnnotationSet;
  selectedAnnotationId?: string;
  isAnnotationVisible: boolean;

  setRecommendation: (rec: AnyRecommendation) => void;
  setAnnotationSet: (set: AnnotationSet | undefined) => void;
  invalidateAnnotations: (reason: string) => void;
  selectAnnotation: (id: string | undefined) => void;
  toggleAnnotationVisibility: () => void;
  setAnnotationVisible: (v: boolean) => void;
  reset: () => void;
}

export const useRecommendationStore = create<RecommendationStoreState>(set => ({
  latestRecommendation: undefined,
  recommendationHistory: [],
  currentAnnotationSet: undefined,
  selectedAnnotationId: undefined,
  isAnnotationVisible: true,

  setRecommendation: rec =>
    set(s => ({
      latestRecommendation: rec,
      recommendationHistory: [rec, ...s.recommendationHistory].slice(0, 20),
    })),

  setAnnotationSet: set_ => set({currentAnnotationSet: set_, selectedAnnotationId: undefined}),

  invalidateAnnotations: () =>
    set({currentAnnotationSet: undefined, selectedAnnotationId: undefined}),

  selectAnnotation: id => set({selectedAnnotationId: id}),

  toggleAnnotationVisibility: () =>
    set(s => ({isAnnotationVisible: !s.isAnnotationVisible})),

  setAnnotationVisible: v => set({isAnnotationVisible: v}),

  reset: () =>
    set({
      latestRecommendation: undefined,
      recommendationHistory: [],
      currentAnnotationSet: undefined,
      selectedAnnotationId: undefined,
    }),
}));
