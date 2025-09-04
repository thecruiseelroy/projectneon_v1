export interface Theme {
  name: string;
  primary: string;
  secondary: string;
  accent: string;
  background: {
    primary: string;
    secondary: string;
    tertiary: string;
  };
  text: {
    primary: string;
    secondary: string;
    accent: string;
  };
  border: string;
  shadow: string;
  gradient: string;
  hover: string;
  success: string;
  error: string;
  warning: string;
}

// Neon Dreams - Original theme (green)
export const neonDreamsTheme: Theme = {
  name: 'Neon Dreams',
  primary: '#1db954',
  secondary: '#1ed760',
  accent: '#00d4aa',
  background: {
    primary: '#0a0a0a',
    secondary: '#1a1a1a',
    tertiary: '#282828'
  },
  text: {
    primary: '#ffffff',
    secondary: '#b3b3b3',
    accent: '#1db954'
  },
  border: 'rgba(29, 185, 84, 0.2)',
  shadow: 'rgba(29, 185, 84, 0.3)',
  gradient: 'linear-gradient(135deg, #0a0a0a 0%, #1a1a1a 100%)',
  hover: 'rgba(29, 185, 84, 0.2)',
  success: '#1db954',
  error: '#ff6b6b',
  warning: '#ffa500'
};

// Cosmic Blue
export const cosmicBlueTheme: Theme = {
  name: 'Cosmic Blue',
  primary: '#00d4ff',
  secondary: '#0099cc',
  accent: '#0066cc',
  background: {
    primary: '#0a0a0a',
    secondary: '#1a1a1a',
    tertiary: '#282828'
  },
  text: {
    primary: '#ffffff',
    secondary: '#b3b3b3',
    accent: '#00d4ff'
  },
  border: 'rgba(0, 212, 255, 0.2)',
  shadow: 'rgba(0, 212, 255, 0.3)',
  gradient: 'linear-gradient(135deg, #0a0a0a 0%, #1a1a1a 100%)',
  hover: 'rgba(0, 212, 255, 0.2)',
  success: '#00d4ff',
  error: '#ff6b6b',
  warning: '#ffa500'
};

// Electric Purple
export const electricPurpleTheme: Theme = {
  name: 'Electric Purple',
  primary: '#9333ea',
  secondary: '#a855f7',
  accent: '#c084fc',
  background: {
    primary: '#0a0a0a',
    secondary: '#1a1a1a',
    tertiary: '#282828'
  },
  text: {
    primary: '#ffffff',
    secondary: '#b3b3b3',
    accent: '#9333ea'
  },
  border: 'rgba(147, 51, 234, 0.2)',
  shadow: 'rgba(147, 51, 234, 0.3)',
  gradient: 'linear-gradient(135deg, #0a0a0a 0%, #1a1a1a 100%)',
  hover: 'rgba(147, 51, 234, 0.2)',
  success: '#9333ea',
  error: '#ff6b6b',
  warning: '#ffa500'
};

// Cyber Orange
export const cyberOrangeTheme: Theme = {
  name: 'Cyber Orange',
  primary: '#ff6b35',
  secondary: '#ff8c42',
  accent: '#ffb366',
  background: {
    primary: '#0a0a0a',
    secondary: '#1a1a1a',
    tertiary: '#282828'
  },
  text: {
    primary: '#ffffff',
    secondary: '#b3b3b3',
    accent: '#ff6b35'
  },
  border: 'rgba(255, 107, 53, 0.2)',
  shadow: 'rgba(255, 107, 53, 0.3)',
  gradient: 'linear-gradient(135deg, #0a0a0a 0%, #1a1a1a 100%)',
  hover: 'rgba(255, 107, 53, 0.2)',
  success: '#ff6b35',
  error: '#ff6b6b',
  warning: '#ffa500'
};

// Aurora Pink
export const auroraPinkTheme: Theme = {
  name: 'Aurora Pink',
  primary: '#ec4899',
  secondary: '#f472b6',
  accent: '#fb7185',
  background: {
    primary: '#0a0a0a',
    secondary: '#1a1a1a',
    tertiary: '#282828'
  },
  text: {
    primary: '#ffffff',
    secondary: '#b3b3b3',
    accent: '#ec4899'
  },
  border: 'rgba(236, 72, 153, 0.2)',
  shadow: 'rgba(236, 72, 153, 0.3)',
  gradient: 'linear-gradient(135deg, #0a0a0a 0%, #1a1a1a 100%)',
  hover: 'rgba(236, 72, 153, 0.2)',
  success: '#ec4899',
  error: '#ff6b6b',
  warning: '#ffa500'
};

// Midnight Crimson
export const midnightCrimsonTheme: Theme = {
  name: 'Midnight Crimson',
  primary: '#dc2626',
  secondary: '#ef4444',
  accent: '#f87171',
  background: {
    primary: '#0a0a0a',
    secondary: '#1a1a1a',
    tertiary: '#282828'
  },
  text: {
    primary: '#ffffff',
    secondary: '#b3b3b3',
    accent: '#dc2626'
  },
  border: 'rgba(220, 38, 38, 0.2)',
  shadow: 'rgba(220, 38, 38, 0.3)',
  gradient: 'linear-gradient(135deg, #0a0a0a 0%, #1a1a1a 100%)',
  hover: 'rgba(220, 38, 38, 0.2)',
  success: '#dc2626',
  error: '#ff6b6b',
  warning: '#ffa500'
};

// Quantum Teal
export const quantumTealTheme: Theme = {
  name: 'Quantum Teal',
  primary: '#14b8a6',
  secondary: '#2dd4bf',
  accent: '#5eead4',
  background: {
    primary: '#0a0a0a',
    secondary: '#1a1a1a',
    tertiary: '#282828'
  },
  text: {
    primary: '#ffffff',
    secondary: '#b3b3b3',
    accent: '#14b8a6'
  },
  border: 'rgba(20, 184, 166, 0.2)',
  shadow: 'rgba(20, 184, 166, 0.3)',
  gradient: 'linear-gradient(135deg, #0a0a0a 0%, #1a1a1a 100%)',
  hover: 'rgba(20, 184, 166, 0.2)',
  success: '#14b8a6',
  error: '#ff6b6b',
  warning: '#ffa500'
};

// Solar Yellow
export const solarYellowTheme: Theme = {
  name: 'Solar Yellow',
  primary: '#eab308',
  secondary: '#facc15',
  accent: '#fde047',
  background: {
    primary: '#0a0a0a',
    secondary: '#1a1a1a',
    tertiary: '#282828'
  },
  text: {
    primary: '#ffffff',
    secondary: '#b3b3b3',
    accent: '#eab308'
  },
  border: 'rgba(234, 179, 8, 0.2)',
  shadow: 'rgba(234, 179, 8, 0.3)',
  gradient: 'linear-gradient(135deg, #0a0a0a 0%, #1a1a1a 100%)',
  hover: 'rgba(234, 179, 8, 0.2)',
  success: '#eab308',
  error: '#ff6b6b',
  warning: '#ffa500'
};

// Mystic Violet
export const mysticVioletTheme: Theme = {
  name: 'Mystic Violet',
  primary: '#8b5cf6',
  secondary: '#a78bfa',
  accent: '#c4b5fd',
  background: {
    primary: '#0a0a0a',
    secondary: '#1a1a1a',
    tertiary: '#282828'
  },
  text: {
    primary: '#ffffff',
    secondary: '#b3b3b3',
    accent: '#8b5cf6'
  },
  border: 'rgba(139, 92, 246, 0.2)',
  shadow: 'rgba(139, 92, 246, 0.3)',
  gradient: 'linear-gradient(135deg, #0a0a0a 0%, #1a1a1a 100%)',
  hover: 'rgba(139, 92, 246, 0.2)',
  success: '#8b5cf6',
  error: '#ff6b6b',
  warning: '#ffa500'
};

// Plasma Green
export const plasmaGreenTheme: Theme = {
  name: 'Plasma Green',
  primary: '#22c55e',
  secondary: '#4ade80',
  accent: '#86efac',
  background: {
    primary: '#0a0a0a',
    secondary: '#1a1a1a',
    tertiary: '#282828'
  },
  text: {
    primary: '#ffffff',
    secondary: '#b3b3b3',
    accent: '#22c55e'
  },
  border: 'rgba(34, 197, 94, 0.2)',
  shadow: 'rgba(34, 197, 94, 0.3)',
  gradient: 'linear-gradient(135deg, #0a0a0a 0%, #1a1a1a 100%)',
  hover: 'rgba(34, 197, 94, 0.2)',
  success: '#22c55e',
  error: '#ff6b6b',
  warning: '#ffa500'
};

// Custom theme template
export const customTheme: Theme = {
  name: 'Custom',
  primary: '#1db954',
  secondary: '#1ed760',
  accent: '#00d4aa',
  background: {
    primary: '#0a0a0a',
    secondary: '#1a1a1a',
    tertiary: '#282828'
  },
  text: {
    primary: '#ffffff',
    secondary: '#b3b3b3',
    accent: '#1db954'
  },
  border: 'rgba(29, 185, 84, 0.2)',
  shadow: 'rgba(29, 185, 84, 0.3)',
  gradient: 'linear-gradient(135deg, #0a0a0a 0%, #1a1a1a 100%)',
  hover: 'rgba(29, 185, 84, 0.2)',
  success: '#1db954',
  error: '#ff6b6b',
  warning: '#ffa500'
};

// All available themes
export const allThemes = [
  neonDreamsTheme,
  cosmicBlueTheme,
  electricPurpleTheme,
  cyberOrangeTheme,
  auroraPinkTheme,
  midnightCrimsonTheme,
  quantumTealTheme,
  solarYellowTheme,
  mysticVioletTheme,
  plasmaGreenTheme,
  customTheme
];

// Get theme by name
export const getThemeByName = (name: string): Theme => {
  return allThemes.find(theme => theme.name === name) || neonDreamsTheme;
};
