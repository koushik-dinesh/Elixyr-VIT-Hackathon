import React from 'react';
import {View, Text, StyleSheet} from 'react-native';
import {Colors, FontSize, Spacing} from '../../theme';
import {AgentStatus} from '../../types/agents';

interface Props {
  status: AgentStatus;
  compact?: boolean;
}

const STATUS_CONFIG: Record<AgentStatus, {color: string; label: string; pulse?: boolean}> = {
  idle: {color: Colors.textMuted, label: 'Idle'},
  running: {color: Colors.accentCrimson, label: 'Running', pulse: true},
  completed: {color: Colors.statusApproved, label: 'Done'},
  error: {color: Colors.statusRejected, label: 'Error'},
  waiting: {color: Colors.statusUnresolved, label: 'Waiting'},
};

export function AgentStatusIndicator({status, compact = false}: Props) {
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
  label: {fontSize: FontSize.xs, fontWeight: '700'},
});
