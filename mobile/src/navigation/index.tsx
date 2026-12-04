import React from 'react';
import {NavigationContainer} from '@react-navigation/native';
import {createNativeStackNavigator} from '@react-navigation/native-stack';
import {createBottomTabNavigator} from '@react-navigation/bottom-tabs';
import {Text} from 'react-native';
import {Colors} from '../theme';

import HomeScreen from '../screens/HomeScreen';
import WarRoomScreen from '../screens/WarRoomScreen';
import VillagePlannerScreen from '../screens/VillagePlannerScreen';
import AgentNetworkScreen from '../screens/AgentNetworkScreen';
import PerformanceCentreScreen from '../screens/PerformanceCentreScreen';
import SettingsScreen from '../screens/SettingsScreen';
import SplashScreen from '../screens/SplashScreen';
import OnboardingTagScreen from '../screens/OnboardingTagScreen';
import OnboardingProfileScreen from '../screens/OnboardingProfileScreen';
import OnboardingPermissionsScreen from '../screens/OnboardingPermissionsScreen';
import LiveGuidanceScreen from '../screens/LiveGuidanceScreen';
import WhatIfSimulatorScreen from '../screens/WhatIfSimulatorScreen';

export type RootStackParamList = {
  Splash: undefined;
  OnboardingTag: undefined;
  OnboardingProfile: undefined;
  OnboardingPermissions: undefined;
  Main: undefined;
  Settings: undefined;
  LiveGuidance: undefined;
  WhatIfSimulator: undefined;
};

export type MainTabParamList = {
  Home: undefined;
  WarRoom: undefined;
  VillagePlanner: undefined;
  AgentNetwork: undefined;
  PerformanceCentre: undefined;
};

const Stack = createNativeStackNavigator<RootStackParamList>();
const Tab = createBottomTabNavigator<MainTabParamList>();

const TAB_ICONS: Record<string, string> = {
  Home: '⌂',
  WarRoom: '⚔',
  VillagePlanner: '🏘',
  AgentNetwork: '◉',
  PerformanceCentre: '📊',
};

function MainTabs() {
  return (
    <Tab.Navigator
      screenOptions={({route}) => ({
        headerShown: false,
        tabBarStyle: {
          backgroundColor: Colors.bgSecondary,
          borderTopColor: Colors.borderSubtle,
          height: 56,
          paddingBottom: 6,
        },
        tabBarActiveTintColor: Colors.accentCrimson,
        tabBarInactiveTintColor: Colors.textMuted,
        tabBarIcon: ({color}) => (
          <Text style={{color, fontSize: 16}}>{TAB_ICONS[route.name] ?? '•'}</Text>
        ),
      })}>
      <Tab.Screen name="Home" component={HomeScreen} />
      <Tab.Screen name="WarRoom" component={WarRoomScreen} options={{title: 'War Room'}} />
      <Tab.Screen name="VillagePlanner" component={VillagePlannerScreen} options={{title: 'Village'}} />
      <Tab.Screen name="AgentNetwork" component={AgentNetworkScreen} options={{title: 'Agents'}} />
      <Tab.Screen name="PerformanceCentre" component={PerformanceCentreScreen} options={{title: 'Stats'}} />
    </Tab.Navigator>
  );
}

export function AppNavigator() {
  return (
    <NavigationContainer>
      <Stack.Navigator
        initialRouteName="Splash"
        screenOptions={{
          headerShown: false,
          contentStyle: {backgroundColor: Colors.bgPrimary},
          animation: 'slide_from_right',
        }}>
        <Stack.Screen name="Splash" component={SplashScreen} />
        <Stack.Screen name="OnboardingTag" component={OnboardingTagScreen} />
        <Stack.Screen name="OnboardingProfile" component={OnboardingProfileScreen} />
        <Stack.Screen name="OnboardingPermissions" component={OnboardingPermissionsScreen} />
        <Stack.Screen name="Main" component={MainTabs} />
        <Stack.Screen name="Settings" component={SettingsScreen} />
        <Stack.Screen name="LiveGuidance" component={LiveGuidanceScreen} options={{presentation: 'modal'}} />
        <Stack.Screen name="WhatIfSimulator" component={WhatIfSimulatorScreen} options={{presentation: 'modal'}} />
      </Stack.Navigator>
    </NavigationContainer>
  );
}
