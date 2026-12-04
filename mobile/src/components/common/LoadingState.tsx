import React from 'react';
import {View, Text, ActivityIndicator, StyleSheet} from 'react-native';
import {Colors, FontSize, Spacing} from '../../theme';

interface Props {
  message?: string;
  size?: 'small' | 'large';
}

export function LoadingState({message = 'Loading…', size = 'large'}: Props) {
  return (
    <View style={styles.container}>
      <ActivityIndicator size={size} color={Colors.accentCrimson} />
      <Text style={styles.message}>{message}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {flex: 1, alignItems: 'center', justifyContent: 'center', padding: Spacing.xl},
  message: {color: Colors.textMuted, fontSize: FontSize.sm, marginTop: Spacing.md, textAlign: 'center'},
});
