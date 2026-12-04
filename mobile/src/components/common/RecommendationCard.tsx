import React, {useState} from 'react';
import {View, Text, TouchableOpacity, StyleSheet} from 'react-native';
import {Colors, FontSize, Spacing, BorderRadius} from '../../theme';
import {AnyRecommendation} from '../../types/api';
import {ValidationBadge} from './ValidationBadge';
import {ConfidenceIndicator} from './ConfidenceIndicator';

interface Props {
  recommendation: AnyRecommendation;
  onPress?: () => void;
  isDemo?: boolean;
}

export function RecommendationCard({recommendation: rec, onPress, isDemo = false}: Props) {
  const [expanded, setExpanded] = useState(false);

  const title =
    rec.status === 'approved'
      ? rec.title
      : rec.status === 'rejected'
      ? 'Recommendation Rejected'
      : 'Recommendation Unresolved';

  const bodyText =
    rec.status === 'approved'
      ? rec.summary
      : rec.failure_reason;

  return (
    <TouchableOpacity
      style={[styles.card, rec.status === 'approved' && styles.approvedBorder]}
      onPress={() => { onPress?.(); setExpanded(e => !e); }}
      activeOpacity={0.8}>
      <View style={styles.header}>
        <View style={styles.titleRow}>
          <Text style={styles.title} numberOfLines={2}>{title}</Text>
          {isDemo && <Text style={styles.demoTag}>DEMO</Text>}
        </View>
        <ValidationBadge status={rec.status} small />
      </View>

      <Text style={styles.body} numberOfLines={expanded ? undefined : 2}>{bodyText}</Text>

      {rec.status === 'approved' && (
        <View style={styles.footer}>
          <ConfidenceIndicator confidence={rec.confidence} compact />
          <Text style={styles.agent}>{rec.agent.replace(/_/g, ' ')}</Text>
          {rec.revision_count > 0 && (
            <Text style={styles.revisions}>{rec.revision_count} revision{rec.revision_count > 1 ? 's' : ''}</Text>
          )}
        </View>
      )}

      {expanded && rec.status === 'approved' && rec.action_steps.length > 0 && (
        <View style={styles.steps}>
          {rec.action_steps.map((step, i) => (
            <View key={i} style={styles.stepRow}>
              <Text style={styles.stepNum}>{i + 1}</Text>
              <Text style={styles.stepText}>{step}</Text>
            </View>
          ))}
        </View>
      )}

      {rec.status !== 'approved' && rec.critic_feedback && expanded && (
        <Text style={styles.criticText}>Critic: {rec.critic_feedback}</Text>
      )}
    </TouchableOpacity>
  );
}

const styles = StyleSheet.create({
  card: {backgroundColor: Colors.bgCard, borderRadius: BorderRadius.lg, padding: Spacing.md, borderWidth: 1, borderColor: Colors.borderSubtle, marginBottom: Spacing.sm},
  approvedBorder: {borderColor: '#1A3A1A'},
  header: {flexDirection: 'row', alignItems: 'flex-start', justifyContent: 'space-between', gap: Spacing.sm, marginBottom: Spacing.xs},
  titleRow: {flex: 1, flexDirection: 'row', flexWrap: 'wrap', gap: 4, alignItems: 'flex-start'},
  title: {color: Colors.textPrimary, fontSize: FontSize.md, fontWeight: '700', flex: 1},
  demoTag: {backgroundColor: '#1A1000', color: Colors.accentGold, fontSize: 9, fontWeight: '800', paddingHorizontal: 4, paddingVertical: 1, borderRadius: 3, letterSpacing: 1, alignSelf: 'flex-start'},
  body: {color: Colors.textSecondary, fontSize: FontSize.sm, lineHeight: 20, marginBottom: Spacing.sm},
  footer: {flexDirection: 'row', alignItems: 'center', gap: Spacing.sm},
  agent: {color: Colors.textMuted, fontSize: FontSize.xs, flex: 1, textTransform: 'capitalize'},
  revisions: {color: Colors.textMuted, fontSize: FontSize.xs},
  steps: {borderTopWidth: 1, borderTopColor: Colors.borderSubtle, marginTop: Spacing.sm, paddingTop: Spacing.sm},
  stepRow: {flexDirection: 'row', gap: Spacing.sm, marginBottom: Spacing.xs},
  stepNum: {color: Colors.accentCrimson, fontSize: FontSize.sm, fontWeight: '800', minWidth: 16},
  stepText: {color: Colors.textSecondary, fontSize: FontSize.sm, flex: 1, lineHeight: 18},
  criticText: {borderTopWidth: 1, borderTopColor: Colors.borderSubtle, marginTop: Spacing.sm, paddingTop: Spacing.sm, color: Colors.statusUnresolved, fontSize: FontSize.xs, lineHeight: 18},
});
