import React, {useState} from 'react';
import {View, Text, ScrollView, TouchableOpacity, StyleSheet} from 'react-native';
import {Colors, FontSize, Spacing, BorderRadius} from '../theme';
import {useSessionStore} from '../store/sessionStore';
import {useRecommendationStore} from '../store/recommendationStore';
import {useSettingsStore} from '../store/settingsStore';
import {AnnotationCanvas} from '../components/annotations/AnnotationCanvas';
import {AdviceBanner} from '../components/annotations/AdviceBanner';
import {ReplayModeBadge} from '../components/common/ReplayModeBadge';
import {ObserverStatus} from '../components/common/ObserverStatus';
import {ConflictWarning} from '../components/common/ConflictWarning';
import {DEMO_ANNOTATION_SET} from '../services/fixtures';

export default function LiveGuidanceScreen() {
  const observer = useSessionStore(s => s.observer);
  const session = useSessionStore(s => s.currentSession);
  const setObserverMode = useSessionStore(s => s.setObserverMode);
  const currentAnnotationSet = useRecommendationStore(s => s.currentAnnotationSet);
  const voiceEnabled = useSettingsStore(s => s.voiceEnabled);
  const replayMode = useSettingsStore(s => s.replayMode);

  const [showDemo, setShowDemo] = useState(false);
  const displayAnnotations = currentAnnotationSet ?? (showDemo ? DEMO_ANNOTATION_SET : null);
  const isLive = observer.mode === 'live' || observer.mode === 'replay';

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>Live Guidance</Text>
        {(replayMode || showDemo) && <ReplayModeBadge />}
      </View>

      <ScrollView contentContainerStyle={styles.scroll} showsVerticalScrollIndicator={false}>
        <ConflictWarning
          type="warning"
          title="Replay Mode Active"
          description="Live battle guidance is running in Replay Mode until Supercell fair-play compliance is verified. Live capture is not active."
        />

        <ObserverStatus
          observer={observer}
          onStart={() => {
            setObserverMode('replay');
            setShowDemo(true);
          }}
          onStop={() => {
            setObserverMode('stopped');
            setShowDemo(false);
          }}
        />

        {isLive || showDemo ? (
          <View style={styles.frameWrapper}>
            <AnnotationCanvas annotationSet={displayAnnotations} voiceEnabled={voiceEnabled}>
              <View style={styles.framePlaceholder}>
                <Text style={styles.framePlaceholderText}>
                  {showDemo ? '[ Demo Frame — Dragon + Balloon Attack ]' : '[ Live Frame ]'}
                </Text>
                {displayAnnotations && (
                  <Text style={styles.frameAnnotCount}>{displayAnnotations.annotations.length} annotations active</Text>
                )}
              </View>
            </AnnotationCanvas>
          </View>
        ) : (
          <View style={styles.idlePlaceholder}>
            <Text style={styles.idleIcon}>⚔</Text>
            <Text style={styles.idleTitle}>Observer not running</Text>
            <Text style={styles.idleText}>Press Start above to begin a Replay Mode session and see the Live Guidance agent in action.</Text>
            <TouchableOpacity style={styles.demoBtn} onPress={() => { setObserverMode('replay'); setShowDemo(true); }}>
              <Text style={styles.demoBtnText}>Load Demo Session</Text>
            </TouchableOpacity>
          </View>
        )}

        {(isLive || showDemo) && displayAnnotations?.advice_line && (
          <AdviceBanner
            advice={displayAnnotations.advice_line}
            isReplay={replayMode || showDemo}
            isDemo={showDemo}
          />
        )}

        {showDemo && (
          <View style={styles.demoNote}>
            <Text style={styles.demoNoteText}>DEMO — Fixture data only. No live game capture in progress.</Text>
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
  scroll: {padding: Spacing.lg, gap: Spacing.md, paddingBottom: 32},
  frameWrapper: {borderRadius: BorderRadius.lg, overflow: 'hidden', borderWidth: 1, borderColor: Colors.borderSubtle},
  framePlaceholder: {height: 240, backgroundColor: '#0A0A0A', alignItems: 'center', justifyContent: 'center', gap: Spacing.sm},
  framePlaceholderText: {color: Colors.textMuted, fontSize: FontSize.sm, textAlign: 'center'},
  frameAnnotCount: {color: Colors.accentCrimson, fontSize: FontSize.xs, fontWeight: '700'},
  idlePlaceholder: {backgroundColor: Colors.bgCard, borderRadius: BorderRadius.lg, borderWidth: 1, borderColor: Colors.borderSubtle, padding: Spacing.xl, alignItems: 'center', gap: Spacing.sm},
  idleIcon: {fontSize: 32, opacity: 0.3},
  idleTitle: {color: Colors.textPrimary, fontSize: FontSize.lg, fontWeight: '700'},
  idleText: {color: Colors.textMuted, fontSize: FontSize.sm, textAlign: 'center', lineHeight: 20},
  demoBtn: {marginTop: Spacing.sm, backgroundColor: Colors.bgElevated, borderWidth: 1, borderColor: Colors.accentGold, borderRadius: BorderRadius.md, paddingHorizontal: Spacing.lg, paddingVertical: Spacing.sm},
  demoBtnText: {color: Colors.accentGold, fontSize: FontSize.sm, fontWeight: '700'},
  demoNote: {backgroundColor: '#1A1000', borderWidth: 1, borderColor: Colors.accentGold + '55', borderRadius: BorderRadius.md, padding: Spacing.sm},
  demoNoteText: {color: Colors.accentGold, fontSize: FontSize.xs, textAlign: 'center'},
});
