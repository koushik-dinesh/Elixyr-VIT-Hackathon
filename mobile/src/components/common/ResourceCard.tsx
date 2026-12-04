import React from 'react';
import {View, Text, StyleSheet} from 'react-native';
import {Colors, FontSize, Spacing, BorderRadius} from '../../theme';

interface Props {
  label: string;
  value?: number | string;
  color?: string;
  icon?: string;
  isStale?: boolean;
  isUnknown?: boolean;
  compact?: boolean;
}

function formatNumber(n: number): string {
  if (n >= 1_000_000) return `${(n / 1_000_000).toFixed(1)}M`;
  if (n >= 1_000) return `${(n / 1_000).toFixed(0)}K`;
  return n.toString();
}

export function ResourceCard({label, value, color = Colors.accentGold, icon, isStale = false, isUnknown = false, compact = false}: Props) {
  const displayValue = isUnknown
    ? '—'
    : typeof value === 'number'
    ? formatNumber(value)
    : value ?? '—';

  return (
    <View style={[styles.card, compact && styles.compact]}>
      <View style={styles.row}>
        {icon && <Text style={styles.icon}>{icon}</Text>}
        <Text style={styles.label}>{label}</Text>
        {isStale && <Text style={styles.staleTag}>stale</Text>}
        {isUnknown && <Text style={styles.unknownTag}>unknown</Text>}
      </View>
      <Text style={[styles.value, {color}]}>{displayValue}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: Colors.bgCard,
    borderRadius: BorderRadius.lg,
    padding: Spacing.md,
    borderWidth: 1,
    borderColor: Colors.borderSubtle,
    flex: 1,
    minWidth: 100,
  },
  compact: {padding: Spacing.sm},
  row: {flexDirection: 'row', alignItems: 'center', gap: 4, marginBottom: Spacing.xs},
  icon: {fontSize: 14},
  label: {color: Colors.textMuted, fontSize: FontSize.xs, flex: 1},
  staleTag: {color: Colors.statusUnresolved, fontSize: 9, fontWeight: '700', backgroundColor: '#2D1A00', paddingHorizontal: 3, borderRadius: 2},
  unknownTag: {color: Colors.textMuted, fontSize: 9, fontWeight: '700', backgroundColor: Colors.bgSecondary, paddingHorizontal: 3, borderRadius: 2},
  value: {fontSize: FontSize.xl, fontWeight: '900'},
});
