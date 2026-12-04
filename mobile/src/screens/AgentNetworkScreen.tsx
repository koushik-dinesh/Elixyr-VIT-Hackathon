import React, {useState} from 'react';
import {View, Text, ScrollView, TouchableOpacity, StyleSheet} from 'react-native';
import {Colors, FontSize, Spacing, BorderRadius} from '../theme';
import {useAgentStore} from '../store/agentStore';
import {SectionHeader} from '../components/common/SectionHeader';
import {AgentCard} from '../components/common/AgentCard';
import {AgentStatusIndicator} from '../components/common/AgentStatusIndicator';
import {EmptyState} from '../components/common/EmptyState';
import {AGENT_DEFINITIONS} from '../types/agents';
import {DEMO_AGENT_ACTIVITY} from '../services/fixtures';

export default function AgentNetworkScreen() {
  const agents = useAgentStore(s => s.agents);
  const activityLog = useAgentStore(s => s.activityLog);
  const currentWorkflowId = useAgentStore(s => s.currentWorkflowId);
  const [activeView, setActiveView] = useState<'grid' | 'pipeline' | 'log'>('grid');
  const [showDemo, setShowDemo] = useState(false);

  const displayActivity = activityLog.length > 0 ? activityLog : (showDemo ? DEMO_AGENT_ACTIVITY : []);

  const PIPELINE_ORDER = [
    'game_observer',
    'orchestrator',
    'scout',
    'battle_tactician',
    'critic',
    'chief_reviewer',
  ] as const;

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>Agent Network</Text>
        {!showDemo && activityLog.length === 0 && (
          <TouchableOpacity style={styles.demoBtn} onPress={() => setShowDemo(true)}>
            <Text style={styles.demoBtnText}>Demo</Text>
          </TouchableOpacity>
        )}
      </View>

      <View style={styles.viewToggle}>
        {(['grid', 'pipeline', 'log'] as const).map(view => (
          <TouchableOpacity
            key={view}
            style={[styles.viewBtn, activeView === view && styles.viewBtnActive]}
            onPress={() => setActiveView(view)}>
            <Text style={[styles.viewBtnText, activeView === view && styles.viewBtnTextActive]}>
              {view.charAt(0).toUpperCase() + view.slice(1)}
            </Text>
          </TouchableOpacity>
        ))}
      </View>

      <ScrollView contentContainerStyle={styles.scroll} showsVerticalScrollIndicator={false}>
        {activeView === 'grid' && (
          <>
            <SectionHeader title="All 9 Agents" badge={showDemo ? 'DEMO' : undefined} badgeColor={Colors.accentGold} />
            {AGENT_DEFINITIONS.map(info => (
              <AgentCard
                key={info.name}
                info={info}
                state={agents[info.name]}
                recentActivity={displayActivity.filter(a => a.agent_name === info.name)}
              />
            ))}
          </>
        )}

        {activeView === 'pipeline' && (
          <>
            <SectionHeader title="Validation Pipeline" />
            <View style={styles.pipeline}>
              {PIPELINE_ORDER.map((agentId, i) => {
                const info = AGENT_DEFINITIONS.find(a => a.name === agentId)!;
                const state = agents[agentId];
                return (
                  <View key={agentId} style={styles.pipelineStep}>
                    <View style={[styles.pipelineDot, {backgroundColor: state.status === 'running' ? Colors.accentCrimson : state.status === 'completed' ? Colors.statusApproved : Colors.borderSubtle}]} />
                    {i < PIPELINE_ORDER.length - 1 && <View style={styles.pipelineLine} />}
                    <View style={styles.pipelineInfo}>
                      <Text style={styles.pipelineAgentName}>{info?.display_name ?? agentId}</Text>
                      <AgentStatusIndicator status={state.status} compact />
                    </View>
                  </View>
                );
              })}
            </View>

            <View style={styles.pipelineNote}>
              <Text style={styles.pipelineNoteTitle}>Pipeline rule</Text>
              <Text style={styles.pipelineNoteText}>
                Specialist → Critic → Deterministic Validator → Chief Reviewer.{'\n'}
                Max 3 revision cycles. Unresolved ≠ Approved. Rejected outputs never displayed as verified.
              </Text>
            </View>
          </>
        )}

        {activeView === 'log' && (
          <>
            <SectionHeader title="Activity Log" badge={displayActivity.length.toString()} badgeColor={Colors.accentCrimson} />
            {displayActivity.length === 0 ? (
              <EmptyState title="No activity yet" message="Start a session to see the agent pipeline in action." icon="📋" />
            ) : (
              displayActivity.map(entry => (
                <View key={entry.id} style={styles.logEntry}>
                  <View style={styles.logHeader}>
                    <Text style={styles.logAgent}>{entry.agent_name.replace(/_/g, ' ')}</Text>
                    <Text style={styles.logTime}>{new Date(entry.timestamp).toLocaleTimeString()}</Text>
                  </View>
                  <Text style={styles.logAction}>{entry.action}</Text>
                  {entry.details && <Text style={styles.logDetail}>{entry.details}</Text>}
                  {entry.duration_ms && <Text style={styles.logDuration}>{entry.duration_ms}ms</Text>}
                  {showDemo && <Text style={styles.demoTag}>DEMO</Text>}
                </View>
              ))
            )}
          </>
        )}

        {showDemo && (
          <View style={styles.demoNote}>
            <Text style={styles.demoNoteText}>DEMO — Activity shown is from pre-recorded fixture data.</Text>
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
  demoBtn: {backgroundColor: '#1A1000', borderWidth: 1, borderColor: Colors.accentGold, borderRadius: BorderRadius.sm, paddingHorizontal: Spacing.sm, paddingVertical: 4},
  demoBtnText: {color: Colors.accentGold, fontSize: FontSize.xs, fontWeight: '700'},
  viewToggle: {flexDirection: 'row', borderBottomWidth: 1, borderBottomColor: Colors.borderSubtle},
  viewBtn: {flex: 1, paddingVertical: Spacing.md, alignItems: 'center'},
  viewBtnActive: {borderBottomWidth: 2, borderBottomColor: Colors.accentCrimson},
  viewBtnText: {color: Colors.textMuted, fontSize: FontSize.sm, fontWeight: '600'},
  viewBtnTextActive: {color: Colors.accentCrimson},
  scroll: {padding: Spacing.lg, paddingBottom: 32},
  pipeline: {backgroundColor: Colors.bgCard, borderRadius: BorderRadius.lg, borderWidth: 1, borderColor: Colors.borderSubtle, padding: Spacing.md, marginBottom: Spacing.md},
  pipelineStep: {flexDirection: 'row', alignItems: 'flex-start', marginBottom: 0},
  pipelineDot: {width: 12, height: 12, borderRadius: 6, marginTop: 4, flexShrink: 0, zIndex: 1},
  pipelineLine: {position: 'absolute', left: 5, top: 16, width: 2, height: 32, backgroundColor: Colors.borderSubtle},
  pipelineInfo: {marginLeft: Spacing.md, flex: 1, paddingBottom: Spacing.md, flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between'},
  pipelineAgentName: {color: Colors.textSecondary, fontSize: FontSize.sm},
  pipelineNote: {backgroundColor: Colors.bgCard, borderRadius: BorderRadius.md, borderWidth: 1, borderColor: Colors.borderSubtle, padding: Spacing.md},
  pipelineNoteTitle: {color: Colors.textSecondary, fontSize: FontSize.xs, fontWeight: '700', letterSpacing: 1, textTransform: 'uppercase', marginBottom: 4},
  pipelineNoteText: {color: Colors.textMuted, fontSize: FontSize.xs, lineHeight: 18},
  logEntry: {backgroundColor: Colors.bgCard, borderRadius: BorderRadius.md, borderWidth: 1, borderColor: Colors.borderSubtle, padding: Spacing.sm, marginBottom: Spacing.xs},
  logHeader: {flexDirection: 'row', justifyContent: 'space-between', marginBottom: 2},
  logAgent: {color: Colors.accentCrimson, fontSize: FontSize.xs, fontWeight: '700', textTransform: 'capitalize'},
  logTime: {color: Colors.textMuted, fontSize: 10},
  logAction: {color: Colors.textPrimary, fontSize: FontSize.sm},
  logDetail: {color: Colors.textMuted, fontSize: FontSize.xs, marginTop: 2},
  logDuration: {color: Colors.textMuted, fontSize: 10, marginTop: 2},
  demoTag: {color: Colors.accentGold, fontSize: 9, fontWeight: '800', marginTop: 2},
  demoNote: {backgroundColor: '#1A1000', borderWidth: 1, borderColor: Colors.accentGold + '55', borderRadius: BorderRadius.md, padding: Spacing.sm, marginTop: Spacing.md},
  demoNoteText: {color: Colors.accentGold, fontSize: FontSize.xs, textAlign: 'center'},
});
