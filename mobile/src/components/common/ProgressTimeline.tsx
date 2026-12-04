import React from 'react';
import {View, Text, StyleSheet, ScrollView} from 'react-native';
import {Colors, FontSize, Spacing, BorderRadius} from '../../theme';

export interface TimelineItem {
  id: string;
  label: string;
  sublabel?: string;
  date?: string;
  color?: string;
  isCompleted?: boolean;
  isCurrent?: boolean;
}

interface Props {
  items: TimelineItem[];
  horizontal?: boolean;
}

export function ProgressTimeline({items, horizontal = false}: Props) {
  if (horizontal) {
    return (
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.hContainer}>
        {items.map((item, i) => (
          <View key={item.id} style={styles.hItem}>
            <View style={[styles.hDot, {
              backgroundColor: item.isCurrent ? Colors.accentCrimson : item.isCompleted ? Colors.statusApproved : Colors.borderSubtle,
              borderColor: item.isCurrent ? Colors.accentCrimson : item.isCompleted ? Colors.statusApproved : Colors.borderSubtle,
            }]} />
            {i < items.length - 1 && <View style={styles.hLine} />}
            <Text style={[styles.hLabel, item.isCurrent && {color: Colors.textPrimary}]} numberOfLines={2}>{item.label}</Text>
            {item.date && <Text style={styles.hDate}>{item.date}</Text>}
          </View>
        ))}
      </ScrollView>
    );
  }

  return (
    <View style={styles.vContainer}>
      {items.map((item, i) => (
        <View key={item.id} style={styles.vRow}>
          <View style={styles.vTrack}>
            <View style={[styles.vDot, {
              backgroundColor: item.isCurrent ? Colors.accentCrimson : item.isCompleted ? Colors.statusApproved : Colors.bgCard,
              borderColor: item.isCurrent ? Colors.accentCrimson : item.isCompleted ? Colors.statusApproved : Colors.borderSubtle,
            }]} />
            {i < items.length - 1 && <View style={styles.vLine} />}
          </View>
          <View style={styles.vContent}>
            <Text style={[styles.vLabel, item.isCurrent && {color: Colors.textPrimary, fontWeight: '700'}]}>{item.label}</Text>
            {item.sublabel && <Text style={styles.vSublabel}>{item.sublabel}</Text>}
            {item.date && <Text style={styles.vDate}>{item.date}</Text>}
          </View>
        </View>
      ))}
    </View>
  );
}

const styles = StyleSheet.create({
  hContainer: {paddingVertical: Spacing.sm, gap: 0},
  hItem: {alignItems: 'center', width: 80, marginRight: 8, position: 'relative'},
  hDot: {width: 12, height: 12, borderRadius: 6, borderWidth: 2, marginBottom: 4, zIndex: 1},
  hLine: {position: 'absolute', top: 5, left: '50%', width: 80, height: 2, backgroundColor: Colors.borderSubtle},
  hLabel: {color: Colors.textMuted, fontSize: 10, textAlign: 'center', lineHeight: 13},
  hDate: {color: Colors.accentGold, fontSize: 9, marginTop: 2},
  vContainer: {},
  vRow: {flexDirection: 'row', marginBottom: 0},
  vTrack: {width: 24, alignItems: 'center'},
  vDot: {width: 10, height: 10, borderRadius: 5, borderWidth: 2, marginTop: 4, zIndex: 1},
  vLine: {flex: 1, width: 2, backgroundColor: Colors.borderSubtle, minHeight: 20},
  vContent: {flex: 1, paddingLeft: Spacing.sm, paddingBottom: Spacing.md},
  vLabel: {color: Colors.textSecondary, fontSize: FontSize.sm},
  vSublabel: {color: Colors.textMuted, fontSize: FontSize.xs, marginTop: 2},
  vDate: {color: Colors.accentGold, fontSize: FontSize.xs, marginTop: 2},
});
