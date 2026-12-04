import React from 'react';
import {View, Text, StyleSheet} from 'react-native';
import {Colors, FontSize, Spacing, BorderRadius} from '../../theme';

interface Props {
  title: string;
  description: string;
  type?: 'conflict' | 'warning' | 'info';
}

const TYPE_CONFIG = {
  conflict: {color: Colors.statusRejected, bg: '#2D0A0A', icon: '⚠'},
  warning: {color: Colors.statusUnresolved, bg: '#2D1A00', icon: '!'},
  info: {color: Colors.textSecondary, bg: Colors.bgCard, icon: 'i'},
};

export function ConflictWarning({title, description, type = 'conflict'}: Props) {
  const cfg = TYPE_CONFIG[type];
  return (
    <View style={[styles.card, {backgroundColor: cfg.bg, borderColor: cfg.color}]}>
      <View style={styles.row}>
        <Text style={[styles.icon, {color: cfg.color}]}>{cfg.icon}</Text>
        <View style={styles.content}>
          <Text style={[styles.title, {color: cfg.color}]}>{title}</Text>
          <Text style={styles.desc}>{description}</Text>
        </View>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  card: {borderRadius: BorderRadius.md, padding: Spacing.md, borderWidth: 1, marginBottom: Spacing.sm},
  row: {flexDirection: 'row', gap: Spacing.sm},
  icon: {fontSize: 16, fontWeight: '900', paddingTop: 1},
  content: {flex: 1},
  title: {fontSize: FontSize.sm, fontWeight: '700', marginBottom: 2},
  desc: {color: Colors.textSecondary, fontSize: FontSize.xs, lineHeight: 16},
});
