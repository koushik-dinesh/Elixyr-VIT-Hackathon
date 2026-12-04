import React, {useState, useCallback} from 'react';
import {View, StyleSheet, LayoutChangeEvent, Modal} from 'react-native';
import Svg from 'react-native-svg';
import {AnnotationSet, Annotation} from '../../types/annotations';
import {AnnotationPointer} from './AnnotationPointer';
import {AnnotationTooltip} from './AnnotationTooltip';
import {tts} from '../../services/tts';

interface Props {
  annotationSet: AnnotationSet | null;
  voiceEnabled?: boolean;
  children?: React.ReactNode;
}

export function AnnotationCanvas({annotationSet, voiceEnabled = false, children}: Props) {
  const [containerWidth, setContainerWidth] = useState(0);
  const [containerHeight, setContainerHeight] = useState(0);
  const [selectedAnnotation, setSelectedAnnotation] = useState<Annotation | null>(null);

  const handleLayout = useCallback((e: LayoutChangeEvent) => {
    setContainerWidth(e.nativeEvent.layout.width);
    setContainerHeight(e.nativeEvent.layout.height);
  }, []);

  const handlePointerPress = useCallback((id: string) => {
    const ann = annotationSet?.annotations.find(a => a.id === id) ?? null;
    setSelectedAnnotation(ann);
  }, [annotationSet]);

  const handleDismiss = useCallback(() => {
    setSelectedAnnotation(null);
  }, []);

  const handleVoiceOver = useCallback(() => {
    if (selectedAnnotation) {
      tts.speak(selectedAnnotation.tooltip_text);
    }
  }, [selectedAnnotation]);

  const hasAnnotations = annotationSet && annotationSet.annotations.length > 0 && containerWidth > 0;

  return (
    <View style={styles.container} onLayout={handleLayout}>
      {children}

      {hasAnnotations && (
        <View style={StyleSheet.absoluteFill} pointerEvents="box-none">
          <Svg width={containerWidth} height={containerHeight} style={StyleSheet.absoluteFill}>
            {annotationSet!.annotations.map(ann => (
              <AnnotationPointer
                key={ann.id}
                annotation={ann}
                containerWidth={containerWidth}
                containerHeight={containerHeight}
                selected={selectedAnnotation?.id === ann.id}
                onPress={handlePointerPress}
              />
            ))}
          </Svg>
        </View>
      )}

      <Modal
        visible={!!selectedAnnotation}
        transparent
        animationType="slide"
        onRequestClose={handleDismiss}>
        <View style={styles.modalOverlay}>
          <View style={styles.modalInner}>
            {selectedAnnotation && (
              <AnnotationTooltip
                annotation={selectedAnnotation}
                onDismiss={handleDismiss}
                onVoiceOver={voiceEnabled ? handleVoiceOver : undefined}
                voiceEnabled={voiceEnabled}
              />
            )}
          </View>
        </View>
      </Modal>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {flex: 1, position: 'relative'},
  modalOverlay: {
    flex: 1,
    justifyContent: 'flex-end',
    backgroundColor: 'rgba(0,0,0,0.5)',
  },
  modalInner: {
    paddingHorizontal: 0,
  },
});
