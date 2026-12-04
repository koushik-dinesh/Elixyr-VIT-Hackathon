import React from 'react';
import {View, Text, TouchableOpacity, StyleSheet} from 'react-native';
import {Colors, FontSize, Spacing, BorderRadius} from '../../theme';

interface Props {
  title?: string;
  message: string;
  onRetry?: () => void;
  retryLabel?: string;
}

export function ErrorState({title = 'Something went wrong', message, onRetry, retryLabel = 'Retry'}: Props) {
  return (
    <View style={styles.container}>
      <Text style={styles.icon}>!</Text>
      <Text style={styles.title}>{title}</Text>
      <Text style={styles.message}>{message}</Text>
      {onRetry && (
        <TouchableOpacity style={styles.retryBtn} onPress={onRetry}>
          <Text style={styles.retryText}>{retryLabel}</Text>
        </TouchableOpacity>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {flex: 1, alignItems: 'center', justifyContent: 'center', padding: Spacing.xl},
  icon: {width: 48, height: 48, borderRadius: 24, backgroundColor: Colors.statusRejected, color: Colors.textPrimary, fontSize: 24, fontWeight: '900', textAlign: 'center', lineHeight: 48, marginBottom: Spacing.md},
  title: {color: Colors.textPrimary, fontSize: FontSize.lg, fontWeight: '700', marginBottom: Spacing.sm, textAlign: 'center'},
  message: {color: Colors.textMuted, fontSize: FontSize.sm, textAlign: 'center', lineHeight: 20, marginBottom: Spacing.lg},
  retryBtn: {backgroundColor: Colors.accentCrimson, borderRadius: BorderRadius.md, paddingHorizontal: Spacing.lg, paddingVertical: Spacing.sm},
  retryText: {color: Colors.textPrimary, fontSize: FontSize.md, fontWeight: '700'},
});
