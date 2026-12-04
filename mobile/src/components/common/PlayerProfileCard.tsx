import React from 'react';
import {View, Text, StyleSheet} from 'react-native';
import {Colors, FontSize, Spacing, BorderRadius} from '../../theme';
import {PlayerProfile} from '../../types/api';

interface Props {
  player: PlayerProfile;
  compact?: boolean;
  isDemo?: boolean;
}

export function PlayerProfileCard({player, compact = false, isDemo = false}: Props) {
  return (
    <View style={[styles.card, compact && styles.compact]}>
      <View style={styles.row}>
        <View style={styles.thBadge}>
          <Text style={styles.thText}>TH</Text>
          <Text style={styles.thLevel}>{player.town_hall_level}</Text>
        </View>
        <View style={styles.info}>
          <View style={styles.nameRow}>
            <Text style={styles.name}>{player.name}</Text>
            {isDemo && <Text style={styles.demoTag}>DEMO</Text>}
          </View>
          <Text style={styles.tag}>{player.tag}</Text>
          {!compact && player.clan_name && (
            <Text style={styles.clan}>{player.clan_name}</Text>
          )}
        </View>
        {!compact && (
          <View style={styles.stats}>
            <Text style={styles.statValue}>{player.trophies}</Text>
            <Text style={styles.statLabel}>Trophies</Text>
          </View>
        )}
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
  compact: {padding: Spacing.sm},
  row: {flexDirection: 'row', alignItems: 'center', gap: Spacing.sm},
  thBadge: {
    width: 48, height: 48, borderRadius: BorderRadius.md,
    backgroundColor: Colors.bgSecondary, borderWidth: 1,
    borderColor: Colors.accentCrimson, alignItems: 'center', justifyContent: 'center',
  },
  thText: {color: Colors.accentCrimson, fontSize: 9, fontWeight: '800', letterSpacing: 1},
  thLevel: {color: Colors.textPrimary, fontSize: FontSize.xl, fontWeight: '900', lineHeight: 22},
  info: {flex: 1},
  nameRow: {flexDirection: 'row', alignItems: 'center', gap: Spacing.xs},
  name: {color: Colors.textPrimary, fontSize: FontSize.lg, fontWeight: '800'},
  demoTag: {backgroundColor: '#1A1000', color: Colors.accentGold, fontSize: 9, fontWeight: '800', paddingHorizontal: 4, paddingVertical: 1, borderRadius: 3, letterSpacing: 1},
  tag: {color: Colors.textMuted, fontSize: FontSize.xs, marginTop: 2},
  clan: {color: Colors.textSecondary, fontSize: FontSize.sm, marginTop: 2},
  stats: {alignItems: 'center'},
  statValue: {color: Colors.accentGold, fontSize: FontSize.lg, fontWeight: '800'},
  statLabel: {color: Colors.textMuted, fontSize: FontSize.xs},
});
