import React, {useEffect} from 'react';
import {View, Text, StyleSheet, ActivityIndicator} from 'react-native';
import {NativeStackNavigationProp} from '@react-navigation/native-stack';
import {Colors, FontSize} from '../theme';
import {RootStackParamList} from '../navigation';
import {checkHealth} from '../services/api';

type Props = {
  navigation: NativeStackNavigationProp<RootStackParamList, 'Splash'>;
};

export default function SplashScreen({navigation}: Props) {
  useEffect(() => {
    const init = async () => {
      try {
        await checkHealth();
      } catch {
        // Backend not reachable — still proceed to onboarding
      }
      setTimeout(() => navigation.replace('OnboardingTag'), 1500);
    };
    init();
  }, [navigation]);

  return (
    <View style={styles.container}>
      <Text style={styles.logo}>ELIXYR</Text>
      <Text style={styles.tagline}>Your AI War Room</Text>
      <ActivityIndicator color={Colors.accentCrimson} style={styles.spinner} />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Colors.bgPrimary,
    alignItems: 'center',
    justifyContent: 'center',
  },
  logo: {
    fontSize: 48,
    fontWeight: '900',
    color: Colors.accentCrimson,
    letterSpacing: 8,
  },
  tagline: {
    fontSize: FontSize.md,
    color: Colors.textSecondary,
    marginTop: 8,
    letterSpacing: 2,
  },
  spinner: {
    marginTop: 48,
  },
});
