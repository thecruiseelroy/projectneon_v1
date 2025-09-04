import React, { useState, useEffect } from 'react';
import styled from 'styled-components';
import { X, Save, Palette, RefreshCw } from 'lucide-react';
import { useTheme } from '../ThemeProvider';
import { Theme } from '../../types';

interface CustomThemeModalProps {
  isOpen: boolean;
  onClose: () => void;
}

interface ColorPickerProps {
  label: string;
  value: string;
  onChange: (value: string) => void;
}

const ModalOverlay = styled.div`
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10003;
  backdrop-filter: blur(5px);
`;

const ModalContent = styled.div`
  background: ${props => props.theme.background.secondary}F2;
  border: 1px solid ${props => props.theme.border};
  border-radius: 12px;
  padding: 2rem;
  width: 90%;
  max-width: 500px;
  max-height: 80vh;
  overflow-y: auto;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.5);
  position: relative;
  z-index: 10004;
`;

const ModalHeader = styled.div`
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 1.5rem;
`;

const ModalTitle = styled.h3`
  margin: 0;
  color: ${props => props.theme.text.accent};
  font-size: 1.25rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
`;

const CloseButton = styled.button`
  background: none;
  border: none;
  color: rgba(255, 255, 255, 0.6);
  cursor: pointer;
  padding: 0.5rem;
  border-radius: 4px;
  transition: all 0.2s ease;

  &:hover {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.1);
  }
`;

const ColorPickerGrid = styled.div`
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1.5rem;
  margin-bottom: 2rem;
`;

const ColorPickerContainer = styled.div`
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
`;

const ColorPickerLabel = styled.label`
  font-size: 0.875rem;
  color: ${props => props.theme.text.primary};
  font-weight: 500;
`;

const ColorInput = styled.input`
  width: 100%;
  height: 40px;
  border: 2px solid ${props => props.theme.border};
  border-radius: 8px;
  cursor: pointer;
  background: transparent;
  transition: all 0.2s ease;

  &:hover {
    border-color: ${props => props.theme.primary};
  }

  &::-webkit-color-swatch-wrapper {
    padding: 0;
  }

  &::-webkit-color-swatch {
    border: none;
    border-radius: 4px;
  }

  &::-moz-color-swatch {
    border: none;
    border-radius: 4px;
  }
`;

const ColorPreview = styled.div<{ theme: Theme }>`
  width: 100%;
  height: 60px;
  border-radius: 8px;
  background: linear-gradient(135deg,
    ${props => props.theme.primary} 0%,
    ${props => props.theme.secondary} 100%
  );
  border: 2px solid ${props => props.theme.border};
  margin-bottom: 1rem;
  position: relative;
  overflow: hidden;

  &::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: ${props => props.theme.background.primary}80;
    border-radius: 6px;
  }
`;

const PreviewLabel = styled.div`
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  color: ${props => props.theme.text.primary};
  font-size: 0.75rem;
  font-weight: 600;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.5);
`;

const ModalButtons = styled.div`
  display: flex;
  gap: 1rem;
  justify-content: flex-end;
  margin-top: 2rem;
  padding-top: 1rem;
  border-top: 1px solid ${props => props.theme.border};
`;

const ModalButton = styled.button<{ variant?: 'primary' | 'secondary' }>`
  padding: 0.75rem 1.5rem;
  border: 1px solid ${props => props.variant === 'primary' ? props.theme.primary : props.theme.border};
  background: ${props => props.variant === 'primary' ? `${props.theme.primary}1A` : 'transparent'};
  color: ${props => props.theme.text.primary};
  border-radius: 6px;
  font-size: 0.875rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  gap: 0.5rem;

  &:hover {
    background: ${props => props.variant === 'primary' ? `${props.theme.primary}33` : `${props.theme.text.primary}0A`};
    border-color: ${props => props.variant === 'primary' ? props.theme.primary : props.theme.text.primary};
  }

  &:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
`;

const ColorPicker: React.FC<ColorPickerProps> = ({ label, value, onChange }) => {
  return (
    <ColorPickerContainer>
      <ColorPickerLabel>{label}</ColorPickerLabel>
      <ColorInput
        type="color"
        value={value}
        onChange={(e) => onChange(e.target.value)}
      />
    </ColorPickerContainer>
  );
};

export const CustomThemeModal: React.FC<CustomThemeModalProps> = ({
  isOpen,
  onClose
}) => {
  const { currentTheme, setTheme } = useTheme();

  const [customTheme, setCustomTheme] = useState<Theme>({
    name: 'Custom',
    primary: currentTheme.primary,
    secondary: currentTheme.secondary,
    accent: currentTheme.accent,
    background: {
      primary: currentTheme.background.primary,
      secondary: currentTheme.background.secondary,
      tertiary: currentTheme.background.tertiary
    },
    text: {
      primary: currentTheme.text.primary,
      secondary: currentTheme.text.secondary,
      accent: currentTheme.text.accent
    },
    border: currentTheme.border,
    shadow: currentTheme.shadow,
    gradient: currentTheme.gradient,
    hover: currentTheme.hover,
    success: currentTheme.success,
    error: currentTheme.error,
    warning: currentTheme.warning
  });

  const [isSaving, setIsSaving] = useState(false);

  useEffect(() => {
    if (isOpen) {
      setCustomTheme(currentTheme);
    }
  }, [isOpen, currentTheme]);

  const handleColorChange = (property: string, value: string) => {
    if (property.includes('.')) {
      const [parent, child] = property.split('.');
      setCustomTheme(prev => ({
        ...prev,
        [parent]: {
          ...prev[parent as keyof Theme],
          [child]: value
        }
      }));
    } else {
      setCustomTheme(prev => ({
        ...prev,
        [property]: value
      }));
    }
  };

  const handleSaveCustomTheme = async () => {
    setIsSaving(true);
    try {
      setTheme(customTheme);
      setTimeout(() => {
        onClose();
      }, 500);
    } catch (error) {
      console.error('Error saving custom theme:', error);
    } finally {
      setIsSaving(false);
    }
  };

  const handleResetToDefault = () => {
    setCustomTheme({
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
    });
  };

  if (!isOpen) return null;

  return (
    <ModalOverlay>
      <ModalContent>
        <ModalHeader>
          <ModalTitle>
            <Palette size={20} />
            Custom Theme
          </ModalTitle>
          <CloseButton onClick={onClose}>
            <X size={20} />
          </CloseButton>
        </ModalHeader>

        <ColorPreview theme={customTheme}>
          <PreviewLabel>Theme Preview</PreviewLabel>
        </ColorPreview>

        <ColorPickerGrid>
          <ColorPicker
            label="Primary Color"
            value={customTheme.primary}
            onChange={(value) => handleColorChange('primary', value)}
          />
          <ColorPicker
            label="Secondary Color"
            value={customTheme.secondary}
            onChange={(value) => handleColorChange('secondary', value)}
          />
          <ColorPicker
            label="Accent Color"
            value={customTheme.accent}
            onChange={(value) => handleColorChange('accent', value)}
          />
          <ColorPicker
            label="Success Color"
            value={customTheme.success}
            onChange={(value) => handleColorChange('success', value)}
          />
          <ColorPicker
            label="Error Color"
            value={customTheme.error}
            onChange={(value) => handleColorChange('error', value)}
          />
          <ColorPicker
            label="Warning Color"
            value={customTheme.warning}
            onChange={(value) => handleColorChange('warning', value)}
          />
        </ColorPickerGrid>

        <ModalButtons>
          <ModalButton variant="secondary" onClick={handleResetToDefault}>
            <RefreshCw size={16} />
            Reset to Default
          </ModalButton>
          <ModalButton variant="secondary" onClick={onClose}>
            Cancel
          </ModalButton>
          <ModalButton
            variant="primary"
            onClick={handleSaveCustomTheme}
            disabled={isSaving}
          >
            {isSaving ? (
              <>
                <RefreshCw size={16} className="spinning" />
                Saving...
              </>
            ) : (
              <>
                <Save size={16} />
                Save Custom Theme
              </>
            )}
          </ModalButton>
        </ModalButtons>
      </ModalContent>
    </ModalOverlay>
  );
};
