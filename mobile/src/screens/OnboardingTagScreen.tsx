import React, {useState} from 'react';
import {
  View, Text, TextInput, TouchableOpacity, StyleSheet, ActivityIndicator, Alert,
} from 'react-native';
import {NativeStackNavigationProp} from '@react-navigation/native-stack';
import {Colors, FontSize, Spacing, BorderRadius} from '../theme';
import {RootStackParamList} from '../navigation';
import {connectPlayer} from '../services/api';
import {usePlayerStore} from '../store/playerStore';

type Props = {
  navigation: NativeStackNavigationProp<RootStackParamList, 'OnboardingTag'>;
};

export default function OnboardingTagScreen({navigation}: Props) {
  const [tag, setTag] = useState('');
  const [loading, setLoading] = useState(false);
  const setPlayer = usePlayerStore(s => s.setPlayer);

  const handleConnect = async () => {
    const playerTag = tag.trim().startsWith('#') ? tag.trim() : `#${tag.trim()}`;
    if (!playerTag || playerTag.length < 2) {
      Alert.alert('Invalid Tag', 'Enter a valid Clash of Clans player tag.');
      return;
    }
    setLoading(true);
    try {
      const result = await connectPlayer(playerTag);
      setPlayer(result.player);
      navigation.replace('Main');
    } catch (err) {
      Alert.alert(
        'Connection Failed',
        'Could not reach ELIXYR backend or player not found. Check your connection and try again.',
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <View style={styles.container}>
      <View style={styles.content}>
        <Text style={styles.title}>Connect Your Village</Text>
        <Text style={styles.subtitle}>
          Enter your Clash of Clans player tag to get started.
          Find it in your profile screen in-game.
        </Text>
        <TextInput
          style={styles.input}
          value={tag}
          onChangeText={setTag}
          placeholder="#ABC123XYZ"
          placeholderTextColor={Colors.textMuted}
          autoCapitalize="characters"
          autoCorrect={false}
          editable={!loading}
        />
        <TouchableOpacity
          style={[styles.button, loading && styles.buttonDisabled]}
          onPress={handleConnect}
          disabled={loading}>
          {loading ? (
            <ActivityIndicator color={Colors.textPrimary} />
          ) : (
            <Text style={styles.buttonText}>Connect</Text>
          )}
        </TouchableOpacity>
        <TouchableOpacity onPress={() => navigation.replace('Main')} style={styles.skipLink}>
          <Text style={styles.skipText}>Skip for now (demo mode)</Text>
        </TouchableOpacity>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {flex: 1, backgroundColor: Colors.bgPrimary},
  content: {flex: 1, padding: Spacing.lg, justifyContent: 'center'},
  title: {fontSize: FontSize.xxxl, fontWeight: '800', color: Colors.textPrimary, marginBottom: Spacing.sm},
  subtitle: {fontSize: FontSize.md, color: Colors.textSecondary, marginBottom: Spacing.xl, lineHeight: 24},
  input: {
    backgroundColor: Colors.bgCard,
    borderWidth: 1,
    borderColor: Colors.borderSubtle,
    borderRadius: BorderRadius.md,
    padding: Spacing.md,
    fontSize: FontSize.lg,
    color: Colors.textPrimary,
    marginBottom: Spacing.md,
  },
  button: {
    backgroundColor: Colors.accentCrimson,
    borderRadius: BorderRadius.md,
    padding: Spacing.md,
    alignItems: 'center',
    marginBottom: Spacing.md,
  },
  buttonDisabled: {opacity: 0.5},
  buttonText: {color: Colors.textPrimary, fontSize: FontSize.lg, fontWeight: '700'},
  skipLink: {alignItems: 'center', marginTop: Spacing.sm},
  skipText: {color: Colors.textMuted, fontSize: FontSize.sm},
});
