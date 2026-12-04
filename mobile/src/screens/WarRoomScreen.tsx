import React, {useState} from 'react';
import {View, Text, ScrollView, TouchableOpacity, StyleSheet} from 'react-native';
import {Colors, FontSize, Spacing, BorderRadius} from '../theme';
import {useRecommendationStore} from '../store/recommendationStore';
import {useSettingsStore} from '../store/settingsStore';
import {useSessionStore} from '../store/sessionStore';
import {RecommendationCard} from '../components/common/RecommendationCard';
import {GameFrameViewer} from '../components/annotations/GameFrameViewer';
import {AdviceBanner} from '../components/annotations/AdviceBanner';
import {SectionHeader} from '../components/common/SectionHeader';
import {EmptyState} from '../components/common/EmptyState';
import {ReplayModeBadge} from '../components/common/ReplayModeBadge';
import {DEMO_APPROVED_REC, DEMO_REJECTED_REC, DEMO_ANNOTATION_SET} from '../services/fixtures';

export default function WarRoomScreen() {
  const latestRec = useRecommendationStore(s => s.latestRecommendation);
  const history = useRecommendationStore(s => s.recommendationHistory);
  const currentAnnotationSet = useRecommendationStore(s => s.currentAnnotationSet);
  const voiceEnabled = useSettingsStore(s => s.voiceEnabled);
  const replayMode = useSettingsStore(s => s.replayMode);
  const session = useSessionStore(s => s.currentSession);

  const [showDemo, setShowDemo] = useState(false);

  const displayRec = latestRec ?? (showDemo ? DEMO_APPROVED_REC : null);
  const displayAnnotations = currentAnnotationSet ?? (showDemo ? DEMO_ANNOTATION_SET : null);
  const adviceLine = displayRec?.status === 'approved' ? displayRec.advice_line : undefined;

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>War Room</Text>
        <View style={styles.headerRight}>
          {replayMode && <ReplayModeBadge compact />}
          {!session && !showDemo && (
            <TouchableOpacity onPress={() => setShowDemo(true)} style={styles.demoBtn}>
              <Text style={styles.demoBtnText}>Load Demo</Text>
            </TouchableOpacity>
          )}
        </View>
      </View>

      <ScrollView style={styles.scroll} contentContainerStyle={styles.scrollContent} showsVerticalScrollIndicator={false}>
        {adviceLine && (
          <AdviceBanner advice={adviceLine} isDemo={showDemo} isReplay={replayMode} />
        )}

        <View style={styles.frameSection}>
          <SectionHeader title="Game Frame" badge={displayAnnotations ? `${displayAnnotations.annotations.length} annotations` : undefined} badgeColor={Colors.accentCrimson} />
          <GameFrameViewer
            annotationSet={displayAnnotations}
            isReplay={replayMode || showDemo}
            voiceEnabled={voiceEnabled}
            emptyMessage={session ? 'Waiting for frame…' : 'No active session. Start the observer or load demo data.'}
          />
        </View>

        <View style={styles.recSection}>
          <SectionHeader title="Battle Intelligence" action={history.length > 0 ? 'History' : undefined} />
          {displayRec ? (
            <RecommendationCard recommendation={displayRec} isDemo={showDemo} />
          ) : showDemo ? (
            <>
              <RecommendationCard recommendation={DEMO_APPROVED_REC} isDemo />
              <RecommendationCard recommendation={DEMO_REJECTED_REC} isDemo />
            </>
          ) : (
            <EmptyState
              title="No recommendation yet"
              message={session ? 'Agents are analyzing. Recommendation will appear here once approved by the Chief Reviewer.' : 'Start a game session to see battle intelligence.'}
              icon="⚔"
            />
          )}
        </View>

        {showDemo && (
          <View style={styles.demoDisclaimer}>
            <Text style={styles.demoDisclaimerText}>
              DEMO DATA — This is pre-recorded fixture data showing how the system works. Not real game intelligence.
            </Text>
          </View>
        )}
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {flex: 1, backgroundColor: Colors.bgPrimary},
  header: {flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', padding: Spacing.lg, paddingTop: Spacing.xl, borderBottomWidth: 1, borderBottomColor: Colors.borderSubtle},
  title: {color: Colors.textPrimary, fontSize: FontSize.xxl, fontWeight: '900'},
  headerRight: {flexDirection: 'row', gap: Spacing.sm, alignItems: 'center'},
  demoBtn: {backgroundColor: '#1A1000', borderWidth: 1, borderColor: Colors.accentGold, borderRadius: BorderRadius.sm, paddingHorizontal: Spacing.sm, paddingVertical: 4},
  demoBtnText: {color: Colors.accentGold, fontSize: FontSize.xs, fontWeight: '700'},
  scroll: {flex: 1},
  scrollContent: {padding: Spacing.lg, gap: Spacing.lg, paddingBottom: 32},
  frameSection: {},
  recSection: {},
  demoDisclaimer: {backgroundColor: '#1A1000', borderWidth: 1, borderColor: Colors.accentGold + '55', borderRadius: BorderRadius.md, padding: Spacing.sm},
  demoDisclaimerText: {color: Colors.accentGold, fontSize: FontSize.xs, textAlign: 'center', lineHeight: 16},
});
