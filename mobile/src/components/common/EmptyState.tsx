import React from 'react';
import {View, Text, StyleSheet} from 'react-native';
import {Colors, FontSize, Spacing} from '../../theme';

interface Props {
  title: string;
  message: string;
  icon?: string;
}

export function EmptyState({title, message, icon = '◯'}: Props) {
  return (
    <View style={styles.container}>
      <Text style={styles.icon}>{icon}</Text>
      <Text style={styles.title}>{title}</Text>
      <Text style={styles.message}>{message}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {flex: 1, alignItems: 'center', justifyContent: 'center', padding: Spacing.xl},
  icon: {fontSize: 40, marginBottom: Spacing.md, opacity: 0.3},
  title: {color: Colors.textPrimary, fontSize: FontSize.lg, fontWeight: '700', marginBottom: Spacing.sm, textAlign: 'center'},
  message: {color: Colors.textMuted, fontSize: FontSize.sm, textAlign: 'center', lineHeight: 20},
});
