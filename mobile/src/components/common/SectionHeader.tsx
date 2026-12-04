import React from 'react';
import {View, Text, TouchableOpacity, StyleSheet} from 'react-native';
import {Colors, FontSize, Spacing} from '../../theme';

interface Props {
  title: string;
  action?: string;
  onAction?: () => void;
  badge?: string;
  badgeColor?: string;
}

export function SectionHeader({title, action, onAction, badge, badgeColor = Colors.accentCrimson}: Props) {
  return (
    <View style={styles.row}>
      <Text style={styles.title}>{title}</Text>
      {badge && (
        <View style={[styles.badge, {backgroundColor: badgeColor + '22', borderColor: badgeColor}]}>
          <Text style={[styles.badgeText, {color: badgeColor}]}>{badge}</Text>
        </View>
      )}
      <View style={styles.spacer} />
      {action && onAction && (
        <TouchableOpacity onPress={onAction}>
          <Text style={styles.action}>{action}</Text>
        </TouchableOpacity>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  row: {flexDirection: 'row', alignItems: 'center', marginBottom: Spacing.sm, gap: Spacing.xs},
  title: {color: Colors.textSecondary, fontSize: FontSize.xs, fontWeight: '700', letterSpacing: 1, textTransform: 'uppercase'},
  badge: {borderWidth: 1, borderRadius: 3, paddingHorizontal: 5, paddingVertical: 1},
  badgeText: {fontSize: 9, fontWeight: '800'},
  spacer: {flex: 1},
  action: {color: Colors.accentCrimson, fontSize: FontSize.xs, fontWeight: '700'},
});
