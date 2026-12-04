import React, {useState} from 'react';
import {View, Text, ScrollView, TouchableOpacity, StyleSheet} from 'react-native';
import {Colors, FontSize, Spacing, BorderRadius} from '../theme';
import {usePlayerStore} from '../store/playerStore';
import {SectionHeader} from '../components/common/SectionHeader';
import {ResourceCard} from '../components/common/ResourceCard';
import {ProgressTimeline} from '../components/common/ProgressTimeline';
import {EmptyState} from '../components/common/EmptyState';
import {ReplayModeBadge} from '../components/common/ReplayModeBadge';
import {DEMO_PLAYER, DEMO_UPGRADES} from '../services/fixtures';

type TabId = 'upgrades' | 'resources' | 'timeline';

export default function VillagePlannerScreen() {
  const player = usePlayerStore(s => s.player);
  const [activeTab, setActiveTab] = useState<TabId>('upgrades');
  const [showDemo, setShowDemo] = useState(false);

  const isDemo = !player || showDemo;
  const displayPlayer = player ?? DEMO_PLAYER;

  const timelineItems = DEMO_UPGRADES.map((u, i) => ({
    id: u.item,
    label: `${u.item} → L${u.to_level}`,
    sublabel: u.days ? `~${u.days} days` : undefined,
    isCompleted: i < 1,
    isCurrent: i === 1,
  }));

  const TABS: {id: TabId; label: string}[] = [
    {id: 'upgrades', label: 'Upgrades'},
    {id: 'resources', label: 'Resources'},
    {id: 'timeline', label: 'Timeline'},
  ];

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <View>
          <Text style={styles.title}>Village Command</Text>
          <Text style={styles.subtitle}>TH{displayPlayer.town_hall_level} · {displayPlayer.name}</Text>
        </View>
        <View style={styles.headerRight}>
          {isDemo && <ReplayModeBadge compact />}
          {!player && !showDemo && (
            <TouchableOpacity onPress={() => setShowDemo(true)} style={styles.demoBtn}>
              <Text style={styles.demoBtnText}>Demo</Text>
            </TouchableOpacity>
          )}
        </View>
      </View>

      <View style={styles.tabs}>
        {TABS.map(tab => (
          <TouchableOpacity
            key={tab.id}
            style={[styles.tab, activeTab === tab.id && styles.tabActive]}
            onPress={() => setActiveTab(tab.id)}>
            <Text style={[styles.tabText, activeTab === tab.id && styles.tabTextActive]}>{tab.label}</Text>
          </TouchableOpacity>
        ))}
      </View>

      <ScrollView contentContainerStyle={styles.scroll} showsVerticalScrollIndicator={false}>
        {activeTab === 'upgrades' && (
          <>
            <SectionHeader title="Economy Agent Recommendations" badge={isDemo ? 'DEMO' : undefined} badgeColor={Colors.accentGold} />
            {(isDemo ? DEMO_UPGRADES : []).length === 0 ? (
              <EmptyState title="No upgrade plan" message="Start a session so the Economy Agent can analyze your village and prioritize upgrades." icon="🏗" />
            ) : (
              DEMO_UPGRADES.map(u => (
                <View key={u.item} style={styles.upgradeCard}>
                  <View style={styles.upgradeHeader}>
                    <Text style={styles.upgradeName}>{u.item}</Text>
                    <View style={[styles.priorityBadge, {backgroundColor: u.priority === 1 ? Colors.accentCrimson + '33' : Colors.bgElevated}]}>
                      <Text style={[styles.priorityText, {color: u.priority === 1 ? Colors.accentCrimson : Colors.textMuted}]}>P{u.priority}</Text>
                    </View>
                  </View>
                  <Text style={styles.upgradeLevel}>→ Level {u.to_level}</Text>
                  <Text style={styles.upgradeReason}>{u.reason}</Text>
                  {(u.gold > 0 || u.elixir > 0) && (
                    <View style={styles.upgradeCosts}>
                      {u.gold > 0 && <Text style={styles.costTag}>Gold: {(u.gold / 1000).toFixed(0)}K</Text>}
                      {u.elixir > 0 && <Text style={styles.costTag}>Elixir: {(u.elixir / 1000000).toFixed(0)}M</Text>}
                      {u.days > 0 && <Text style={styles.costTag}>{u.days}d</Text>}
                    </View>
                  )}
                </View>
              ))
            )}
          </>
        )}

        {activeTab === 'resources' && (
          <>
            <SectionHeader title="Observed Resources" badge="Requires Observer" badgeColor={Colors.textMuted} />
            <View style={styles.resourceGrid}>
              <ResourceCard label="Gold" icon="⚡" isUnknown={!player} color={Colors.accentGold} />
              <ResourceCard label="Elixir" icon="🧪" isUnknown={!player} color="#C084FC" />
            </View>
            <View style={styles.resourceGrid}>
              <ResourceCard label="Dark Elixir" icon="⚫" isUnknown={!player} color="#1D4ED8" />
              <ResourceCard label="Builders" value={displayPlayer.builder_count} icon="🔨" color={Colors.textPrimary} />
            </View>
            <View style={styles.resourceNote}>
              <Text style={styles.resourceNoteText}>Resources are read from the game screen by the Game Observer agent. Start a session to see live values.</Text>
            </View>
          </>
        )}

        {activeTab === 'timeline' && (
          <>
            <SectionHeader title="7-Day Progression Plan" badge={isDemo ? 'DEMO' : undefined} badgeColor={Colors.accentGold} />
            {isDemo ? (
              <ProgressTimeline items={timelineItems} />
            ) : (
              <EmptyState title="No timeline yet" message="The Economy Agent generates a 7-day plan after analyzing your village." icon="📅" />
            )}
          </>
        )}

        {isDemo && (
          <View style={styles.demoNote}>
            <Text style={styles.demoNoteText}>DEMO — Showing sample data. Not real upgrade recommendations.</Text>
          </View>
        )}
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {flex: 1, backgroundColor: Colors.bgPrimary},
  header: {flexDirection: 'row', alignItems: 'flex-start', justifyContent: 'space-between', padding: Spacing.lg, paddingTop: Spacing.xl, borderBottomWidth: 1, borderBottomColor: Colors.borderSubtle},
  title: {color: Colors.textPrimary, fontSize: FontSize.xxl, fontWeight: '900'},
  subtitle: {color: Colors.textMuted, fontSize: FontSize.sm, marginTop: 2},
  headerRight: {flexDirection: 'row', gap: Spacing.sm, alignItems: 'center'},
  demoBtn: {backgroundColor: '#1A1000', borderWidth: 1, borderColor: Colors.accentGold, borderRadius: BorderRadius.sm, paddingHorizontal: Spacing.sm, paddingVertical: 4},
  demoBtnText: {color: Colors.accentGold, fontSize: FontSize.xs, fontWeight: '700'},
  tabs: {flexDirection: 'row', borderBottomWidth: 1, borderBottomColor: Colors.borderSubtle},
  tab: {flex: 1, paddingVertical: Spacing.md, alignItems: 'center'},
  tabActive: {borderBottomWidth: 2, borderBottomColor: Colors.accentCrimson},
  tabText: {color: Colors.textMuted, fontSize: FontSize.sm, fontWeight: '600'},
  tabTextActive: {color: Colors.accentCrimson},
  scroll: {padding: Spacing.lg, paddingBottom: 32},
  upgradeCard: {backgroundColor: Colors.bgCard, borderRadius: BorderRadius.lg, borderWidth: 1, borderColor: Colors.borderSubtle, padding: Spacing.md, marginBottom: Spacing.sm},
  upgradeHeader: {flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', marginBottom: 4},
  upgradeName: {color: Colors.textPrimary, fontSize: FontSize.md, fontWeight: '700'},
  priorityBadge: {borderRadius: BorderRadius.sm, paddingHorizontal: Spacing.xs, paddingVertical: 2},
  priorityText: {fontSize: FontSize.xs, fontWeight: '700', textTransform: 'uppercase'},
  upgradeLevel: {color: Colors.accentCrimson, fontSize: FontSize.sm, fontWeight: '700', marginBottom: 4},
  upgradeReason: {color: Colors.textSecondary, fontSize: FontSize.sm, lineHeight: 18},
  upgradeCosts: {flexDirection: 'row', gap: Spacing.xs, marginTop: Spacing.xs},
  costTag: {backgroundColor: Colors.bgElevated, color: Colors.textMuted, fontSize: FontSize.xs, paddingHorizontal: Spacing.xs, paddingVertical: 2, borderRadius: BorderRadius.sm},
  resourceGrid: {flexDirection: 'row', gap: Spacing.sm, marginBottom: Spacing.sm},
  resourceNote: {backgroundColor: Colors.bgCard, borderRadius: BorderRadius.md, padding: Spacing.sm, borderWidth: 1, borderColor: Colors.borderSubtle, marginTop: Spacing.sm},
  resourceNoteText: {color: Colors.textMuted, fontSize: FontSize.xs, lineHeight: 16},
  demoNote: {backgroundColor: '#1A1000', borderWidth: 1, borderColor: Colors.accentGold + '55', borderRadius: BorderRadius.md, padding: Spacing.sm, marginTop: Spacing.md},
  demoNoteText: {color: Colors.accentGold, fontSize: FontSize.xs, textAlign: 'center'},
});
