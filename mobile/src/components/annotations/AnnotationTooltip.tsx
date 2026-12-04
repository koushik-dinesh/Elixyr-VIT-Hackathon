import React from 'react';
import {View, Text, TouchableOpacity, ScrollView, StyleSheet} from 'react-native';
import {Colors, FontSize, Spacing, BorderRadius} from '../../theme';
import {Annotation} from '../../types/annotations';
import {ValidationBadge} from '../common/ValidationBadge';
import {ConfidenceIndicator} from '../common/ConfidenceIndicator';

interface Props {
  annotation: Annotation;
  onDismiss: () => void;
  onVoiceOver?: () => void;
  voiceEnabled?: boolean;
}

export function AnnotationTooltip({annotation, onDismiss, onVoiceOver, voiceEnabled = false}: Props) {
  return (
    <View style={styles.container}>
      <View style={styles.handle} />

      <View style={styles.header}>
        <View style={styles.headerLeft}>
          <ValidationBadge status={annotation.validation_status} small />
          <Text style={styles.agent}>{annotation.agent.replace(/_/g, ' ')}</Text>
        </View>
        <TouchableOpacity onPress={onDismiss} hitSlop={{top: 10, right: 10, bottom: 10, left: 10}}>
          <Text style={styles.dismiss}>✕</Text>
        </TouchableOpacity>
      </View>

      <ScrollView style={styles.scroll} showsVerticalScrollIndicator={false}>
        <Text style={styles.tooltipText}>{annotation.tooltip_text}</Text>
        {annotation.advice_line && (
          <View style={styles.adviceLine}>
            <Text style={styles.adviceText}>{annotation.advice_line}</Text>
          </View>
        )}
        <View style={styles.footer}>
          <ConfidenceIndicator confidence={annotation.confidence} compact />
          {annotation.structure_id && (
            <Text style={styles.structureId}>{annotation.structure_id}</Text>
          )}
        </View>
      </ScrollView>

      {voiceEnabled && onVoiceOver && (
        <TouchableOpacity style={styles.voiceBtn} onPress={onVoiceOver}>
          <Text style={styles.voiceBtnText}>▶ Read Aloud</Text>
        </TouchableOpacity>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    backgroundColor: Colors.bgSecondary,
    borderTopLeftRadius: BorderRadius.xl,
    borderTopRightRadius: BorderRadius.xl,
    borderWidth: 1,
    borderColor: Colors.borderMedium,
    padding: Spacing.lg,
    maxHeight: 320,
  },
  handle: {width: 36, height: 4, backgroundColor: Colors.borderMedium, borderRadius: 2, alignSelf: 'center', marginBottom: Spacing.md},
  header: {flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', marginBottom: Spacing.sm},
  headerLeft: {flexDirection: 'row', alignItems: 'center', gap: Spacing.sm},
  agent: {color: Colors.textMuted, fontSize: FontSize.xs, textTransform: 'capitalize'},
  dismiss: {color: Colors.textMuted, fontSize: 16, fontWeight: '700'},
  scroll: {maxHeight: 160},
  tooltipText: {color: Colors.textPrimary, fontSize: FontSize.md, lineHeight: 22},
  adviceLine: {
    marginTop: Spacing.sm,
    backgroundColor: Colors.accentCrimson + '22',
    borderLeftWidth: 3,
    borderLeftColor: Colors.accentCrimson,
    padding: Spacing.sm,
    borderRadius: BorderRadius.sm,
  },
  adviceText: {color: Colors.accentCrimson, fontSize: FontSize.sm, fontWeight: '600'},
  footer: {flexDirection: 'row', alignItems: 'center', gap: Spacing.sm, marginTop: Spacing.md, paddingTop: Spacing.sm, borderTopWidth: 1, borderTopColor: Colors.borderSubtle},
  structureId: {color: Colors.textMuted, fontSize: FontSize.xs},
  voiceBtn: {
    marginTop: Spacing.sm,
    backgroundColor: Colors.bgElevated,
    borderRadius: BorderRadius.md,
    padding: Spacing.md,
    alignItems: 'center',
    borderWidth: 1,
    borderColor: Colors.borderSubtle,
  },
  voiceBtnText: {color: Colors.accentGold, fontSize: FontSize.sm, fontWeight: '700'},
});
