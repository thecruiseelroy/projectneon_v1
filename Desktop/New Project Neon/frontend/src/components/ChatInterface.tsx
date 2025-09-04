import React, { forwardRef } from 'react';
import styled from 'styled-components';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { Send, Loader2, Copy, Check, Brain, Save } from 'lucide-react';
import { ChatMessage } from '../types';

interface ChatInterfaceProps {
  messages: ChatMessage[];
  inputValue: string;
  isLoading: boolean;
  onInputChange: (value: string) => void;
  onSendMessage: () => void;
  onKeyPress: (e: React.KeyboardEvent) => void;
  onEnhancePrompt?: () => void;
  isEnhancing?: boolean;
  messagesEndRef: React.RefObject<HTMLDivElement>;
  onSavePrompt?: (content: string) => void;
}

const ChatContainer = styled.div`
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
`;

const MessagesContainer = styled.div`
  flex: 1;
  overflow-y: auto;
  padding: 1rem;
  padding-bottom: 400px; /* Extra scrolling space below last message */
  display: flex;
  flex-direction: column;
  gap: 0.75rem;

  &::-webkit-scrollbar {
    width: 8px;
  }

  &::-webkit-scrollbar-track {
    background: rgba(255, 255, 255, 0.05);
    border-radius: 4px;
  }

  &::-webkit-scrollbar-thumb {
    background: ${props => props.theme.primary}66;
    border-radius: 4px;
    border: 1px solid ${props => props.theme.border};
  }

  &::-webkit-scrollbar-thumb:hover {
    background: ${props => props.theme.primary}99;
  }
`;

const MessageWrapper = styled.div<{ isUser: boolean }>`
  display: flex;
  justify-content: ${props => props.isUser ? 'flex-end' : 'flex-start'};
  margin-bottom: 0.25rem;
  position: relative;
`;

const CopyButton = styled.button<{ isCopied?: boolean }>`
  position: absolute;
  top: 0.5rem;
  right: 0.5rem;
  background: rgba(0, 0, 0, 0.5);
  border: 1px solid ${props => props.theme.border};
  border-radius: 8px;
  color: ${props => props.isCopied ? props.theme.success : props.theme.text.primary};
  cursor: pointer;
  padding: 0.25rem;
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: all 0.2s ease;
  backdrop-filter: blur(5px);

  &:hover {
    background: rgba(0, 0, 0, 0.7);
    opacity: 1 !important;
  }

  ${MessageWrapper}:hover & {
    opacity: 0.7;
  }
`;

const SaveButton = styled.button`
  position: absolute;
  top: 0.5rem;
  left: 0.5rem;
  background: rgba(0, 0, 0, 0.5);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 8px;
  color: #ffffff;
  cursor: pointer;
  padding: 0.25rem;
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: all 0.2s ease;
  backdrop-filter: blur(5px);

  &:hover {
    background: rgba(0, 0, 0, 0.7);
    opacity: 1 !important;
    border-color: ${props => props.theme.primary};
  }

  ${MessageWrapper}:hover & {
    opacity: 0.7;
  }
`;

const MessageBubble = styled.div<{ isUser: boolean }>`
  max-width: ${props => props.isUser ? '70%' : '90%'};
  padding: 0.75rem 1rem;
  border-radius: 16px;
  background: ${props => props.isUser
    ? '#000000'
    : 'rgba(255, 255, 255, 0.05)'};
  border: ${props => props.isUser ? 'none' : '1px solid rgba(255, 255, 255, 0.1)'};
  backdrop-filter: blur(10px);
  word-wrap: break-word;
  white-space: pre-line;

  @media (max-width: 768px) {
    max-width: ${props => props.isUser ? '85%' : '95%'};
    padding: 0.625rem 0.875rem;
  }
`;

const MessageContent = styled.div<{ isUser: boolean }>`
  color: ${props => props.isUser ? '#ffffff' : '#ffffff'};
  font-weight: ${props => props.isUser ? '500' : '400'};
  line-height: 1.4;

  h1, h2, h3, h4, h5, h6 {
    color: ${props => props.isUser ? '#d1d5db' : props.theme.text.accent};
    margin-top: 0.75rem;
    margin-bottom: 0.25rem;
    font-weight: ${props => props.isUser ? '700' : '600'};
  }

  h1 { font-size: 1.375rem; }
  h2 { font-size: 1.125rem; }
  h3 { font-size: 1rem; }

  p {
    margin: 0.125rem 0;
  }

  ul, ol {
    margin: 0.25rem 0;
    padding-left: 1.25rem;
  }

  li {
    margin: 0.125rem 0;
  }

  code {
    background: rgba(0, 0, 0, 0.3);
    padding: 0.125rem 0.25rem;
    border-radius: 4px;
    font-family: 'Courier New', monospace;
    font-size: 0.9em;
  }

  pre {
    background: rgba(0, 0, 0, 0.5);
    padding: 1rem;
    border-radius: 8px;
    overflow-x: auto;
    margin: 0.5rem 0;

    code {
      background: transparent;
      padding: 0;
    }
  }

  blockquote {
    border-left: 3px solid ${props => props.theme.primary};
    padding-left: 1rem;
    margin: 0.5rem 0;
    color: rgba(255, 255, 255, 0.8);
  }

  strong {
    font-weight: ${props => props.isUser ? '700' : '600'};
    color: ${props => props.isUser ? '#e5e7eb' : props.theme.text.accent};
  }

  em {
    font-style: italic;
  }

  a {
    color: ${props => props.isUser ? '#d1d5db' : '#00bfff'};
    text-decoration: none;

    &:hover {
      text-decoration: underline;
    }
  }
`;

const MessageTimestamp = styled.div<{ isUser: boolean }>`
  font-size: 0.75rem;
  color: ${props => props.isUser ? 'rgba(209, 213, 219, 0.8)' : 'rgba(255, 255, 255, 0.6)'};
  margin-top: 0.125rem;
  text-align: ${props => props.isUser ? 'right' : 'left'};
`;

const InputContainer = styled.div`
  padding: 1rem 1.25rem;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
  background: rgba(0, 0, 0, 0.4);
  backdrop-filter: blur(12px);
  position: fixed;
  bottom: 0;
  left: 245px;
  right: 245px;
  z-index: 2000;
  max-width: none;
  box-shadow: 0 -4px 20px rgba(0, 0, 0, 0.15);

  @media (max-width: 1024px) {
    left: 230px;
    right: 230px;
  }

  @media (max-width: 768px) {
    left: 0;
    right: 0;
    padding: 0.875rem 1rem;
  }
`;

const InputWrapper = styled.div`
  display: flex;
  align-items: flex-end;
  gap: 0.75rem;
  max-width: 900px;
  margin: 0 auto;
  width: 100%;

  @media (max-width: 768px) {
    max-width: none;
    gap: 0.5rem;
  }
`;

const InputAndButtons = styled.div`
  display: flex;
  align-items: flex-end;
  gap: 0.5rem;
  flex: 1;
  min-width: 0; /* Allow flex item to shrink below content size */
`;

const ButtonContainer = styled.div`
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  align-items: center;
`;

const MessageInput = styled.textarea`
  flex: 1;
  padding: 1.25rem 1.5rem;
  border: 2px solid rgba(255, 255, 255, 0.08);
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.03);
  color: #ffffff;
  font-family: 'SF Pro Display', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  font-size: 1rem;
  font-weight: 400;
  line-height: 1.6;
  letter-spacing: -0.01em;
  resize: none;
  min-height: 120px;
  max-height: 280px;
  outline: none;
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow: inset 0 1px 3px rgba(0, 0, 0, 0.1);

  &::placeholder {
    color: rgba(255, 255, 255, 0.4);
    font-weight: 400;
    letter-spacing: -0.005em;
  }

  &:focus {
    border-color: ${props => props.theme.primary};
    background: rgba(255, 255, 255, 0.05);
    box-shadow: inset 0 1px 3px rgba(0, 0, 0, 0.1), 0 0 0 3px ${props => props.theme.primary}1A;
    transform: translateY(-1px);
  }

  &:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    transform: none;
  }

  /* Better text selection */
  &::selection {
    background: rgba(29, 185, 84, 0.3);
    color: #ffffff;
  }

  /* Smooth scrolling for long text */
  &::-webkit-scrollbar {
    width: 6px;
  }

  &::-webkit-scrollbar-track {
    background: rgba(255, 255, 255, 0.05);
    border-radius: 3px;
  }

  &::-webkit-scrollbar-thumb {
    background: rgba(29, 185, 84, 0.3);
    border-radius: 3px;
  }

  &::-webkit-scrollbar-thumb:hover {
    background: rgba(29, 185, 84, 0.5);
  }
`;

const SendButton = styled.button<{ disabled: boolean }>`
  width: 48px;
  height: 48px;
  border: none;
  border-radius: 12px;
  background: ${props => props.disabled ? 'rgba(255, 255, 255, 0.08)' : '#ffffff'};
  color: ${props => props.disabled ? '#ffffff' : '#000000'};
  cursor: ${props => props.disabled ? 'not-allowed' : 'pointer'};
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
  flex-shrink: 0;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);

  &:hover:not(:disabled) {
    background: rgba(255, 255, 255, 0.9);
    transform: translateY(-2px);
    box-shadow: 0 4px 16px rgba(255, 255, 255, 0.3);
  }

  &:active:not(:disabled) {
    transform: translateY(0);
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  }

  &:disabled {
    opacity: 0.4;
    cursor: not-allowed;
  }
`;

const EnhanceButton = styled.button<{ disabled: boolean }>`
  width: 48px;
  height: 48px;
  border: none;
  border-radius: 12px;
  background: ${props => props.disabled ? 'rgba(255, 255, 255, 0.08)' : '#ffffff'};
  color: ${props => props.disabled ? '#ffffff' : '#000000'};
  cursor: ${props => props.disabled ? 'not-allowed' : 'pointer'};
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
  flex-shrink: 0;
  backdrop-filter: blur(10px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);

  &:hover:not(:disabled) {
    background: rgba(255, 255, 255, 0.9);
    transform: translateY(-2px);
    box-shadow: 0 4px 16px rgba(255, 255, 255, 0.3);
  }

  &:active:not(:disabled) {
    transform: translateY(0);
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  }

  &:disabled {
    opacity: 0.4;
    cursor: not-allowed;
  }
`;

const LoadingIndicator = styled.div`
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1rem;
  color: ${props => props.theme.primary};
`;

const TypingIndicator = styled.div`
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 1rem 1.25rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 18px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  max-width: 70%;
  backdrop-filter: blur(10px);
`;

const TypingDots = styled.div`
  display: flex;
  gap: 4px;

  span {
    width: 6px;
    height: 6px;
    background: ${props => props.theme.primary};
    border-radius: 50%;
    animation: typing 1.4s infinite ease-in-out;

    &:nth-child(1) { animation-delay: -0.32s; }
    &:nth-child(2) { animation-delay: -0.16s; }
    &:nth-child(3) { animation-delay: 0s; }
  }

  @keyframes typing {
    0%, 80%, 100% {
      transform: scale(0);
      opacity: 0.5;
    }
    40% {
      transform: scale(1);
      opacity: 1;
    }
  }
`;

const ChatInterface: React.FC<ChatInterfaceProps> = ({
  messages,
  inputValue,
  isLoading,
  onInputChange,
  onSendMessage,
  onKeyPress,
  onEnhancePrompt,
  isEnhancing = false,
  messagesEndRef,
  onSavePrompt
}) => {
  const [copiedMessageId, setCopiedMessageId] = React.useState<string | null>(null);

  const handleInputChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    onInputChange(e.target.value);
    // Auto-resize textarea
    e.target.style.height = 'auto';
    e.target.style.height = Math.min(e.target.scrollHeight, 280) + 'px';
  };

  const copyToClipboard = async (text: string, messageId: string) => {
    try {
      await navigator.clipboard.writeText(text);
      setCopiedMessageId(messageId);
      setTimeout(() => setCopiedMessageId(null), 2000); // Reset after 2 seconds
    } catch (err) {
      console.error('Failed to copy text: ', err);
      // Fallback for older browsers
      const textArea = document.createElement('textarea');
      textArea.value = text;
      document.body.appendChild(textArea);
      textArea.select();
      document.execCommand('copy');
      document.body.removeChild(textArea);
      setCopiedMessageId(messageId);
      setTimeout(() => setCopiedMessageId(null), 2000);
    }
  };

  const handleSavePrompt = (content: string) => {
    if (onSavePrompt) {
      onSavePrompt(content);
    }
  };

  return (
    <ChatContainer>
      <MessagesContainer>
        {messages.length === 0 && (
          <MessageWrapper isUser={false}>
            <MessageBubble isUser={false}>
              <MessageContent isUser={false}>
                <h3>Welcome to Neon Chatbot! 👋</h3>
                <p>I'm your AI assistant specialized in SEO and content optimization. Ask me anything!</p>
                <p><strong>Tips:</strong></p>
                <ul>
                  <li>Type your message and press Enter to send</li>
                  <li>Use Shift+Enter for multi-line messages</li>
                  <li>I have access to your memory files for context</li>
                </ul>
              </MessageContent>
            </MessageBubble>
          </MessageWrapper>
        )}

        {messages.map((message) => (
          <MessageWrapper key={message.id} isUser={message.sender === 'user'}>
            <MessageBubble isUser={message.sender === 'user'}>
              <MessageContent isUser={message.sender === 'user'}>
                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                  {message.content}
                </ReactMarkdown>
              </MessageContent>
              <MessageTimestamp isUser={message.sender === 'user'}>
                {message.timestamp.toLocaleTimeString([], {
                  hour: '2-digit',
                  minute: '2-digit'
                })}
              </MessageTimestamp>
            </MessageBubble>
            {message.sender === 'bot' && (
              <CopyButton
                onClick={() => copyToClipboard(message.content, message.id)}
                isCopied={copiedMessageId === message.id}
                title="Copy to clipboard"
              >
                {copiedMessageId === message.id ? (
                  <Check size={14} />
                ) : (
                  <Copy size={14} />
                )}
              </CopyButton>
            )}
            {message.sender === 'user' && onSavePrompt && (
              <SaveButton
                onClick={() => handleSavePrompt(message.content)}
                title="Save prompt to library"
                style={{ opacity: 1, background: 'rgba(29, 185, 84, 0.5)' }} // Temporary visibility for testing
              >
                <Save size={14} />
              </SaveButton>
            )}
          </MessageWrapper>
        ))}

        {isLoading && (
          <TypingIndicator>
            <TypingDots>
              <span></span>
              <span></span>
              <span></span>
            </TypingDots>
            <span style={{ color: 'rgba(255, 255, 255, 0.7)' }}>Thinking...</span>
          </TypingIndicator>
        )}

        <div ref={messagesEndRef} />
      </MessagesContainer>

      <InputContainer>
        <InputWrapper>
          <InputAndButtons>
            <MessageInput
              value={inputValue}
              onChange={handleInputChange}
              onKeyPress={onKeyPress}
              placeholder="Type your message here..."
              disabled={isLoading}
              rows={1}
            />
          </InputAndButtons>
          <ButtonContainer>
            <EnhanceButton
              onClick={onEnhancePrompt}
              disabled={!inputValue.trim() || isLoading || isEnhancing}
              title="Enhance prompt with AI suggestions"
            >
              {isEnhancing ? <Loader2 size={20} className="spinning" /> : <Brain size={20} />}
            </EnhanceButton>
            <SendButton
              onClick={onSendMessage}
              disabled={!inputValue.trim() || isLoading}
            >
              {isLoading ? <Loader2 size={20} /> : <Send size={20} />}
            </SendButton>
          </ButtonContainer>
        </InputWrapper>
      </InputContainer>
    </ChatContainer>
  );
};

export default ChatInterface;
