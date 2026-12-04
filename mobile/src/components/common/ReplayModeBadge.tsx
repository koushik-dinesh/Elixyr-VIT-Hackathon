import React from 'react';
import {View, Text, StyleSheet} from 'react-native';
import {Colors, FontSize, Spacing, BorderRadius} from '../../theme';

interface Props {
  compact?: boolean;
}

export function ReplayModeBadge({compact = false}: Props) {
  return (
    <View style={[styles.badge, compact && styles.compact]}>
      <Text style={[styles.dot, compact && styles.compactDot]}>▶</Text>
      {!compact && <Text style={styles.label}>REPLAY MODE</Text>}
    </View>
  );
}

const styles = StyleSheet.create({
  badge: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#1A1000',
    borderWidth: 1,
    borderColor: Colors.accentGold,
    borderRadius: BorderRadius.sm,
    paddingHorizontal: Spacing.sm,
    paddingVertical: 3,
    gap: 5,
    alignSelf: 'flex-start',
  },
  compact: {paddingHorizontal: 5, paddingVertical: 2},
  dot: {color: Colors.accentGold, fontSize: 10},
  compactDot: {fontSize: 8},
  label: {color: Colors.accentGold, fontSize: FontSize.xs, fontWeight: '800', letterSpacing: 1},
});
