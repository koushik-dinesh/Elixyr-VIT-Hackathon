import React, {useState} from 'react';
import {View, Text, ScrollView, TouchableOpacity, StyleSheet} from 'react-native';
import {Colors, FontSize, Spacing, BorderRadius} from '../theme';
import {usePlayerStore} from '../store/playerStore';
import {SectionHeader} from '../components/common/SectionHeader';
import {EmptyState} from '../components/common/EmptyState';
import {DEMO_BATTLE_HISTORY} from '../services/fixtures';

export default function PerformanceCentreScreen() {
  const player = usePlayerStore(s => s.player);
  const [showDemo, setShowDemo] = useState(false);

  const battles = showDemo ? DEMO_BATTLE_HISTORY : [];
  const totalWins = battles.filter(b => b.stars >= 2).length;
  const avgStars = battles.length > 0 ? (battles.reduce((s, b) => s + b.stars, 0) / battles.length).toFixed(1) : '—';

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>Performance</Text>
        {!player && !showDemo && (
          <TouchableOpacity style={styles.demoBtn} onPress={() => setShowDemo(true)}>
            <Text style={styles.demoBtnText}>Demo</Text>
          </TouchableOpacity>
        )}
      </View>

      <ScrollView contentContainerStyle={styles.scroll} showsVerticalScrollIndicator={false}>
        {showDemo && (
          <View style={styles.demoBanner}>
            <Text style={styles.demoBannerText}>DEMO — Pre-recorded battle history. Not real performance data.</Text>
          </View>
        )}

        <View style={styles.statRow}>
          {[
            {label: 'Battles', value: battles.length.toString()},
            {label: 'Wins (2+⭐)', value: totalWins.toString()},
            {label: 'Avg Stars', value: avgStars},
          ].map(stat => (
            <View key={stat.label} style={styles.statCard}>
              <Text style={styles.statValue}>{stat.value}</Text>
              <Text style={styles.statLabel}>{stat.label}</Text>
            </View>
          ))}
        </View>

        <SectionHeader title="Battle History" badge={showDemo ? 'DEMO' : undefined} badgeColor={Colors.accentGold} />

        {battles.length === 0 ? (
          <EmptyState
            title="No battle history"
            message="The Performance Analyst will record results here after your first battle session."
            icon="📊"
          />
        ) : (
          battles.map(battle => (
            <View key={battle.id} style={styles.battleCard}>
              <View style={styles.battleHeader}>
                <View>
                  <Text style={styles.battleVs}>vs {battle.enemy_name}</Text>
                  <Text style={styles.battleDate}>{battle.date}</Text>
                </View>
                <View style={styles.battleStars}>
                  {[1, 2, 3].map(s => (
                    <Text key={s} style={[styles.star, {opacity: s <= battle.stars ? 1 : 0.2}]}>⭐</Text>
                  ))}
                </View>
              </View>

              <View style={styles.battleDetails}>
                <Text style={styles.battleDetail}>{battle.destruction}% destruction · {battle.army}</Text>
                <Text style={styles.battleType}>{battle.was_war ? 'War attack' : 'Multiplayer'}</Text>
              </View>
            </View>
          ))
        )}

        <View style={styles.analystNote}>
          <Text style={styles.analystNoteTitle}>Performance Analyst</Text>
          <Text style={styles.analystNoteText}>
            After each battle, the Performance Analyst shares insights with both the Battle Tactician and Economy Agent, refining recommendations over time.
          </Text>
        </View>
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {flex: 1, backgroundColor: Colors.bgPrimary},
  header: {flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', padding: Spacing.lg, paddingTop: Spacing.xl, borderBottomWidth: 1, borderBottomColor: Colors.borderSubtle},
  title: {color: Colors.textPrimary, fontSize: FontSize.xxl, fontWeight: '900'},
  demoBtn: {backgroundColor: '#1A1000', borderWidth: 1, borderColor: Colors.accentGold, borderRadius: BorderRadius.sm, paddingHorizontal: Spacing.sm, paddingVertical: 4},
  demoBtnText: {color: Colors.accentGold, fontSize: FontSize.xs, fontWeight: '700'},
  scroll: {padding: Spacing.lg, paddingBottom: 32},
  demoBanner: {backgroundColor: '#1A1000', borderWidth: 1, borderColor: Colors.accentGold + '55', borderRadius: BorderRadius.md, padding: Spacing.sm, marginBottom: Spacing.md},
  demoBannerText: {color: Colors.accentGold, fontSize: FontSize.xs, textAlign: 'center'},
  statRow: {flexDirection: 'row', gap: Spacing.sm, marginBottom: Spacing.lg},
  statCard: {flex: 1, backgroundColor: Colors.bgCard, borderRadius: BorderRadius.lg, borderWidth: 1, borderColor: Colors.borderSubtle, padding: Spacing.md, alignItems: 'center'},
  statValue: {color: Colors.accentGold, fontSize: FontSize.xxl, fontWeight: '900'},
  statLabel: {color: Colors.textMuted, fontSize: FontSize.xs, marginTop: 2},
  battleCard: {backgroundColor: Colors.bgCard, borderRadius: BorderRadius.lg, borderWidth: 1, borderColor: Colors.borderSubtle, padding: Spacing.md, marginBottom: Spacing.sm},
  battleHeader: {flexDirection: 'row', alignItems: 'flex-start', justifyContent: 'space-between', marginBottom: Spacing.sm},
  battleVs: {color: Colors.textPrimary, fontSize: FontSize.md, fontWeight: '700'},
  battleDate: {color: Colors.textMuted, fontSize: FontSize.xs, marginTop: 2},
  battleStars: {flexDirection: 'row', gap: 2},
  star: {fontSize: 14},
  battleDetails: {gap: 2},
  battleDetail: {color: Colors.textSecondary, fontSize: FontSize.sm},
  battleType: {color: Colors.textMuted, fontSize: FontSize.xs},
  analystNote: {backgroundColor: Colors.bgCard, borderRadius: BorderRadius.lg, borderWidth: 1, borderColor: Colors.borderSubtle, padding: Spacing.md, marginTop: Spacing.md},
  analystNoteTitle: {color: Colors.textSecondary, fontSize: FontSize.xs, fontWeight: '700', letterSpacing: 1, textTransform: 'uppercase', marginBottom: 4},
  analystNoteText: {color: Colors.textMuted, fontSize: FontSize.xs, lineHeight: 18},
});
