import React, {useEffect, useState} from 'react';
import {View, Text, ScrollView, TouchableOpacity, StyleSheet} from 'react-native';
import {NativeStackNavigationProp} from '@react-navigation/native-stack';
import {Colors, FontSize, Spacing, BorderRadius} from '../theme';
import {checkHealth} from '../services/api';
import {usePlayerStore} from '../store/playerStore';
import {useSessionStore} from '../store/sessionStore';
import {useAgentStore} from '../store/agentStore';
import {useRecommendationStore} from '../store/recommendationStore';
import {useSettingsStore} from '../store/settingsStore';
import {useObserverStore} from '../store/observerStore';
import {PlayerProfileCard} from '../components/common/PlayerProfileCard';
import {ConnectionIndicator} from '../components/common/ConnectionIndicator';
import {ReplayModeBadge} from '../components/common/ReplayModeBadge';
import {AgentStatusIndicator} from '../components/common/AgentStatusIndicator';
import {RecommendationCard} from '../components/common/RecommendationCard';
import {SectionHeader} from '../components/common/SectionHeader';
import {LoadingState} from '../components/common/LoadingState';
import {DEMO_PLAYER, DEMO_APPROVED_REC, DEMO_AGENT_ACTIVITY} from '../services/fixtures';
import {RootStackParamList} from '../navigation';

type Props = {
  navigation: NativeStackNavigationProp<RootStackParamList, 'Main'>;
};

type ConnectionStatus = 'checking' | 'connected' | 'offline';

export default function HomeScreen({navigation}: Props) {
  const [connStatus, setConnStatus] = useState<ConnectionStatus>('checking');
  const player = usePlayerStore(s => s.player);
  const observer = useSessionStore(s => s.observer);
  const agents = useAgentStore(s => s.agents);
  const latestRec = useRecommendationStore(s => s.latestRecommendation);
  const replayMode = useSettingsStore(s => s.replayMode);
  const observerStatus = useObserverStore(s => s.observerStatus);
  const currentObservation = useObserverStore(s => s.currentObservation);

  const [showDemo, setShowDemo] = useState(false);
  const displayPlayer = player ?? (showDemo ? DEMO_PLAYER : null);
  const displayRec = latestRec ?? (showDemo ? DEMO_APPROVED_REC : null);

  const runningAgents = Object.values(agents).filter(a => a.status === 'running').length;
  const completedAgents = Object.values(agents).filter(a => a.status === 'completed').length;

  const checkBackend = async () => {
    setConnStatus('checking');
    try {
      await checkHealth();
      setConnStatus('connected');
    } catch {
      setConnStatus('offline');
    }
  };

  useEffect(() => {
    checkBackend();
  }, []);

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <View>
          <Text style={styles.logoText}>ELIXYR</Text>
          <Text style={styles.logoSub}>AI War Room</Text>
        </View>
        <View style={styles.headerRight}>
          {replayMode && <ReplayModeBadge compact />}
          <TouchableOpacity onPress={() => navigation.navigate('Settings')} style={styles.settingsBtn}>
            <Text style={styles.settingsBtnText}>⚙</Text>
          </TouchableOpacity>
        </View>
      </View>

      <ScrollView contentContainerStyle={styles.scroll} showsVerticalScrollIndicator={false}>
        <View style={styles.statusRow}>
          <ConnectionIndicator status={connStatus} />
          {connStatus === 'offline' && (
            <TouchableOpacity onPress={checkBackend} style={styles.retryLink}>
              <Text style={styles.retryLinkText}>Retry</Text>
            </TouchableOpacity>
          )}
        </View>

        {displayPlayer ? (
          <PlayerProfileCard player={displayPlayer} isDemo={showDemo} />
        ) : (
          <View style={styles.noPlayerCard}>
            <Text style={styles.noPlayerTitle}>No player connected</Text>
            <Text style={styles.noPlayerText}>Connect your Clash of Clans account to unlock personalized AI intelligence.</Text>
            <View style={styles.noPlayerButtons}>
              <TouchableOpacity style={styles.connectBtn} onPress={() => navigation.navigate('OnboardingTag')}>
                <Text style={styles.connectBtnText}>Connect Account</Text>
              </TouchableOpacity>
              <TouchableOpacity style={styles.demoBtn} onPress={() => setShowDemo(true)}>
                <Text style={styles.demoBtnText}>Load Demo</Text>
              </TouchableOpacity>
            </View>
          </View>
        )}

        <View style={styles.agentSummaryCard}>
          <SectionHeader title="Agent Pipeline" />
          <View style={styles.agentSummaryRow}>
            <View style={styles.agentStat}>
              <Text style={styles.agentStatValue}>{runningAgents}</Text>
              <Text style={styles.agentStatLabel}>Running</Text>
            </View>
            <View style={styles.agentStat}>
              <Text style={[styles.agentStatValue, {color: Colors.statusApproved}]}>{completedAgents}</Text>
              <Text style={styles.agentStatLabel}>Completed</Text>
            </View>
            <View style={styles.agentStat}>
              <Text style={styles.agentStatValue}>9</Text>
              <Text style={styles.agentStatLabel}>Total</Text>
            </View>
          </View>
          <View style={styles.agentDotRow}>
            {(['game_observer', 'orchestrator', 'scout', 'battle_tactician', 'critic', 'live_guidance', 'upgrade_economy', 'performance_analyst', 'chief_reviewer'] as const).map(id => (
              <AgentStatusIndicator key={id} status={agents[id].status} compact />
            ))}
          </View>
        </View>

        {displayRec && (
          <>
            <SectionHeader title="Latest Intelligence" badge={showDemo ? 'DEMO' : undefined} badgeColor={Colors.accentGold} />
            <RecommendationCard recommendation={displayRec} isDemo={showDemo} />
          </>
        )}

        <View style={styles.quickActions}>
          <SectionHeader title="Quick Access" />
          <View style={styles.actionGrid}>
            {[
              {label: 'War Room', icon: '⚔', onPress: () => navigation.navigate('Main')},
              {label: 'Live Guidance', icon: '◉', onPress: () => navigation.navigate('LiveGuidance')},
              {label: 'Village', icon: '🏘', onPress: () => navigation.navigate('Main')},
              {label: 'What-If', icon: '⚡', onPress: () => navigation.navigate('WhatIfSimulator')},
            ].map(action => (
              <TouchableOpacity key={action.label} style={styles.actionCard} onPress={action.onPress}>
                <Text style={styles.actionIcon}>{action.icon}</Text>
                <Text style={styles.actionLabel}>{action.label}</Text>
              </TouchableOpacity>
            ))}
          </View>
        </View>

        {/* Observer status panel */}
        <View style={styles.observerCard}>
          <SectionHeader title="Observer" />
          <View style={styles.observerRow}>
            <View style={[styles.observerDot, {backgroundColor: observerStatus.is_running ? '#22C55E' : '#666666'}]} />
            <Text style={styles.observerText}>
              {observerStatus.is_running
                ? `Active — ${observerStatus.current_screen}${observerStatus.is_replay ? ' [REPLAY]' : ''}`
                : 'Inactive'}
            </Text>
          </View>
          {observerStatus.frames_processed > 0 && (
            <Text style={styles.observerSubText}>
              {observerStatus.frames_processed} frames processed
              {currentObservation && ` · confidence ${(currentObservation.confidence * 100).toFixed(0)}%`}
            </Text>
          )}
          {observerStatus.is_running && observerStatus.is_replay && (
            <View style={styles.replayBadge}>
              <Text style={styles.replayBadgeText}>REPLAY MODE — Demo data only</Text>
            </View>
          )}
        </View>

        {showDemo && (
          <View style={styles.demoNote}>
            <Text style={styles.demoNoteText}>DEMO MODE — Showing sample data. Not real player data or AI intelligence.</Text>
          </View>
        )}

        <View style={styles.systemNote}>
          <Text style={styles.systemNoteText}>
            9 agents activate automatically once a game session is running. Zero manual prompting required.
          </Text>
        </View>
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {flex: 1, backgroundColor: Colors.bgPrimary},
  header: {flexDirection: 'row', alignItems: 'flex-start', justifyContent: 'space-between', padding: Spacing.lg, paddingTop: Spacing.xl, borderBottomWidth: 1, borderBottomColor: Colors.borderSubtle},
  logoText: {color: Colors.accentCrimson, fontSize: FontSize.xxxl, fontWeight: '900', letterSpacing: 4},
  logoSub: {color: Colors.textMuted, fontSize: FontSize.xs, letterSpacing: 2, marginTop: 2},
  headerRight: {flexDirection: 'row', alignItems: 'center', gap: Spacing.sm},
  settingsBtn: {padding: Spacing.xs},
  settingsBtnText: {fontSize: 20, color: Colors.textMuted},
  scroll: {padding: Spacing.lg, paddingBottom: 32, gap: Spacing.md},
  statusRow: {flexDirection: 'row', alignItems: 'center', gap: Spacing.sm},
  retryLink: {},
  retryLinkText: {color: Colors.accentCrimson, fontSize: FontSize.xs, fontWeight: '700'},
  noPlayerCard: {backgroundColor: Colors.bgCard, borderRadius: BorderRadius.lg, borderWidth: 1, borderColor: Colors.borderSubtle, padding: Spacing.lg},
  noPlayerTitle: {color: Colors.textPrimary, fontSize: FontSize.lg, fontWeight: '700', marginBottom: Spacing.xs},
  noPlayerText: {color: Colors.textSecondary, fontSize: FontSize.sm, lineHeight: 20, marginBottom: Spacing.md},
  noPlayerButtons: {flexDirection: 'row', gap: Spacing.sm},
  connectBtn: {flex: 1, backgroundColor: Colors.accentCrimson, borderRadius: BorderRadius.md, padding: Spacing.sm, alignItems: 'center'},
  connectBtnText: {color: Colors.textPrimary, fontSize: FontSize.sm, fontWeight: '700'},
  demoBtn: {backgroundColor: '#1A1000', borderWidth: 1, borderColor: Colors.accentGold, borderRadius: BorderRadius.md, padding: Spacing.sm, paddingHorizontal: Spacing.md},
  demoBtnText: {color: Colors.accentGold, fontSize: FontSize.sm, fontWeight: '700'},
  agentSummaryCard: {backgroundColor: Colors.bgCard, borderRadius: BorderRadius.lg, borderWidth: 1, borderColor: Colors.borderSubtle, padding: Spacing.md},
  agentSummaryRow: {flexDirection: 'row', marginBottom: Spacing.sm},
  agentStat: {flex: 1, alignItems: 'center'},
  agentStatValue: {color: Colors.textPrimary, fontSize: FontSize.xl, fontWeight: '900'},
  agentStatLabel: {color: Colors.textMuted, fontSize: FontSize.xs},
  agentDotRow: {flexDirection: 'row', justifyContent: 'center', gap: Spacing.sm},
  quickActions: {},
  actionGrid: {flexDirection: 'row', flexWrap: 'wrap', gap: Spacing.sm},
  actionCard: {flex: 1, minWidth: '45%', backgroundColor: Colors.bgCard, borderRadius: BorderRadius.lg, borderWidth: 1, borderColor: Colors.borderSubtle, padding: Spacing.md, alignItems: 'center', gap: Spacing.xs},
  actionIcon: {fontSize: 24},
  actionLabel: {color: Colors.textSecondary, fontSize: FontSize.sm, fontWeight: '600'},
  demoNote: {backgroundColor: '#1A1000', borderWidth: 1, borderColor: Colors.accentGold + '55', borderRadius: BorderRadius.md, padding: Spacing.sm},
  demoNoteText: {color: Colors.accentGold, fontSize: FontSize.xs, textAlign: 'center'},
  systemNote: {padding: Spacing.sm},
  systemNoteText: {color: Colors.textMuted, fontSize: FontSize.xs, textAlign: 'center', lineHeight: 18},
  observerCard: {backgroundColor: Colors.bgCard, borderRadius: BorderRadius.lg, borderWidth: 1, borderColor: Colors.borderSubtle, padding: Spacing.md},
  observerRow: {flexDirection: 'row', alignItems: 'center', gap: Spacing.xs, marginTop: Spacing.xs},
  observerDot: {width: 8, height: 8, borderRadius: 4},
  observerText: {color: Colors.textSecondary, fontSize: FontSize.sm},
  observerSubText: {color: Colors.textMuted, fontSize: FontSize.xs, marginTop: 4},
  replayBadge: {marginTop: Spacing.xs, backgroundColor: '#1A1000', borderRadius: BorderRadius.sm, borderWidth: 1, borderColor: Colors.accentGold + '55', paddingHorizontal: Spacing.xs, paddingVertical: 2, alignSelf: 'flex-start'},
  replayBadgeText: {color: Colors.accentGold, fontSize: FontSize.xs, fontWeight: '700'},
});
