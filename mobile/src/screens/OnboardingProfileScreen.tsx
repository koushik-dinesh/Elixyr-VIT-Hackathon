import React from 'react';
import {View, Text, ScrollView, TouchableOpacity, StyleSheet} from 'react-native';
import {NativeStackNavigationProp} from '@react-navigation/native-stack';
import {Colors, FontSize, Spacing, BorderRadius} from '../theme';
import {RootStackParamList} from '../navigation';
import {usePlayerStore} from '../store/playerStore';
import {PlayerProfileCard} from '../components/common/PlayerProfileCard';
import {DEMO_PLAYER} from '../services/fixtures';

type Props = {
  navigation: NativeStackNavigationProp<RootStackParamList, 'OnboardingProfile'>;
};

export default function OnboardingProfileScreen({navigation}: Props) {
  const player = usePlayerStore(s => s.player);
  const isDemo = !player;
  const displayPlayer = player ?? DEMO_PLAYER;

  return (
    <View style={styles.container}>
      <ScrollView contentContainerStyle={styles.scroll} showsVerticalScrollIndicator={false}>
        <Text style={styles.step}>Step 2 of 3</Text>
        <Text style={styles.title}>Your Profile</Text>
        <Text style={styles.subtitle}>
          ELIXYR has loaded your Clash of Clans profile. Here's what your AI agents will use.
        </Text>

        {isDemo && (
          <View style={styles.demoBanner}>
            <Text style={styles.demoBannerText}>DEMO — Showing sample profile. Connect a real account in Settings.</Text>
          </View>
        )}

        <PlayerProfileCard player={displayPlayer} isDemo={isDemo} />

        <View style={styles.infoGrid}>
          {[
            {label: 'Town Hall', value: `Level ${displayPlayer.town_hall_level}`},
            {label: 'Trophies', value: displayPlayer.trophies.toString()},
            {label: 'War Stars', value: displayPlayer.war_stars.toString()},
            {label: 'Builders', value: displayPlayer.builder_count.toString()},
          ].map(item => (
            <View key={item.label} style={styles.infoCard}>
              <Text style={styles.infoValue}>{item.value}</Text>
              <Text style={styles.infoLabel}>{item.label}</Text>
            </View>
          ))}
        </View>

        <View style={styles.agentInfo}>
          <Text style={styles.agentInfoTitle}>How ELIXYR uses your profile</Text>
          {[
            'The Economy Agent tailors upgrade priorities to your Town Hall level',
            'The Battle Tactician adjusts troop recommendations to your unlocked units',
            'The Performance Analyst tracks your progress over time',
            'All 9 agents share your profile as context — no duplicate lookups',
          ].map((line, i) => (
            <View key={i} style={styles.agentInfoRow}>
              <Text style={styles.agentInfoBullet}>•</Text>
              <Text style={styles.agentInfoText}>{line}</Text>
            </View>
          ))}
        </View>
      </ScrollView>

      <View style={styles.footer}>
        <TouchableOpacity style={styles.continueBtn} onPress={() => navigation.replace('OnboardingPermissions')}>
          <Text style={styles.continueBtnText}>Continue</Text>
        </TouchableOpacity>
        <TouchableOpacity onPress={() => navigation.replace('Main')}>
          <Text style={styles.skipText}>Skip setup</Text>
        </TouchableOpacity>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {flex: 1, backgroundColor: Colors.bgPrimary},
  scroll: {padding: Spacing.lg, paddingBottom: 120},
  step: {color: Colors.accentCrimson, fontSize: FontSize.sm, fontWeight: '700', letterSpacing: 1, marginBottom: Spacing.xs, marginTop: Spacing.xl},
  title: {color: Colors.textPrimary, fontSize: FontSize.xxxl, fontWeight: '900', marginBottom: Spacing.sm},
  subtitle: {color: Colors.textSecondary, fontSize: FontSize.md, lineHeight: 24, marginBottom: Spacing.lg},
  demoBanner: {backgroundColor: '#1A1000', borderWidth: 1, borderColor: Colors.accentGold, borderRadius: BorderRadius.md, padding: Spacing.sm, marginBottom: Spacing.md},
  demoBannerText: {color: Colors.accentGold, fontSize: FontSize.xs, lineHeight: 16},
  infoGrid: {flexDirection: 'row', flexWrap: 'wrap', gap: Spacing.sm, marginTop: Spacing.md, marginBottom: Spacing.lg},
  infoCard: {backgroundColor: Colors.bgCard, borderRadius: BorderRadius.md, borderWidth: 1, borderColor: Colors.borderSubtle, padding: Spacing.md, minWidth: 80, alignItems: 'center', flex: 1},
  infoValue: {color: Colors.accentGold, fontSize: FontSize.xl, fontWeight: '900'},
  infoLabel: {color: Colors.textMuted, fontSize: FontSize.xs, marginTop: 2},
  agentInfo: {backgroundColor: Colors.bgCard, borderRadius: BorderRadius.lg, borderWidth: 1, borderColor: Colors.borderSubtle, padding: Spacing.md},
  agentInfoTitle: {color: Colors.textSecondary, fontSize: FontSize.xs, fontWeight: '700', letterSpacing: 1, textTransform: 'uppercase', marginBottom: Spacing.sm},
  agentInfoRow: {flexDirection: 'row', gap: Spacing.sm, marginBottom: Spacing.xs},
  agentInfoBullet: {color: Colors.accentCrimson, fontSize: FontSize.sm},
  agentInfoText: {color: Colors.textSecondary, fontSize: FontSize.sm, lineHeight: 18, flex: 1},
  footer: {position: 'absolute', bottom: 0, left: 0, right: 0, padding: Spacing.lg, backgroundColor: Colors.bgPrimary, borderTopWidth: 1, borderTopColor: Colors.borderSubtle, gap: Spacing.sm},
  continueBtn: {backgroundColor: Colors.accentCrimson, borderRadius: BorderRadius.md, padding: Spacing.md, alignItems: 'center'},
  continueBtnText: {color: Colors.textPrimary, fontSize: FontSize.lg, fontWeight: '700'},
  skipText: {color: Colors.textMuted, fontSize: FontSize.sm, textAlign: 'center'},
});
