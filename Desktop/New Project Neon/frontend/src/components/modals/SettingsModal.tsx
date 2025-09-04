import React, { useState, useEffect } from 'react';
import styled from 'styled-components';
import { Settings, X, Save, RefreshCw, Eye, EyeOff, Palette, Paintbrush } from 'lucide-react';
import { chatService } from '../../services/api';
import { useTheme } from '../ThemeProvider';
import { Theme } from '../../types';
import { CustomThemeModal } from './CustomThemeModal';

interface SettingsModalProps {
  isOpen: boolean;
  onClose: () => void;
}

interface SettingsData {
  api_key: string;
  model: string;
  supabase_url: string;
  supabase_key: string;
  use_supabase_memory: boolean;
  max_rag_context_length: number;
  token_limit: number;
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
  z-index: 10001;
  backdrop-filter: blur(5px);
`;

const ModalContent = styled.div`
  background: ${props => props.theme.background.secondary}F2;
  border: 1px solid ${props => props.theme.border};
  border-radius: 12px;
  padding: 2rem;
  width: 90%;
  max-width: 800px;
  max-height: 80vh;
  overflow-y: auto;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.5);
  position: relative;
  z-index: 10002;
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

const SettingsSection = styled.div`
  margin-bottom: 2rem;
`;

const SectionTitle = styled.h4`
  margin: 0 0 1rem 0;
  color: ${props => props.theme.text.accent};
  font-size: 1rem;
  border-bottom: 1px solid ${props => props.theme.border};
  padding-bottom: 0.5rem;
`;

const InputGroup = styled.div`
  margin-bottom: 1rem;
`;

const Label = styled.label`
  display: block;
  margin-bottom: 0.5rem;
  color: #ffffff;
  font-size: 0.875rem;
  font-weight: 500;
`;

const Input = styled.input<{ type?: string }>`
  width: 100%;
  padding: 0.75rem;
  background: ${props => props.theme.background.secondary};
  border: 1px solid ${props => props.theme.border};
  border-radius: 6px;
  color: ${props => props.theme.text.primary};
  font-size: 0.875rem;
  transition: all 0.2s ease;

  &:focus {
    outline: none;
    border-color: ${props => props.theme.primary};
    box-shadow: 0 0 0 2px ${props => props.theme.primary}33;
  }

  &::placeholder {
    color: ${props => props.theme.text.secondary};
  }
`;

const TextArea = styled.textarea`
  width: 100%;
  padding: 0.75rem;
  background: ${props => props.theme.background.secondary};
  border: 1px solid ${props => props.theme.border};
  border-radius: 6px;
  color: ${props => props.theme.text.primary};
  font-size: 0.875rem;
  font-family: inherit;
  resize: vertical;
  min-height: 80px;
  transition: all 0.2s ease;

  &:focus {
    outline: none;
    border-color: ${props => props.theme.primary};
    box-shadow: 0 0 0 2px ${props => props.theme.primary}33;
  }

  &::placeholder {
    color: ${props => props.theme.text.secondary};
  }
`;

const PasswordInputWrapper = styled.div`
  position: relative;
`;

const PasswordToggle = styled.button`
  position: absolute;
  right: 0.75rem;
  top: 50%;
  transform: translateY(-50%);
  background: none;
  border: none;
  color: rgba(255, 255, 255, 0.6);
  cursor: pointer;
  padding: 0.25rem;
  border-radius: 4px;
  transition: all 0.2s ease;

  &:hover {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.1);
  }
`;

const CheckboxGroup = styled.div`
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 1rem;
`;

const Checkbox = styled.input`
  width: 16px;
  height: 16px;
  accent-color: ${props => props.theme.primary};
`;

const CheckboxLabel = styled.label`
  color: ${props => props.theme.text.primary};
  font-size: 0.875rem;
  cursor: pointer;
`;

const Select = styled.select`
  width: 100%;
  padding: 0.75rem;
  background: ${props => props.theme.background.secondary};
  border: 1px solid ${props => props.theme.border};
  border-radius: 6px;
  color: ${props => props.theme.text.primary};
  font-size: 0.875rem;
  transition: all 0.2s ease;

  &:focus {
    outline: none;
    border-color: ${props => props.theme.primary};
    box-shadow: 0 0 0 2px ${props => props.theme.primary}33;
  }

  option {
    background: ${props => props.theme.background.secondary};
    color: ${props => props.theme.text.primary};
  }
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
    border-color: ${props => props.variant === 'primary' ? props.theme.primary : `${props.theme.text.primary}33`};
  }

  &:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
`;

const SuccessMessage = styled.div`
  padding: 0.75rem;
  background: ${props => props.theme.success}1A;
  border: 1px solid ${props => props.theme.success}4D;
  border-radius: 6px;
  color: ${props => props.theme.success};
  font-size: 0.875rem;
  margin-bottom: 1rem;
`;

const ErrorMessage = styled.div`
  padding: 0.75rem;
  background: ${props => props.theme.error}1A;
  border: 1px solid ${props => props.theme.error}4D;
  border-radius: 6px;
  color: ${props => props.theme.error};
  font-size: 0.875rem;
  margin-bottom: 1rem;
`;

const AI_MODELS = [
  'x-ai/grok-code-fast-1',
  'x-ai/grok-beta',
  'openai/gpt-4',
  'openai/gpt-3.5-turbo',
  'anthropic/claude-3-haiku',
  'anthropic/claude-3-sonnet',
  'google/gemini-pro',
  'meta/llama-2-70b-chat'
];

const ThemeGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 1rem;
  margin-top: 1rem;
`;

const ThemeTile = styled.div<{ theme: Theme; isSelected: boolean }>`
  background: ${props => props.theme.background.secondary};
  border: 2px solid ${props => props.isSelected ? props.theme.primary : props.theme.border};
  border-radius: 8px;
  padding: 1rem;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.5rem;
  position: relative;

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 12px ${props => props.theme.shadow};
    border-color: ${props => props.theme.primary};
  }

  ${props => props.isSelected && `
    box-shadow: 0 0 0 2px ${props.theme.primary}40;
  `}
`;

const ThemePreview = styled.div<{ theme: Theme }>`
  width: 100%;
  height: 40px;
  border-radius: 4px;
  background: linear-gradient(135deg,
    ${props => props.theme.primary} 0%,
    ${props => props.theme.secondary} 100%
  );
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
    border-radius: 4px;
  }
`;

const ThemeName = styled.div<{ theme: Theme }>`
  font-size: 0.75rem;
  font-weight: 600;
  color: ${props => props.theme.text.primary};
  text-align: center;
  line-height: 1.2;
`;

const SelectedIndicator = styled.div<{ theme: Theme }>`
  position: absolute;
  top: -8px;
  right: -8px;
  width: 20px;
  height: 20px;
  background: ${props => props.theme.primary};
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 12px;
  font-weight: bold;
`;

export const SettingsModal: React.FC<SettingsModalProps> = ({
  isOpen,
  onClose
}) => {
  const { currentTheme, setTheme, themes } = useTheme();

  const [settings, setSettings] = useState<SettingsData>({
    api_key: '',
    model: '',
    supabase_url: '',
    supabase_key: '',
    use_supabase_memory: true,
    max_rag_context_length: 100000,
    token_limit: 100000
  });

  const [showApiKey, setShowApiKey] = useState(false);
  const [showSupabaseKey, setShowSupabaseKey] = useState(false);
  const [showCustomThemeModal, setShowCustomThemeModal] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [successMessage, setSuccessMessage] = useState('');
  const [errorMessage, setErrorMessage] = useState('');

  useEffect(() => {
    if (isOpen) {
      loadSettings();
    }
  }, [isOpen]);

  const loadSettings = async () => {
    setIsLoading(true);
    try {
      // Load current settings from backend
      const [settingsResponse, modelResponse] = await Promise.all([
        chatService.getSettings(),
        chatService.getCurrentModel()
      ]);

      if (settingsResponse.success) {
        const backendSettings = settingsResponse.settings;
        setSettings({
          api_key: '', // Don't load API key for security
          model: backendSettings.model || modelResponse.model || 'google/gemini-2.5-flash-lite',
          supabase_url: '', // Don't load sensitive data
          supabase_key: '', // Don't load sensitive data
          use_supabase_memory: backendSettings.use_supabase_memory,
          max_rag_context_length: backendSettings.max_rag_context_length || 100000,
          token_limit: backendSettings.token_limit || 100000
        });
      } else {
        setErrorMessage('Failed to load settings');
      }
    } catch (error) {
      console.error('Error loading settings:', error);
      setErrorMessage('Failed to load current settings');
    } finally {
      setIsLoading(false);
    }
  };

  const handleInputChange = (field: keyof SettingsData, value: string | boolean | number) => {
    setSettings(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleSaveSettings = async () => {
    setIsSaving(true);
    setSuccessMessage('');
    setErrorMessage('');

    try {
      // Prepare settings to update
      const settingsToUpdate: any = {};

      if (settings.api_key.trim()) {
        settingsToUpdate.api_key = settings.api_key;
      }

      if (settings.model) {
        settingsToUpdate.model = settings.model;
      }

      if (settings.supabase_url.trim()) {
        settingsToUpdate.supabase_url = settings.supabase_url;
      }

      if (settings.supabase_key.trim()) {
        settingsToUpdate.supabase_key = settings.supabase_key;
      }

      if (settings.use_supabase_memory !== undefined) {
        settingsToUpdate.use_supabase_memory = settings.use_supabase_memory;
      }

      if (settings.max_rag_context_length) {
        settingsToUpdate.max_rag_context_length = settings.max_rag_context_length;
      }

      if (settings.token_limit) {
        settingsToUpdate.token_limit = settings.token_limit;
      }

      // Update settings via API
      const result = await chatService.updateSettings(settingsToUpdate);

      if (result.success) {
        setSuccessMessage('Settings saved successfully!');

        // Clear sensitive fields after successful save
        setSettings(prev => ({
          ...prev,
          api_key: '',
          supabase_key: ''
        }));

        setTimeout(() => {
          setSuccessMessage('');
        }, 3000);
      } else {
        setErrorMessage('Failed to save settings');
      }
    } catch (error: any) {
      console.error('Error saving settings:', error);
      setErrorMessage(error.message || 'Failed to save settings');
    } finally {
      setIsSaving(false);
    }
  };

  const handleThemeSelect = (theme: Theme) => {
    setTheme(theme);
    setSuccessMessage(`Theme changed to "${theme.name}"`);
    setTimeout(() => setSuccessMessage(''), 2000);
  };

  const handleClose = () => {
    setSuccessMessage('');
    setErrorMessage('');
    onClose();
  };

  if (!isOpen) return null;

  return (
    <ModalOverlay>
      <ModalContent>
        <ModalHeader>
          <ModalTitle>
            <Settings size={20} />
            Settings
          </ModalTitle>
          <CloseButton onClick={handleClose}>
            <X size={20} />
          </CloseButton>
        </ModalHeader>

        {successMessage && <SuccessMessage>{successMessage}</SuccessMessage>}
        {errorMessage && <ErrorMessage>{errorMessage}</ErrorMessage>}

        <SettingsSection>
          <SectionTitle>AI Configuration</SectionTitle>

          <InputGroup>
            <Label>API Key</Label>
            <PasswordInputWrapper>
              <Input
                type={showApiKey ? 'text' : 'password'}
                placeholder="Enter your API key"
                value={settings.api_key}
                onChange={(e) => handleInputChange('api_key', e.target.value)}
              />
              <PasswordToggle onClick={() => setShowApiKey(!showApiKey)}>
                {showApiKey ? <EyeOff size={16} /> : <Eye size={16} />}
              </PasswordToggle>
            </PasswordInputWrapper>
          </InputGroup>

          <InputGroup>
            <Label>AI Model</Label>
            <Select
              value={settings.model}
              onChange={(e) => handleInputChange('model', e.target.value)}
            >
              <option value="">Select a model...</option>
              {AI_MODELS.map(model => (
                <option key={model} value={model}>{model}</option>
              ))}
            </Select>
          </InputGroup>

          <InputGroup>
            <Label>Token Limit</Label>
            <Input
              type="number"
              placeholder="100000"
              value={settings.token_limit}
              onChange={(e) => handleInputChange('token_limit', parseInt(e.target.value) || 0)}
            />
          </InputGroup>
        </SettingsSection>

        <SettingsSection>
          <SectionTitle>Supabase Configuration</SectionTitle>

          <InputGroup>
            <Label>Supabase URL</Label>
            <Input
              type="url"
              placeholder="https://your-project.supabase.co"
              value={settings.supabase_url}
              onChange={(e) => handleInputChange('supabase_url', e.target.value)}
            />
          </InputGroup>

          <InputGroup>
            <Label>Supabase Service Role Key</Label>
            <PasswordInputWrapper>
              <Input
                type={showSupabaseKey ? 'text' : 'password'}
                placeholder="Enter your Supabase service role key"
                value={settings.supabase_key}
                onChange={(e) => handleInputChange('supabase_key', e.target.value)}
              />
              <PasswordToggle onClick={() => setShowSupabaseKey(!showSupabaseKey)}>
                {showSupabaseKey ? <EyeOff size={16} /> : <Eye size={16} />}
              </PasswordToggle>
            </PasswordInputWrapper>
          </InputGroup>

          <CheckboxGroup>
            <Checkbox
              type="checkbox"
              id="useSupabaseMemory"
              checked={settings.use_supabase_memory}
              onChange={(e) => handleInputChange('use_supabase_memory', e.target.checked)}
            />
            <CheckboxLabel htmlFor="useSupabaseMemory">
              Use Supabase for memory storage
            </CheckboxLabel>
          </CheckboxGroup>
        </SettingsSection>

        <SettingsSection>
          <SectionTitle>RAG Configuration</SectionTitle>

          <InputGroup>
            <Label>Maximum RAG Context Length</Label>
            <Input
              type="number"
              placeholder="100000"
              value={settings.max_rag_context_length}
              onChange={(e) => handleInputChange('max_rag_context_length', parseInt(e.target.value) || 0)}
            />
          </InputGroup>
        </SettingsSection>

        <SettingsSection>
          <SectionTitle>
            <Palette size={16} style={{ marginRight: '0.5rem' }} />
            Color Theme
          </SectionTitle>

          <ThemeGrid>
            {themes.map((theme) => (
              <ThemeTile
                key={theme.name}
                theme={theme}
                isSelected={currentTheme.name === theme.name}
                onClick={() => handleThemeSelect(theme)}
              >
                <ThemePreview theme={theme} />
                <ThemeName theme={theme}>{theme.name}</ThemeName>
                {currentTheme.name === theme.name && (
                  <SelectedIndicator theme={theme}>✓</SelectedIndicator>
                )}
              </ThemeTile>
            ))}
          </ThemeGrid>

          <ModalButton
            variant="secondary"
            onClick={() => setShowCustomThemeModal(true)}
            style={{ marginTop: '1rem', width: '100%', justifyContent: 'center' }}
          >
            <Paintbrush size={16} />
            Create Custom Theme
          </ModalButton>
        </SettingsSection>

        <ModalButtons>
          <ModalButton variant="secondary" onClick={handleClose}>
            Cancel
          </ModalButton>
          <ModalButton
            variant="primary"
            onClick={handleSaveSettings}
            disabled={isSaving || isLoading}
          >
            {isSaving ? (
              <>
                <RefreshCw size={16} className="spinning" />
                Saving...
              </>
            ) : (
              <>
                <Save size={16} />
                Save Settings
              </>
            )}
          </ModalButton>
        </ModalButtons>
      </ModalContent>

      <CustomThemeModal
        isOpen={showCustomThemeModal}
        onClose={() => setShowCustomThemeModal(false)}
      />
    </ModalOverlay>
  );
};
