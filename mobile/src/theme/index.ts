export const Colors = {
  // Backgrounds
  bgPrimary: '#0A0A0A',
  bgSecondary: '#1A1A1A',
  bgCard: '#141414',
  bgElevated: '#1E1E1E',

  // Accents
  accentCrimson: '#DC143C',
  accentGold: '#FFD700',

  // Text
  textPrimary: '#FFFFFF',
  textSecondary: '#B0B0B0',
  textMuted: '#666666',

  // Borders
  borderSubtle: '#2A2A2A',
  borderMedium: '#3A3A3A',

  // Status
  statusApproved: '#22C55E',
  statusRejected: '#EF4444',
  statusUnresolved: '#F59E0B',
  statusVerified: '#22C55E',
  statusUnverified: '#F59E0B',
  statusDisputed: '#EF4444',

  // Transparent
  overlay: 'rgba(0,0,0,0.75)',
} as const;

export const FontSize = {
  xs: 11,
  sm: 13,
  md: 15,
  lg: 17,
  xl: 20,
  xxl: 24,
  xxxl: 32,
} as const;

export const Spacing = {
  xs: 4,
  sm: 8,
  md: 12,
  lg: 16,
  xl: 24,
  xxl: 32,
} as const;

export const BorderRadius = {
  sm: 4,
  md: 8,
  lg: 12,
  xl: 16,
  xxl: 24,
  full: 9999,
} as const;
