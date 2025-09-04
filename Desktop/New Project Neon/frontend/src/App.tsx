import React, { useState, useRef, useEffect } from 'react';
import styled, { createGlobalStyle } from 'styled-components';
import { Send, Trash2, HelpCircle, Save, MessageSquare, Settings, Check, Loader } from 'lucide-react';
import ChatInterface from './components/ChatInterface';
import Sidebar from './components/Sidebar';
import RightSidebar from './components/RightSidebar';
import PromptEnhancerModal from './components/modals/PromptEnhancerModal';
import { ThemeProvider } from './components/ThemeProvider';
import { ChatMessage } from './types';
import { chatService, EnhancedPrompt } from './services/api';

const GlobalStyle = createGlobalStyle`
  * {
    box-sizing: border-box;
  }

  body {
    margin: 0;
    padding: 0;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
    background-color: ${props => props.theme.background.primary};
    color: ${props => props.theme.text.primary};
  }

  .spinning {
    animation: spin 1s linear infinite;
  }

  @keyframes spin {
    from {
      transform: rotate(0deg);
    }
    to {
      transform: rotate(360deg);
    }
  }

  @keyframes spin-fast {
    from {
      transform: rotate(0deg);
    }
    to {
      transform: rotate(360deg);
    }
  }

  .spinning-fast {
    animation: spin-fast 0.8s linear infinite;
  }
`;

const AppContainer = styled.div`
  display: flex;
  height: 100vh;
  background: ${props => props.theme.gradient};
`;

const MainContent = styled.div`
  flex: 1.2;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  min-width: 0; /* Prevents flex item from overflowing */
`;

const Header = styled.header`
  background: linear-gradient(135deg, ${props => props.theme.primary}20 0%, ${props => props.theme.primary}10 100%);
  border-bottom: 1px solid ${props => props.theme.border};
  padding: 1.25rem 2.5rem;
  backdrop-filter: blur(15px);
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  position: relative;

  &::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: radial-gradient(circle at 20% 50%, ${props => props.theme.primary}15 0%, transparent 50%);
    pointer-events: none;
  }
`;

const HeaderContent = styled.div`
  display: flex;
  align-items: center;
  justify-content: space-between;
  position: relative;
  z-index: 1;
`;

const HeaderLeft = styled.div`
  display: flex;
  align-items: center;
  gap: 1rem;
`;

const HeaderTitle = styled.h1`
  margin: 0;
  font-size: 1.75rem;
  font-weight: 700;
  color: ${props => props.theme.text.accent};
  display: flex;
  align-items: center;
  gap: 0.75rem;
  letter-spacing: -0.02em;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.1);
`;

const HeaderBadge = styled.div`
  background: linear-gradient(135deg, ${props => props.theme.primary} 0%, ${props => props.theme.secondary} 100%);
  color: white;
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.75rem;
  font-weight: 600;
  letter-spacing: 0.025em;
  text-transform: uppercase;
  box-shadow: 0 2px 8px ${props => props.theme.shadow};
  animation: pulse 2s ease-in-out infinite;
  transition: all 0.3s ease;

  &:hover {
    transform: scale(1.05);
    box-shadow: 0 4px 12px ${props => props.theme.shadow};
  }

  @keyframes pulse {
    0%, 100% {
      box-shadow: 0 2px 8px ${props => props.theme.shadow};
    }
    50% {
      box-shadow: 0 2px 12px ${props => props.theme.shadow};
    }
  }
`;

const HeaderRight = styled.div`
  display: flex;
  align-items: center;
  gap: 1.5rem;
`;

const ModelSection = styled.div`
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 0.5rem;
  min-width: 320px;
`;

const ModelHeader = styled.div`
  display: flex;
  align-items: center;
  gap: 0.75rem;
  width: 100%;
`;

const ModelLabel = styled.label`
  font-size: 0.85rem;
  color: ${props => props.theme.text.secondary};
  font-weight: 500;
  letter-spacing: 0.025em;
  text-transform: uppercase;
`;

const ModelInputContainer = styled.div`
  position: relative;
  width: 100%;
`;

const ModelInput = styled.input`
  background: ${props => props.theme.background.tertiary}E6;
  border: 2px solid ${props => props.theme.border};
  border-radius: 12px;
  padding: 0.75rem 1rem;
  padding-right: 3rem;
  color: ${props => props.theme.text.primary};
  font-size: 0.9rem;
  font-weight: 500;
  width: 100%;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);

  &:focus {
    outline: none;
    border-color: ${props => props.theme.primary};
    box-shadow: 0 0 0 3px ${props => props.theme.primary}26, 0 2px 12px ${props => props.theme.shadow};
    background: ${props => props.theme.background.tertiary}F2;
  }

  &:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    background: ${props => props.theme.background.tertiary}B3;
    border-color: ${props => props.theme.primary}1A;
  }

  &::placeholder {
    color: #888;
    font-weight: 400;
  }
`;

const ModelButton = styled.button<{ isLoading?: boolean }>`
  position: absolute;
  right: 0.5rem;
  top: 50%;
  transform: translateY(-50%);
  background: ${props => props.isLoading
    ? 'linear-gradient(135deg, #666 0%, #777 100%)'
    : `linear-gradient(135deg, ${props.theme.primary} 0%, ${props.theme.secondary} 100%)`
  };
  border: none;
  border-radius: 8px;
  padding: 0.5rem;
  color: white;
  cursor: ${props => props.isLoading ? 'not-allowed' : 'pointer'};
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 8px ${props => props.theme.shadow};
  opacity: ${props => props.isLoading ? 0.7 : 1};

  &:hover:not(:disabled) {
    background: linear-gradient(135deg, ${props => props.theme.secondary} 0%, ${props => props.theme.primary} 100%);
    transform: translateY(-50%) scale(1.05);
    box-shadow: 0 4px 12px ${props => props.theme.shadow};
  }

  &:active:not(:disabled) {
    transform: translateY(-50%) scale(0.95);
  }

  &:disabled {
    cursor: not-allowed;
  }
`;

const StatusMessage = styled.div<{ type: 'success' | 'error' | null }>`
  font-size: 0.8rem;
  font-weight: 500;
  padding: 0.5rem 1rem;
  border-radius: 8px;
  margin-top: 0.25rem;
  width: 100%;
  text-align: center;
  transition: all 0.3s ease;
  backdrop-filter: blur(10px);

  ${props => {
    switch (props.type) {
      case 'success':
        return `
          background: ${props.theme.success}1A;
          border: 1px solid ${props.theme.success}4D;
          color: ${props.theme.success};
          box-shadow: 0 2px 8px ${props.theme.shadow};
        `;
      case 'error':
        return `
          background: ${props.theme.error}1A;
          border: 1px solid ${props.theme.error}4D;
          color: ${props.theme.error};
          box-shadow: 0 2px 8px ${props.theme.shadow};
        `;
      default:
        return `
          opacity: 0;
          transform: translateY(-5px);
          pointer-events: none;
        `;
    }
  }}

  ${props => props.type && `
    opacity: 1;
    transform: translateY(0);
  `}
`;

const EnhanceStatusMessage = styled.div<{ type: 'success' | 'error' | null }>`
  font-size: 0.85rem;
  font-weight: 500;
  padding: 0.75rem 1.25rem;
  border-radius: 10px;
  margin-top: 1rem;
  width: 100%;
  max-width: 600px;
  text-align: center;
  transition: all 0.3s ease;
  backdrop-filter: blur(10px);
  position: fixed;
  top: 20px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 1000;

  ${props => {
    switch (props.type) {
      case 'success':
        return `
          background: rgba(29, 185, 84, 0.15);
          border: 1px solid rgba(29, 185, 84, 0.4);
          color: #1db954;
          box-shadow: 0 4px 16px rgba(29, 185, 84, 0.3);
        `;
      case 'error':
        return `
          background: rgba(255, 107, 107, 0.15);
          border: 1px solid rgba(255, 107, 107, 0.4);
          color: #ff6b6b;
          box-shadow: 0 4px 16px rgba(255, 107, 107, 0.3);
        `;
      default:
        return `
          opacity: 0;
          transform: translateX(-50%) translateY(-20px);
          pointer-events: none;
        `;
    }
  }}

  ${props => props.type && `
    opacity: 1;
    transform: translateX(-50%) translateY(0);
  `}
`;

const SaveStatusMessage = styled.div<{ type: 'success' | 'error' | null }>`
  font-size: 0.85rem;
  font-weight: 500;
  padding: 0.75rem 1.25rem;
  border-radius: 10px;
  width: 100%;
  max-width: 400px;
  text-align: center;
  transition: all 0.3s ease;
  backdrop-filter: blur(10px);
  position: fixed;
  top: 80px;
  right: 20px;
  z-index: 1000;

  ${props => {
    switch (props.type) {
      case 'success':
        return `
          background: rgba(29, 185, 84, 0.15);
          border: 1px solid rgba(29, 185, 84, 0.4);
          color: #1db954;
          box-shadow: 0 4px 16px rgba(29, 185, 84, 0.3);
        `;
      case 'error':
        return `
          background: rgba(255, 107, 107, 0.15);
          border: 1px solid rgba(255, 107, 107, 0.4);
          color: #ff6b6b;
          box-shadow: 0 4px 16px rgba(255, 107, 107, 0.3);
        `;
      default:
        return `
          opacity: 0;
          transform: translateY(-20px);
          pointer-events: none;
        `;
    }
  }}

  ${props => props.type && `
    opacity: 1;
    transform: translateY(0);
  `}
`;

const App: React.FC = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [inputValue, setInputValue] = useState('');
  const [lastMessageWasFromUser, setLastMessageWasFromUser] = useState(false);
  const [optimizedPrompt, setOptimizedPrompt] = useState<{original: string; optimized: string} | null>(null);
  const [showPromptEnhancer, setShowPromptEnhancer] = useState(false);
  const [isEnhancing, setIsEnhancing] = useState(false);
  const [refreshTrigger, setRefreshTrigger] = useState(0);
  const [currentModel, setCurrentModel] = useState('google/gemini-2.5-flash-lite');
  const [modelInputValue, setModelInputValue] = useState('');
  const [modelUpdateStatus, setModelUpdateStatus] = useState<{message: string; type: 'success' | 'error' | null}>({message: '', type: null});
  const [isUpdatingModel, setIsUpdatingModel] = useState(false);
  const [enhanceStatus, setEnhanceStatus] = useState<{message: string; type: 'success' | 'error' | null}>({message: '', type: null});
  const [saveStatus, setSaveStatus] = useState<{message: string; type: 'success' | 'error' | null}>({message: '', type: null});
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    // Only scroll to bottom if the last message was from the user
    if (lastMessageWasFromUser) {
      scrollToBottom();
    }
  }, [messages, lastMessageWasFromUser]);

  useEffect(() => {
    // Load current model on component mount
    const loadCurrentModel = async () => {
      try {
        const response = await chatService.getCurrentModel();
        if (response.success) {
          setCurrentModel(response.model);
          setModelInputValue(response.model);
          setModelUpdateStatus({message: '', type: null}); // Clear any status messages
        }
      } catch (error) {
        console.error('Failed to load current model:', error);
        setModelUpdateStatus({message: 'Failed to load current model', type: 'error'});
        setTimeout(() => setModelUpdateStatus({message: '', type: null}), 3000);
      }
    };
    loadCurrentModel();
  }, []);

  const handleSendMessage = async () => {
    if (!inputValue.trim() || isLoading) return;

    const userMessage: ChatMessage = {
      id: Date.now().toString(),
      content: inputValue,
      sender: 'user',
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setLastMessageWasFromUser(true); // User sent a message, so we want to scroll
    setIsLoading(true);

    try {
      const response = await chatService.sendMessage(inputValue);
      const botMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        content: response.response,
        sender: 'bot',
        timestamp: new Date()
      };
      setMessages(prev => [...prev, botMessage]);
      setLastMessageWasFromUser(false); // Bot responded, don't auto-scroll
    } catch (error) {
      const errorMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        content: 'Sorry, I encountered an error. Please try again.',
        sender: 'bot',
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
      setLastMessageWasFromUser(false); // Bot error response, don't auto-scroll
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const handleEnhancePrompt = async () => {
    if (!inputValue.trim() || isEnhancing) return;

    setIsEnhancing(true);
    console.log('🎯 Starting prompt enhancement from main input');

    try {
      const data = await chatService.enhancePrompt(inputValue);
      if (data.success && data.optimized_prompt) {
        console.log('✅ Enhancement successful, showing modal');
        setOptimizedPrompt({
          original: data.original_prompt,
          optimized: data.optimized_prompt
        });
        setShowPromptEnhancer(true);
        setEnhanceStatus({message: 'Prompt enhanced successfully!', type: 'success'});
        setTimeout(() => setEnhanceStatus({message: '', type: null}), 3000);
      } else {
        console.error('❌ Enhancement returned success=false:', data);
        const errorMsg = data.error || 'Enhancement completed but no optimized prompt was returned.';
        setEnhanceStatus({message: errorMsg, type: 'error'});
        setTimeout(() => setEnhanceStatus({message: '', type: null}), 5000);
      }
    } catch (error: any) {
      console.error('❌ Enhancement failed:', error);
      const errorMessage = error.message || 'An unexpected error occurred during enhancement.';
      setEnhanceStatus({message: errorMessage, type: 'error'});
      setTimeout(() => setEnhanceStatus({message: '', type: null}), 6000);
    } finally {
      setIsEnhancing(false);
    }
  };

  const handleSelectEnhancedPrompt = async (selectedPrompt: string) => {
    console.log('🚀 EXECUTING ENHANCED PROMPT WITH COMPLETELY ISOLATED CLAUDE-3-HAIKU AI INSTANCE...');
    setShowPromptEnhancer(false);
    setOptimizedPrompt(null);

    // Add user message to chat
    const userMessage = { sender: 'user', content: selectedPrompt, timestamp: new Date() };
    setMessages(prev => [...prev, userMessage]);

    setIsLoading(true);
    try {
      // Use the COMPLETELY ISOLATED AI INSTANCE - NO SHARED CONTEXT
      const response = await chatService.executeEnhancedPrompt(selectedPrompt);

      // Add bot response to chat
      const botMessage = { sender: 'bot', content: response.response, timestamp: new Date() };
      setMessages(prev => [...prev, botMessage]);

      console.log('✅ ENHANCED PROMPT EXECUTED WITH COMPLETELY ISOLATED CLAUDE-3-HAIKU - NO SHARED CONTEXT');
    } catch (error) {
      console.error('❌ Error executing enhanced prompt:', error);
      const errorMessage = { sender: 'bot', content: 'Error executing enhanced prompt. Please try again.', timestamp: new Date() };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleClosePromptEnhancer = () => {
    setShowPromptEnhancer(false);
    setOptimizedPrompt(null);
  };

  const handleClearChat = () => {
    setMessages([]);
    chatService.clearChat().catch(console.error);
  };

  const handleSaveLastMessage = async () => {
    const lastBotMessage = messages.filter(m => m.sender === 'bot').pop();
    if (lastBotMessage) {
      try {
        await chatService.saveResponse(lastBotMessage.content);
        setSaveStatus({message: 'Last message saved successfully!', type: 'success'});
        setTimeout(() => setSaveStatus({message: '', type: null}), 3000);
      } catch (error) {
        setSaveStatus({message: 'Failed to save message', type: 'error'});
        setTimeout(() => setSaveStatus({message: '', type: null}), 4000);
      }
    } else {
      setSaveStatus({message: 'No bot message to save', type: 'error'});
      setTimeout(() => setSaveStatus({message: '', type: null}), 3000);
    }
  };

  const handleShowHelp = () => {
    const helpMessage: ChatMessage = {
      id: Date.now().toString(),
      content: `# Help & Usage Guide

## How to Use
- **Send Messages**: Type your message and press Enter or click Send
- **Multi-line Messages**: Press Shift+Enter for new lines
- **Clear Chat**: Use the Clear Chat button to start fresh
- **Save Messages**: Save the last bot response for later reference

## Features
- **Markdown Support**: Full markdown rendering in responses
- **Real-time Chat**: Instant responses with typing indicators
- **Memory Integration**: Responses are enhanced with context from your memory files
- **SEO Focus**: Specialized for SEO and content optimization queries
- **Prompt Library**: Save and reuse your favorite prompts

## Keyboard Shortcuts
- **Enter**: Send message
- **Shift+Enter**: New line
- **Ctrl+/**: Show this help (when implemented)

Need more help? Feel free to ask!`,
      sender: 'bot',
      timestamp: new Date()
    };
    setMessages(prev => [...prev, helpMessage]);
    setLastMessageWasFromUser(false); // Help message from bot, don't auto-scroll
  };

  const handleLoadPrompt = (content: string) => {
    setInputValue(content);
  };

  const handleSavePrompt = async (content: string) => {
    try {
      const response = await chatService.savePrompt(content);
      if (response.success) {
        // Trigger refresh of RightSidebar
        setRefreshTrigger(prev => prev + 1);
        setSaveStatus({message: 'Prompt saved successfully!', type: 'success'});
        setTimeout(() => setSaveStatus({message: '', type: null}), 3000);
      } else {
        console.error('Failed to save prompt:', response.message);
        setSaveStatus({message: 'Failed to save prompt. Please try again.', type: 'error'});
        setTimeout(() => setSaveStatus({message: '', type: null}), 4000);
      }
    } catch (error) {
      console.error('Error saving prompt:', error);
      setSaveStatus({message: 'Failed to save prompt. Please try again.', type: 'error'});
      setTimeout(() => setSaveStatus({message: '', type: null}), 4000);
    }
  };

  const handleUpdateModel = async () => {
    if (!modelInputValue.trim()) {
      setModelUpdateStatus({message: 'Please enter a model name', type: 'error'});
      setTimeout(() => setModelUpdateStatus({message: '', type: null}), 3000);
      return;
    }

    setIsUpdatingModel(true);
    try {
      const response = await chatService.updateModel(modelInputValue.trim());
      if (response.success) {
        setCurrentModel(response.model);
        setModelUpdateStatus({message: `Model updated to: ${response.model}`, type: 'success'});
        setTimeout(() => setModelUpdateStatus({message: '', type: null}), 3000);
      } else {
        setModelUpdateStatus({message: 'Failed to update model', type: 'error'});
        setTimeout(() => setModelUpdateStatus({message: '', type: null}), 3000);
      }
    } catch (error) {
      console.error('Error updating model:', error);
      setModelUpdateStatus({message: 'Failed to update model. Please try again.', type: 'error'});
      setTimeout(() => setModelUpdateStatus({message: '', type: null}), 3000);
    } finally {
      setIsUpdatingModel(false);
    }
  };

  const handleModelKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      handleUpdateModel();
    }
  };

  return (
    <ThemeProvider>
      <GlobalStyle />
      <EnhanceStatusMessage type={enhanceStatus.type}>
        {enhanceStatus.message}
      </EnhanceStatusMessage>
      <SaveStatusMessage type={saveStatus.type}>
        {saveStatus.message}
      </SaveStatusMessage>
      <AppContainer>
        <Sidebar
          onClearChat={handleClearChat}
          onSaveLast={handleSaveLastMessage}
          onShowHelp={handleShowHelp}
        />
        <MainContent>
          <Header>
            <HeaderContent>
              <HeaderLeft>
                <HeaderTitle>
                  <MessageSquare size={24} />
                  Project NEON
                </HeaderTitle>
              </HeaderLeft>
              <HeaderRight>
                <ModelSection>
                  <ModelHeader>
                    <ModelLabel htmlFor="model-input">AI Model</ModelLabel>
                  </ModelHeader>
                  <ModelInputContainer>
                    <ModelInput
                      id="model-input"
                      type="text"
                      value={modelInputValue}
                      disabled={isUpdatingModel}
                      onChange={(e) => {
                        setModelInputValue(e.target.value);
                        // Clear status message when user starts typing
                        if (modelUpdateStatus.type) {
                          setModelUpdateStatus({message: '', type: null});
                        }
                      }}
                      onKeyPress={handleModelKeyPress}
                      placeholder={isUpdatingModel ? "Updating..." : "Enter model name..."}
                    />
                    <ModelButton
                      onClick={handleUpdateModel}
                      disabled={isUpdatingModel}
                      isLoading={isUpdatingModel}
                      title={isUpdatingModel ? "Updating..." : "Update Model"}
                    >
                      {isUpdatingModel ? (
                        <Loader size={16} className="spinning-fast" />
                      ) : (
                        <Check size={16} />
                      )}
                    </ModelButton>
                  </ModelInputContainer>
                  <StatusMessage type={modelUpdateStatus.type}>
                    {modelUpdateStatus.message}
                  </StatusMessage>
                </ModelSection>
              </HeaderRight>
            </HeaderContent>
          </Header>
          <ChatInterface
            messages={messages}
            inputValue={inputValue}
            isLoading={isLoading}
            onInputChange={setInputValue}
            onSendMessage={handleSendMessage}
            onKeyPress={handleKeyPress}
            onEnhancePrompt={handleEnhancePrompt}
            isEnhancing={isEnhancing}
            messagesEndRef={messagesEndRef}
            onSavePrompt={handleSavePrompt}
          />
        </MainContent>
        <RightSidebar onLoadPrompt={handleLoadPrompt} refreshTrigger={refreshTrigger} />
      </AppContainer>

      <PromptEnhancerModal
        isOpen={showPromptEnhancer}
        optimizedPrompt={optimizedPrompt}
        onSelectPrompt={handleSelectEnhancedPrompt}
        onClose={handleClosePromptEnhancer}
        onSavePrompt={handleSavePrompt}
      />
    </ThemeProvider>
  );
};

export default App;
