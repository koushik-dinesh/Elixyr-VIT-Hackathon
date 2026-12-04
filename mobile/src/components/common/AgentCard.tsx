import React, {useState} from 'react';
import {View, Text, TouchableOpacity, StyleSheet} from 'react-native';
import {Colors, FontSize, Spacing, BorderRadius} from '../../theme';
import {AgentInfo, AgentState, AgentActivityRecord, AgentName} from '../../types/agents';
import {AgentStatusIndicator} from './AgentStatusIndicator';

interface Props {
  info: AgentInfo & {id?: AgentName};
  state: AgentState;
  recentActivity?: AgentActivityRecord[];
  expanded?: boolean;
  onPress?: () => void;
}

export function AgentCard({info, state, recentActivity = [], onPress}: Props) {
  const [open, setOpen] = useState(false);

  return (
    <TouchableOpacity
      style={[styles.card, state.status === 'running' && styles.runningBorder]}
      onPress={() => { setOpen(o => !o); onPress?.(); }}
      activeOpacity={0.8}>
      <View style={styles.header}>
        <View style={styles.nameCol}>
          <Text style={styles.name}>{info.display_name}</Text>
          <Text style={styles.activation}>{info.activation}</Text>
        </View>
        <AgentStatusIndicator status={state.status} />
      </View>

      {open && (
        <View style={styles.detail}>
          <Text style={styles.description}>{info.short_description}</Text>
          {state.last_output_summary && (
            <Text style={styles.output}>Last output: {state.last_output_summary}</Text>
          )}
          {recentActivity.slice(0, 3).map(a => (
            <View key={a.id} style={styles.activityRow}>
              <Text style={styles.activityTime}>
                {new Date(a.timestamp).toLocaleTimeString()}
              </Text>
              <Text style={styles.activityText} numberOfLines={1}>{a.action}</Text>
              {a.duration_ms && (
                <Text style={styles.duration}>{a.duration_ms}ms</Text>
              )}
            </View>
          ))}
        </View>
      )}
    </TouchableOpacity>
  );
}

const styles = StyleSheet.create({
  card: {backgroundColor: Colors.bgCard, borderRadius: BorderRadius.lg, padding: Spacing.md, borderWidth: 1, borderColor: Colors.borderSubtle, marginBottom: Spacing.sm},
  runningBorder: {borderColor: Colors.accentCrimson},
  header: {flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between'},
  nameCol: {flex: 1},
  name: {color: Colors.textPrimary, fontSize: FontSize.md, fontWeight: '700'},
  activation: {color: Colors.textMuted, fontSize: FontSize.xs, marginTop: 2},
  detail: {borderTopWidth: 1, borderTopColor: Colors.borderSubtle, marginTop: Spacing.sm, paddingTop: Spacing.sm},
  description: {color: Colors.textSecondary, fontSize: FontSize.sm, lineHeight: 18, marginBottom: Spacing.sm},
  output: {color: Colors.textMuted, fontSize: FontSize.xs, lineHeight: 16, marginBottom: Spacing.sm, fontStyle: 'italic'},
  activityRow: {flexDirection: 'row', gap: Spacing.xs, marginBottom: 4, alignItems: 'center'},
  activityTime: {color: Colors.textMuted, fontSize: 10, minWidth: 60},
  activityText: {color: Colors.textSecondary, fontSize: FontSize.xs, flex: 1},
  duration: {color: Colors.textMuted, fontSize: 10},
});
