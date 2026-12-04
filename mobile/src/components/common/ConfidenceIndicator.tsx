import React from 'react';
import {View, Text, StyleSheet} from 'react-native';
import {Colors, FontSize, Spacing} from '../../theme';

interface Props {
  confidence: number; // 0.0–1.0
  showLabel?: boolean;
  compact?: boolean;
}

function confidenceColor(c: number): string {
  if (c >= 0.8) return Colors.statusApproved;
  if (c >= 0.6) return Colors.statusUnresolved;
  return Colors.statusRejected;
}

export function ConfidenceIndicator({confidence, showLabel = true, compact = false}: Props) {
  const pct = Math.round(confidence * 100);
  const color = confidenceColor(confidence);
  const filled = Math.round(confidence * 10);

  return (
    <View style={[styles.row, compact && styles.compact]}>
      <View style={styles.barContainer}>
        {Array.from({length: 10}).map((_, i) => (
          <View
            key={i}
            style={[styles.bar, {backgroundColor: i < filled ? color : Colors.borderSubtle}]}
          />
        ))}
      </View>
      {showLabel && (
        <Text style={[styles.label, {color}]}>{pct}%</Text>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  row: {flexDirection: 'row', alignItems: 'center', gap: Spacing.xs},
  compact: {gap: 2},
  barContainer: {flexDirection: 'row', gap: 2},
  bar: {width: 6, height: 12, borderRadius: 1},
  label: {fontSize: FontSize.xs, fontWeight: '700', minWidth: 32},
});
