import React, {useState} from 'react';
import {View, Text, ScrollView, TouchableOpacity, Switch, TextInput, StyleSheet, Alert} from 'react-native';
import {Colors, FontSize, Spacing, BorderRadius} from '../theme';
import {useSettingsStore} from '../store/settingsStore';
import {usePlayerStore} from '../store/playerStore';
import {SectionHeader} from '../components/common/SectionHeader';
import {ConfirmationDialog} from '../components/common/ConfirmationDialog';

export default function SettingsScreen() {
  const {backendUrl, replayMode, voiceEnabled, notificationsEnabled, showAnnotations, dataRetentionDays, setBackendUrl, setReplayMode, setVoiceEnabled, setNotificationsEnabled, setShowAnnotations} = useSettingsStore();
  const {player, clearPlayer} = usePlayerStore();

  const [urlInput, setUrlInput] = useState(backendUrl);
  const [showDisconnectDialog, setShowDisconnectDialog] = useState(false);

  const saveUrl = () => {
    setBackendUrl(urlInput.trim());
    Alert.alert('Saved', 'Backend URL updated. ELIXYR will use this address for the next connection.');
  };

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>Settings</Text>
      </View>

      <ScrollView contentContainerStyle={styles.scroll} showsVerticalScrollIndicator={false}>
        <SectionHeader title="Player" />
        {player ? (
          <View style={styles.card}>
            <View style={styles.row}>
              <View style={styles.playerInfo}>
                <Text style={styles.playerName}>{player.name}</Text>
                <Text style={styles.playerTag}>{player.tag} · TH{player.town_hall_level}</Text>
              </View>
              <TouchableOpacity style={styles.disconnectBtn} onPress={() => setShowDisconnectDialog(true)}>
                <Text style={styles.disconnectBtnText}>Disconnect</Text>
              </TouchableOpacity>
            </View>
          </View>
        ) : (
          <View style={styles.card}>
            <Text style={styles.noPlayerText}>No player connected.</Text>
            <Text style={styles.noPlayerSubtext}>Go back to onboarding to connect your Clash of Clans account.</Text>
          </View>
        )}

        <SectionHeader title="Backend" />
        <View style={styles.card}>
          <Text style={styles.inputLabel}>Backend URL</Text>
          <TextInput
            style={styles.input}
            value={urlInput}
            onChangeText={setUrlInput}
            placeholder="http://10.0.2.2:8000"
            placeholderTextColor={Colors.textMuted}
            autoCapitalize="none"
            autoCorrect={false}
          />
          <Text style={styles.inputHint}>Use 10.0.2.2 for Android emulator → localhost, or your LAN IP / ngrok URL for a device.</Text>
          <TouchableOpacity style={styles.saveBtn} onPress={saveUrl}>
            <Text style={styles.saveBtnText}>Save URL</Text>
          </TouchableOpacity>
        </View>

        <SectionHeader title="Observer" />
        <View style={styles.card}>
          <View style={styles.settingRow}>
            <View style={styles.settingInfo}>
              <Text style={styles.settingLabel}>Replay Mode</Text>
              <Text style={styles.settingDesc}>Run agent pipeline on fixture data instead of live capture. Live capture requires Supercell fair-play verification.</Text>
            </View>
            <Switch
              value={replayMode}
              onValueChange={setReplayMode}
              trackColor={{false: Colors.borderSubtle, true: Colors.accentGold + '88'}}
              thumbColor={replayMode ? Colors.accentGold : Colors.textMuted}
            />
          </View>
        </View>

        <SectionHeader title="Intelligence" />
        <View style={styles.card}>
          <View style={styles.settingRow}>
            <View style={styles.settingInfo}>
              <Text style={styles.settingLabel}>Show Annotations</Text>
              <Text style={styles.settingDesc}>Display visual pointers and annotation markers on the game frame.</Text>
            </View>
            <Switch
              value={showAnnotations}
              onValueChange={setShowAnnotations}
              trackColor={{false: Colors.borderSubtle, true: Colors.accentCrimson + '88'}}
              thumbColor={showAnnotations ? Colors.accentCrimson : Colors.textMuted}
            />
          </View>

          <View style={[styles.settingRow, styles.settingRowBorder]}>
            <View style={styles.settingInfo}>
              <Text style={styles.settingLabel}>Voice Guidance</Text>
              <Text style={styles.settingDesc}>Read tooltip text aloud via Android TTS when you tap an annotation. Requires Phase 4 Kotlin module.</Text>
            </View>
            <Switch
              value={voiceEnabled}
              onValueChange={setVoiceEnabled}
              trackColor={{false: Colors.borderSubtle, true: Colors.accentCrimson + '88'}}
              thumbColor={voiceEnabled ? Colors.accentCrimson : Colors.textMuted}
            />
          </View>

          <View style={[styles.settingRow, styles.settingRowBorder]}>
            <View style={styles.settingInfo}>
              <Text style={styles.settingLabel}>Notifications</Text>
              <Text style={styles.settingDesc}>Alert when builders finish, upgrades complete, or war attacks are ready.</Text>
            </View>
            <Switch
              value={notificationsEnabled}
              onValueChange={setNotificationsEnabled}
              trackColor={{false: Colors.borderSubtle, true: Colors.accentCrimson + '88'}}
              thumbColor={notificationsEnabled ? Colors.accentCrimson : Colors.textMuted}
            />
          </View>
        </View>

        <SectionHeader title="Data" />
        <View style={styles.card}>
          <View style={styles.settingRow}>
            <Text style={styles.settingLabel}>Data Retention</Text>
            <Text style={styles.settingValue}>{dataRetentionDays} days</Text>
          </View>
          <Text style={styles.settingDesc}>Battle history and player memory are retained for this many days on the backend.</Text>
        </View>

        <SectionHeader title="About" />
        <View style={styles.card}>
          {[
            {label: 'App', value: 'ELIXYR'},
            {label: 'Version', value: '1.0.0-phase2'},
            {label: 'Team', value: 'CODE RED'},
            {label: 'Hackathon', value: 'Clash of Commits — VIT Chennai'},
            {label: 'Agents', value: '9 LangGraph agents'},
          ].map(item => (
            <View key={item.label} style={styles.aboutRow}>
              <Text style={styles.aboutLabel}>{item.label}</Text>
              <Text style={styles.aboutValue}>{item.value}</Text>
            </View>
          ))}
        </View>

        <View style={styles.complianceNote}>
          <Text style={styles.complianceText}>
            ELIXYR observes game state and provides intelligence. It does not automate game inputs, purchases, or account actions. Live battle guidance uses Replay Mode until Supercell fair-play compliance is verified.
          </Text>
        </View>
      </ScrollView>

      <ConfirmationDialog
        visible={showDisconnectDialog}
        title="Disconnect Player"
        message={`Remove ${player?.name ?? ''} (${player?.tag ?? ''}) from ELIXYR? Your battle history remains on the backend.`}
        confirmLabel="Disconnect"
        cancelLabel="Cancel"
        destructive
        onConfirm={() => { clearPlayer(); setShowDisconnectDialog(false); }}
        onCancel={() => setShowDisconnectDialog(false)}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {flex: 1, backgroundColor: Colors.bgPrimary},
  header: {padding: Spacing.lg, paddingTop: Spacing.xl, borderBottomWidth: 1, borderBottomColor: Colors.borderSubtle},
  title: {color: Colors.textPrimary, fontSize: FontSize.xxl, fontWeight: '900'},
  scroll: {padding: Spacing.lg, paddingBottom: 32},
  card: {backgroundColor: Colors.bgCard, borderRadius: BorderRadius.lg, borderWidth: 1, borderColor: Colors.borderSubtle, padding: Spacing.md, marginBottom: Spacing.md},
  row: {flexDirection: 'row', alignItems: 'center'},
  playerInfo: {flex: 1},
  playerName: {color: Colors.textPrimary, fontSize: FontSize.md, fontWeight: '700'},
  playerTag: {color: Colors.textMuted, fontSize: FontSize.xs, marginTop: 2},
  disconnectBtn: {borderWidth: 1, borderColor: Colors.statusRejected, borderRadius: BorderRadius.sm, paddingHorizontal: Spacing.sm, paddingVertical: Spacing.xs},
  disconnectBtnText: {color: Colors.statusRejected, fontSize: FontSize.xs, fontWeight: '700'},
  noPlayerText: {color: Colors.textPrimary, fontSize: FontSize.md, marginBottom: Spacing.xs},
  noPlayerSubtext: {color: Colors.textMuted, fontSize: FontSize.sm, lineHeight: 18},
  inputLabel: {color: Colors.textMuted, fontSize: FontSize.xs, fontWeight: '700', letterSpacing: 1, textTransform: 'uppercase', marginBottom: Spacing.xs},
  input: {backgroundColor: Colors.bgSecondary, borderWidth: 1, borderColor: Colors.borderSubtle, borderRadius: BorderRadius.md, padding: Spacing.sm, fontSize: FontSize.md, color: Colors.textPrimary, marginBottom: Spacing.xs},
  inputHint: {color: Colors.textMuted, fontSize: FontSize.xs, lineHeight: 16, marginBottom: Spacing.sm},
  saveBtn: {backgroundColor: Colors.accentCrimson, borderRadius: BorderRadius.md, padding: Spacing.sm, alignItems: 'center'},
  saveBtnText: {color: Colors.textPrimary, fontSize: FontSize.sm, fontWeight: '700'},
  settingRow: {flexDirection: 'row', alignItems: 'center', gap: Spacing.sm},
  settingRowBorder: {marginTop: Spacing.md, paddingTop: Spacing.md, borderTopWidth: 1, borderTopColor: Colors.borderSubtle},
  settingInfo: {flex: 1},
  settingLabel: {color: Colors.textPrimary, fontSize: FontSize.md, fontWeight: '600'},
  settingDesc: {color: Colors.textMuted, fontSize: FontSize.xs, lineHeight: 16, marginTop: 2},
  settingValue: {color: Colors.accentGold, fontSize: FontSize.md, fontWeight: '700'},
  aboutRow: {flexDirection: 'row', justifyContent: 'space-between', paddingVertical: Spacing.xs},
  aboutLabel: {color: Colors.textMuted, fontSize: FontSize.sm},
  aboutValue: {color: Colors.textSecondary, fontSize: FontSize.sm},
  complianceNote: {backgroundColor: '#0A1A0A', borderWidth: 1, borderColor: Colors.statusApproved + '33', borderRadius: BorderRadius.md, padding: Spacing.md},
  complianceText: {color: Colors.textMuted, fontSize: FontSize.xs, lineHeight: 18, textAlign: 'center'},
});
