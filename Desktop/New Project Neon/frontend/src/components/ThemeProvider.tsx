import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { ThemeProvider as StyledThemeProvider } from 'styled-components';
import { Theme, neonDreamsTheme, getThemeByName, allThemes } from '../themes';

interface ThemeContextType {
  currentTheme: Theme;
  setTheme: (theme: Theme) => void;
  setThemeByName: (name: string) => void;
  themes: Theme[];
}

const ThemeContext = createContext<ThemeContextType | undefined>(undefined);

interface ThemeProviderProps {
  children: ReactNode;
}

export const ThemeProvider: React.FC<ThemeProviderProps> = ({ children }) => {
  const [currentTheme, setCurrentTheme] = useState<Theme>(neonDreamsTheme);

  // Load saved theme from localStorage on mount
  useEffect(() => {
    const savedThemeName = localStorage.getItem('selectedTheme');
    if (savedThemeName) {
      const savedTheme = getThemeByName(savedThemeName);
      setCurrentTheme(savedTheme);
    }
  }, []);

  const setTheme = (theme: Theme) => {
    setCurrentTheme(theme);
    localStorage.setItem('selectedTheme', theme.name);
  };

  const setThemeByName = (name: string) => {
    const theme = getThemeByName(name);
    setTheme(theme);
  };

  const value = {
    currentTheme,
    setTheme,
    setThemeByName,
    themes: allThemes
  };

  return (
    <ThemeContext.Provider value={value}>
      <StyledThemeProvider theme={currentTheme}>
        {children}
      </StyledThemeProvider>
    </ThemeContext.Provider>
  );
};

export const useTheme = () => {
  const context = useContext(ThemeContext);
  if (context === undefined) {
    throw new Error('useTheme must be used within a ThemeProvider');
  }
  return context;
};
