import React from 'react';
import {View, Text, StyleSheet} from 'react-native';
import {Colors, FontSize, Spacing} from '../../theme';

type ConnectionStatus = 'connected' | 'offline' | 'checking' | 'reconnecting';

interface Props {
  status: ConnectionStatus;
  compact?: boolean;
}

const STATUS_CONFIG: Record<ConnectionStatus, {label: string; color: string}> = {
  connected: {label: 'Connected', color: Colors.statusApproved},
  offline: {label: 'Offline', color: Colors.statusRejected},
  checking: {label: 'Checking…', color: Colors.textMuted},
  reconnecting: {label: 'Reconnecting…', color: Colors.statusUnresolved},
};

export function ConnectionIndicator({status, compact = false}: Props) {
  const cfg = STATUS_CONFIG[status];
  return (
    <View style={styles.row}>
      <View style={[styles.dot, {backgroundColor: cfg.color}]} />
      {!compact && <Text style={[styles.label, {color: cfg.color}]}>{cfg.label}</Text>}
    </View>
  );
}

const styles = StyleSheet.create({
  row: {flexDirection: 'row', alignItems: 'center', gap: Spacing.xs},
  dot: {width: 8, height: 8, borderRadius: 4},
  label: {fontSize: FontSize.xs, fontWeight: '600'},
});
