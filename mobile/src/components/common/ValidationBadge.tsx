import React from 'react';
import {View, Text, StyleSheet} from 'react-native';
import {Colors, FontSize, BorderRadius, Spacing} from '../../theme';

type Status = 'approved' | 'rejected' | 'unresolved' | 'in_progress' | 'verified' | 'unverified' | 'disputed';

interface Props {
  status: Status;
  small?: boolean;
}

const STATUS_CONFIG: Record<Status, {label: string; color: string; bg: string}> = {
  approved: {label: 'Approved', color: Colors.statusApproved, bg: '#052E16'},
  rejected: {label: 'Rejected', color: Colors.statusRejected, bg: '#2D0A0A'},
  unresolved: {label: 'Unresolved', color: Colors.statusUnresolved, bg: '#2D1A00'},
  in_progress: {label: 'In Progress', color: Colors.textSecondary, bg: Colors.bgCard},
  verified: {label: 'Verified', color: Colors.statusVerified, bg: '#052E16'},
  unverified: {label: 'Unverified', color: Colors.statusUnverified, bg: '#2D1A00'},
  disputed: {label: 'Disputed', color: Colors.statusDisputed, bg: '#2D0A0A'},
};

export function ValidationBadge({status, small = false}: Props) {
  const cfg = STATUS_CONFIG[status] ?? STATUS_CONFIG.unresolved;
  return (
    <View style={[styles.badge, {backgroundColor: cfg.bg, borderColor: cfg.color}, small && styles.small]}>
      <Text style={[styles.text, {color: cfg.color}, small && styles.smallText]}>{cfg.label}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  badge: {borderRadius: BorderRadius.sm, borderWidth: 1, paddingHorizontal: Spacing.sm, paddingVertical: 3, alignSelf: 'flex-start'},
  text: {fontSize: FontSize.xs, fontWeight: '700', letterSpacing: 0.5},
  small: {paddingHorizontal: 5, paddingVertical: 2},
  smallText: {fontSize: 10},
});
