import React from 'react';
import {View, Text, StyleSheet, TouchableOpacity} from 'react-native';
import {Colors, FontSize, Spacing, BorderRadius} from '../../theme';

interface Props {
  advice: string;
  isDemo?: boolean;
  isReplay?: boolean;
  onDismiss?: () => void;
}

export function AdviceBanner({advice, isDemo = false, isReplay = false, onDismiss}: Props) {
  return (
    <View style={styles.banner}>
      <View style={styles.indicator} />
      <Text style={styles.text} numberOfLines={2}>{advice}</Text>
      <View style={styles.tags}>
        {isDemo && <Text style={styles.demoTag}>DEMO</Text>}
        {isReplay && <Text style={styles.replayTag}>REPLAY</Text>}
      </View>
      {onDismiss && (
        <TouchableOpacity onPress={onDismiss} hitSlop={{top: 8, right: 8, bottom: 8, left: 8}}>
          <Text style={styles.dismissText}>✕</Text>
        </TouchableOpacity>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  banner: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: Colors.bgSecondary,
    borderWidth: 1,
    borderColor: Colors.accentCrimson + '55',
    borderRadius: BorderRadius.lg,
    padding: Spacing.md,
    gap: Spacing.sm,
  },
  indicator: {
    width: 4,
    height: 32,
    backgroundColor: Colors.accentCrimson,
    borderRadius: 2,
    flexShrink: 0,
  },
  text: {
    flex: 1,
    color: Colors.textPrimary,
    fontSize: FontSize.sm,
    lineHeight: 18,
  },
  tags: {flexDirection: 'row', gap: 4, flexShrink: 0},
  demoTag: {backgroundColor: '#1A1000', color: Colors.accentGold, fontSize: 9, fontWeight: '800', paddingHorizontal: 4, paddingVertical: 1, borderRadius: 3, letterSpacing: 1},
  replayTag: {backgroundColor: '#1A1000', color: Colors.accentGold, fontSize: 9, fontWeight: '800', paddingHorizontal: 4, paddingVertical: 1, borderRadius: 3, letterSpacing: 1},
  dismissText: {color: Colors.textMuted, fontSize: 14},
});
