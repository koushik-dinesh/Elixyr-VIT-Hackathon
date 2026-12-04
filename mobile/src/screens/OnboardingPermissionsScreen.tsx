import React, {useState} from 'react';
import {View, Text, ScrollView, TouchableOpacity, StyleSheet} from 'react-native';
import {NativeStackNavigationProp} from '@react-navigation/native-stack';
import {Colors, FontSize, Spacing, BorderRadius} from '../theme';
import {RootStackParamList} from '../navigation';

type Props = {
  navigation: NativeStackNavigationProp<RootStackParamList, 'OnboardingPermissions'>;
};

interface Permission {
  id: string;
  title: string;
  description: string;
  required: boolean;
  granted: boolean;
}

const PERMISSIONS_LIST: Permission[] = [
  {id: 'screen', title: 'Screen Capture', description: 'Needed to observe your Clash of Clans gameplay. ELIXYR reads screen frames — it never controls your device or sends game inputs.', required: true, granted: false},
  {id: 'overlay', title: 'Display Over Other Apps', description: 'Needed for the floating advisor overlay during battles. Optional — ELIXYR works without it.', required: false, granted: false},
  {id: 'notifications', title: 'Notifications', description: 'Lets ELIXYR alert you when builders finish, upgrades complete, or war attacks are ready.', required: false, granted: false},
];

export default function OnboardingPermissionsScreen({navigation}: Props) {
  const [permissions, setPermissions] = useState(PERMISSIONS_LIST);

  const toggle = (id: string) => {
    setPermissions(prev => prev.map(p => p.id === id ? {...p, granted: !p.granted} : p));
  };

  const canContinue = permissions.filter(p => p.required).every(p => p.granted);

  return (
    <View style={styles.container}>
      <ScrollView contentContainerStyle={styles.scroll} showsVerticalScrollIndicator={false}>
        <Text style={styles.step}>Step 3 of 3</Text>
        <Text style={styles.title}>Permissions</Text>
        <Text style={styles.subtitle}>
          ELIXYR needs Android permissions to observe your game. No data leaves your device without your knowledge.
        </Text>

        <View style={styles.complianceNote}>
          <Text style={styles.complianceIcon}>✓</Text>
          <Text style={styles.complianceText}>
            ELIXYR observes — it never automates game inputs, purchases, or account actions. Live battle guidance uses Replay Mode until Supercell fair-play compliance is verified.
          </Text>
        </View>

        {permissions.map(perm => (
          <View key={perm.id} style={[styles.permCard, perm.granted && styles.permCardGranted]}>
            <View style={styles.permHeader}>
              <View>
                <View style={styles.permTitleRow}>
                  <Text style={styles.permTitle}>{perm.title}</Text>
                  {perm.required && <View style={styles.requiredBadge}><Text style={styles.requiredText}>Required</Text></View>}
                </View>
                <Text style={styles.permDesc}>{perm.description}</Text>
              </View>
            </View>
            <TouchableOpacity
              style={[styles.grantBtn, perm.granted && styles.grantBtnActive]}
              onPress={() => toggle(perm.id)}>
              <Text style={[styles.grantBtnText, perm.granted && styles.grantBtnTextActive]}>
                {perm.granted ? 'Granted' : 'Grant'}
              </Text>
            </TouchableOpacity>
            {perm.id === 'screen' && !perm.granted && (
              <Text style={styles.permNote}>Note: Android will show a system dialog to confirm screen capture.</Text>
            )}
          </View>
        ))}

        <View style={styles.replayInfo}>
          <Text style={styles.replayInfoTitle}>Demo Mode Available</Text>
          <Text style={styles.replayInfoText}>
            You can skip all permissions and use Replay Mode. ELIXYR will run its full agent pipeline on pre-recorded fixture data so you can see how it works without live capture.
          </Text>
        </View>
      </ScrollView>

      <View style={styles.footer}>
        <TouchableOpacity
          style={[styles.continueBtn, !canContinue && styles.continueBtnDisabled]}
          onPress={() => navigation.replace('Main')}>
          <Text style={styles.continueBtnText}>{canContinue ? 'Start ELIXYR' : 'Continue without required permissions'}</Text>
        </TouchableOpacity>
        <TouchableOpacity onPress={() => navigation.replace('Main')}>
          <Text style={styles.skipText}>Use Replay Mode (no permissions needed)</Text>
        </TouchableOpacity>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {flex: 1, backgroundColor: Colors.bgPrimary},
  scroll: {padding: Spacing.lg, paddingBottom: 140},
  step: {color: Colors.accentCrimson, fontSize: FontSize.sm, fontWeight: '700', letterSpacing: 1, marginBottom: Spacing.xs, marginTop: Spacing.xl},
  title: {color: Colors.textPrimary, fontSize: FontSize.xxxl, fontWeight: '900', marginBottom: Spacing.sm},
  subtitle: {color: Colors.textSecondary, fontSize: FontSize.md, lineHeight: 24, marginBottom: Spacing.md},
  complianceNote: {flexDirection: 'row', backgroundColor: '#0A1A0A', borderWidth: 1, borderColor: Colors.statusApproved + '55', borderRadius: BorderRadius.md, padding: Spacing.md, gap: Spacing.sm, marginBottom: Spacing.lg},
  complianceIcon: {color: Colors.statusApproved, fontSize: 16, fontWeight: '900'},
  complianceText: {color: Colors.textSecondary, fontSize: FontSize.xs, lineHeight: 18, flex: 1},
  permCard: {backgroundColor: Colors.bgCard, borderRadius: BorderRadius.lg, borderWidth: 1, borderColor: Colors.borderSubtle, padding: Spacing.md, marginBottom: Spacing.sm},
  permCardGranted: {borderColor: Colors.statusApproved + '55'},
  permHeader: {marginBottom: Spacing.sm},
  permTitleRow: {flexDirection: 'row', alignItems: 'center', gap: Spacing.sm, marginBottom: 4},
  permTitle: {color: Colors.textPrimary, fontSize: FontSize.md, fontWeight: '700'},
  requiredBadge: {backgroundColor: Colors.accentCrimson + '22', borderWidth: 1, borderColor: Colors.accentCrimson, borderRadius: 3, paddingHorizontal: 5, paddingVertical: 1},
  requiredText: {color: Colors.accentCrimson, fontSize: 9, fontWeight: '800'},
  permDesc: {color: Colors.textSecondary, fontSize: FontSize.sm, lineHeight: 18},
  grantBtn: {borderWidth: 1, borderColor: Colors.borderSubtle, borderRadius: BorderRadius.md, padding: Spacing.sm, alignItems: 'center'},
  grantBtnActive: {backgroundColor: Colors.statusApproved + '22', borderColor: Colors.statusApproved},
  grantBtnText: {color: Colors.textMuted, fontSize: FontSize.sm, fontWeight: '700'},
  grantBtnTextActive: {color: Colors.statusApproved},
  permNote: {color: Colors.textMuted, fontSize: FontSize.xs, marginTop: Spacing.xs, fontStyle: 'italic'},
  replayInfo: {backgroundColor: '#1A1000', borderWidth: 1, borderColor: Colors.accentGold + '55', borderRadius: BorderRadius.lg, padding: Spacing.md, marginTop: Spacing.sm},
  replayInfoTitle: {color: Colors.accentGold, fontSize: FontSize.sm, fontWeight: '700', marginBottom: 4},
  replayInfoText: {color: Colors.textSecondary, fontSize: FontSize.xs, lineHeight: 18},
  footer: {position: 'absolute', bottom: 0, left: 0, right: 0, padding: Spacing.lg, backgroundColor: Colors.bgPrimary, borderTopWidth: 1, borderTopColor: Colors.borderSubtle, gap: Spacing.sm},
  continueBtn: {backgroundColor: Colors.accentCrimson, borderRadius: BorderRadius.md, padding: Spacing.md, alignItems: 'center'},
  continueBtnDisabled: {backgroundColor: Colors.bgCard, borderWidth: 1, borderColor: Colors.borderSubtle},
  continueBtnText: {color: Colors.textPrimary, fontSize: FontSize.md, fontWeight: '700'},
  skipText: {color: Colors.accentGold, fontSize: FontSize.sm, textAlign: 'center'},
});
