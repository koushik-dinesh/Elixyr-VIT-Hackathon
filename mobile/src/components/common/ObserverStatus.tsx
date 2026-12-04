import React from 'react';
import {View, Text, TouchableOpacity, StyleSheet, ActivityIndicator} from 'react-native';
import {Colors, FontSize, Spacing, BorderRadius} from '../../theme';
import {ObserverState} from '../../types/session';

interface Props {
  observer: ObserverState;
  onStart: () => void;
  onStop: () => void;
}

const MODE_LABEL: Record<ObserverState['mode'], string> = {
  stopped: 'Observer Stopped',
  starting: 'Starting…',
  live: 'Observing Live',
  replay: 'Replay Mode Active',
  error: 'Observer Error',
};

const MODE_COLOR: Record<ObserverState['mode'], string> = {
  stopped: Colors.textMuted,
  starting: Colors.statusUnresolved,
  live: Colors.statusApproved,
  replay: Colors.accentGold,
  error: Colors.statusRejected,
};

export function ObserverStatus({observer, onStart, onStop}: Props) {
  const color = MODE_COLOR[observer.mode];
  const isRunning = observer.mode === 'live' || observer.mode === 'replay';
  const isStarting = observer.mode === 'starting';

  return (
    <View style={styles.card}>
      <View style={styles.row}>
        {isStarting ? (
          <ActivityIndicator size="small" color={Colors.statusUnresolved} />
        ) : (
          <View style={[styles.dot, {backgroundColor: color}]} />
        )}
        <View style={styles.info}>
          <Text style={[styles.modeLabel, {color}]}>{MODE_LABEL[observer.mode]}</Text>
          {isRunning && (
            <Text style={styles.frames}>{observer.frames_captured} frames captured</Text>
          )}
          {observer.error_message && (
            <Text style={styles.error}>{observer.error_message}</Text>
          )}
        </View>
        {!isRunning && !isStarting ? (
          <TouchableOpacity style={styles.startBtn} onPress={onStart}>
            <Text style={styles.startBtnText}>Start</Text>
          </TouchableOpacity>
        ) : isRunning ? (
          <TouchableOpacity style={styles.stopBtn} onPress={onStop}>
            <Text style={styles.stopBtnText}>Stop</Text>
          </TouchableOpacity>
        ) : null}
      </View>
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
  },
  row: {flexDirection: 'row', alignItems: 'center', gap: Spacing.sm},
  dot: {width: 10, height: 10, borderRadius: 5, flexShrink: 0},
  info: {flex: 1},
  modeLabel: {fontSize: FontSize.md, fontWeight: '700'},
  frames: {fontSize: FontSize.xs, color: Colors.textMuted, marginTop: 2},
  error: {fontSize: FontSize.xs, color: Colors.statusRejected, marginTop: 2},
  startBtn: {backgroundColor: Colors.accentCrimson, borderRadius: BorderRadius.sm, paddingHorizontal: Spacing.md, paddingVertical: Spacing.xs},
  startBtnText: {color: Colors.textPrimary, fontSize: FontSize.sm, fontWeight: '700'},
  stopBtn: {backgroundColor: Colors.bgSecondary, borderRadius: BorderRadius.sm, borderWidth: 1, borderColor: Colors.borderSubtle, paddingHorizontal: Spacing.md, paddingVertical: Spacing.xs},
  stopBtnText: {color: Colors.statusRejected, fontSize: FontSize.sm, fontWeight: '700'},
});
