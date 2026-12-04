import React, {useState} from 'react';
import {View, Text, ScrollView, TouchableOpacity, StyleSheet} from 'react-native';
import {Colors, FontSize, Spacing, BorderRadius} from '../theme';
import {EmptyState} from '../components/common/EmptyState';
import {ConflictWarning} from '../components/common/ConflictWarning';
import {SectionHeader} from '../components/common/SectionHeader';

type ScenarioType = 'upgrade_order' | 'army_composition' | 'resource_allocation';

interface WhatIfScenario {
  id: string;
  type: ScenarioType;
  label: string;
  description: string;
}

const SCENARIOS: WhatIfScenario[] = [
  {id: '1', type: 'upgrade_order', label: 'Upgrade Lab first', description: 'What if I prioritize the Lab over Barracks for the next 7 days?'},
  {id: '2', type: 'army_composition', label: 'All Dragons + Healers', description: 'What if I switch to a Dragons + Healers army for war attacks?'},
  {id: '3', type: 'resource_allocation', label: 'Save Gold for TH upgrade', description: 'What if I hold all Gold for a Town Hall upgrade instead of building upgrades?'},
];

export default function WhatIfSimulatorScreen() {
  const [selectedScenario, setSelectedScenario] = useState<string | null>(null);
  const [simulating, setSimulating] = useState(false);
  const [simDone, setSimDone] = useState(false);

  const runSimulation = () => {
    if (!selectedScenario) return;
    setSimulating(true);
    setSimDone(false);
    setTimeout(() => {
      setSimulating(false);
      setSimDone(true);
    }, 1500);
  };

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>What-If Simulator</Text>
        <View style={styles.stretchBadge}>
          <Text style={styles.stretchText}>STRETCH</Text>
        </View>
      </View>

      <ScrollView contentContainerStyle={styles.scroll} showsVerticalScrollIndicator={false}>
        <ConflictWarning
          type="info"
          title="Stretch Goal Feature"
          description="The What-If Simulator is a stretch goal. The UI framework is in place. Full simulation requires the Economy + Tactician agents running live."
        />

        <SectionHeader title="Choose a Scenario" />

        {SCENARIOS.map(scenario => (
          <TouchableOpacity
            key={scenario.id}
            style={[styles.scenarioCard, selectedScenario === scenario.id && styles.scenarioCardSelected]}
            onPress={() => setSelectedScenario(scenario.id)}>
            <View style={styles.scenarioHeader}>
              <Text style={styles.scenarioLabel}>{scenario.label}</Text>
              {selectedScenario === scenario.id && <Text style={styles.selectedIndicator}>✓</Text>}
            </View>
            <Text style={styles.scenarioDesc}>{scenario.description}</Text>
          </TouchableOpacity>
        ))}

        <TouchableOpacity
          style={[styles.runBtn, (!selectedScenario || simulating) && styles.runBtnDisabled]}
          onPress={runSimulation}
          disabled={!selectedScenario || simulating}>
          <Text style={styles.runBtnText}>{simulating ? 'Simulating…' : 'Run Simulation'}</Text>
        </TouchableOpacity>

        {simDone && (
          <View style={styles.resultCard}>
            <Text style={styles.resultTitle}>Simulation Result</Text>
            <View style={styles.demoResultNote}>
              <Text style={styles.demoResultText}>DEMO RESULT — Actual simulation requires live agent pipeline (Phase 4+). This placeholder shows the UI contract for how results are presented.</Text>
            </View>
            <View style={styles.resultRow}>
              <Text style={styles.resultLabel}>Projected outcome:</Text>
              <Text style={styles.resultValue}>+2 stars, −3 days to next TH upgrade</Text>
            </View>
            <View style={styles.resultRow}>
              <Text style={styles.resultLabel}>Economy Agent:</Text>
              <Text style={styles.resultValue}>Lab upgrade gains 400 DPS within 14 days</Text>
            </View>
            <View style={styles.resultRow}>
              <Text style={styles.resultLabel}>Risk:</Text>
              <Text style={[styles.resultValue, {color: Colors.statusUnresolved}]}>Builder bottleneck days 3–5</Text>
            </View>
          </View>
        )}

        {!selectedScenario && !simDone && (
          <EmptyState title="Select a scenario" message="Choose one of the scenarios above, then press Run Simulation to see projected outcomes." icon="⚡" />
        )}
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {flex: 1, backgroundColor: Colors.bgPrimary},
  header: {flexDirection: 'row', alignItems: 'center', padding: Spacing.lg, paddingTop: Spacing.xl, borderBottomWidth: 1, borderBottomColor: Colors.borderSubtle, gap: Spacing.sm},
  title: {color: Colors.textPrimary, fontSize: FontSize.xxl, fontWeight: '900'},
  stretchBadge: {backgroundColor: '#1A1000', borderWidth: 1, borderColor: Colors.accentGold, borderRadius: BorderRadius.sm, paddingHorizontal: Spacing.xs, paddingVertical: 2},
  stretchText: {color: Colors.accentGold, fontSize: 9, fontWeight: '800', letterSpacing: 1},
  scroll: {padding: Spacing.lg, paddingBottom: 32, gap: Spacing.md},
  scenarioCard: {backgroundColor: Colors.bgCard, borderRadius: BorderRadius.lg, borderWidth: 1, borderColor: Colors.borderSubtle, padding: Spacing.md},
  scenarioCardSelected: {borderColor: Colors.accentCrimson, backgroundColor: Colors.accentCrimson + '11'},
  scenarioHeader: {flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', marginBottom: 4},
  scenarioLabel: {color: Colors.textPrimary, fontSize: FontSize.md, fontWeight: '700'},
  selectedIndicator: {color: Colors.accentCrimson, fontSize: 16, fontWeight: '900'},
  scenarioDesc: {color: Colors.textSecondary, fontSize: FontSize.sm, lineHeight: 18},
  runBtn: {backgroundColor: Colors.accentCrimson, borderRadius: BorderRadius.md, padding: Spacing.md, alignItems: 'center'},
  runBtnDisabled: {backgroundColor: Colors.bgCard, borderColor: Colors.borderSubtle, borderWidth: 1},
  runBtnText: {color: Colors.textPrimary, fontSize: FontSize.md, fontWeight: '700'},
  resultCard: {backgroundColor: Colors.bgCard, borderRadius: BorderRadius.lg, borderWidth: 1, borderColor: Colors.statusApproved + '55', padding: Spacing.md},
  resultTitle: {color: Colors.textPrimary, fontSize: FontSize.lg, fontWeight: '700', marginBottom: Spacing.sm},
  demoResultNote: {backgroundColor: '#1A1000', borderRadius: BorderRadius.sm, padding: Spacing.sm, marginBottom: Spacing.sm, borderWidth: 1, borderColor: Colors.accentGold + '55'},
  demoResultText: {color: Colors.accentGold, fontSize: FontSize.xs, lineHeight: 16},
  resultRow: {flexDirection: 'row', gap: Spacing.sm, marginBottom: Spacing.xs, flexWrap: 'wrap'},
  resultLabel: {color: Colors.textMuted, fontSize: FontSize.sm, minWidth: 120},
  resultValue: {color: Colors.textSecondary, fontSize: FontSize.sm, flex: 1},
});
