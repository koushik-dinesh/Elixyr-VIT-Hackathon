import React from 'react';
import {View, Text, StyleSheet} from 'react-native';
import {Colors, FontSize, Spacing, BorderRadius} from '../../theme';
import {AnnotationSet} from '../../types/annotations';
import {AnnotationCanvas} from './AnnotationCanvas';
import {ReplayModeBadge} from '../common/ReplayModeBadge';

interface Props {
  annotationSet: AnnotationSet | null;
  isReplay?: boolean;
  voiceEnabled?: boolean;
  emptyMessage?: string;
}

export function GameFrameViewer({annotationSet, isReplay = false, voiceEnabled = false, emptyMessage = 'No frame captured yet'}: Props) {
  return (
    <View style={styles.frame}>
      <View style={styles.headerRow}>
        <Text style={styles.frameLabel}>Game Frame</Text>
        {isReplay && <ReplayModeBadge compact />}
        {annotationSet && (
          <Text style={styles.annotCount}>{annotationSet.annotations.length} annotation{annotationSet.annotations.length !== 1 ? 's' : ''}</Text>
        )}
      </View>

      <AnnotationCanvas annotationSet={annotationSet} voiceEnabled={voiceEnabled}>
        <View style={styles.placeholder}>
          {!annotationSet ? (
            <Text style={styles.emptyText}>{emptyMessage}</Text>
          ) : (
            <Text style={styles.frameId}>Frame: {annotationSet.frame_id}</Text>
          )}
        </View>
      </AnnotationCanvas>
    </View>
  );
}

const styles = StyleSheet.create({
  frame: {
    backgroundColor: Colors.bgCard,
    borderRadius: BorderRadius.lg,
    overflow: 'hidden',
    borderWidth: 1,
    borderColor: Colors.borderSubtle,
  },
  headerRow: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: Spacing.sm,
    borderBottomWidth: 1,
    borderBottomColor: Colors.borderSubtle,
    gap: Spacing.sm,
  },
  frameLabel: {color: Colors.textMuted, fontSize: FontSize.xs, fontWeight: '700', flex: 1},
  annotCount: {color: Colors.accentCrimson, fontSize: FontSize.xs, fontWeight: '700'},
  placeholder: {
    height: 220,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: '#0D0D0D',
  },
  emptyText: {color: Colors.textMuted, fontSize: FontSize.sm, textAlign: 'center'},
  frameId: {color: Colors.textMuted, fontSize: FontSize.xs},
});
