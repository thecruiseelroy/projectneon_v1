import React from 'react';
import styled from 'styled-components';
import { X, Copy, Check, Save } from 'lucide-react';

interface OptimizedPrompt {
  original: string;
  optimized: string;
}

interface PromptEnhancerModalProps {
  isOpen: boolean;
  optimizedPrompt: OptimizedPrompt | null;
  onSelectPrompt: (prompt: string) => void;
  onClose: () => void;
  onSavePrompt?: (content: string) => void;
}

const ModalOverlay = styled.div<{ isOpen: boolean }>`
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.8);
  display: ${props => props.isOpen ? 'flex' : 'none'};
  align-items: center;
  justify-content: center;
  z-index: 10000;
  backdrop-filter: blur(5px);
`;

const ModalContent = styled.div`
  background: rgba(0, 0, 0, 0.95);
  border: 1px solid rgba(29, 185, 84, 0.3);
  border-radius: 16px;
  padding: 2rem;
  max-width: 600px;
  width: 90%;
  max-height: 80vh;
  overflow-y: auto;
  backdrop-filter: blur(20px);

  @media (max-width: 768px) {
    padding: 1.5rem;
    width: 95%;
  }
`;

const ModalHeader = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  padding-bottom: 1rem;
`;

const ModalTitle = styled.h2`
  color: #1db954;
  margin: 0;
  font-size: 1.5rem;
  font-weight: 600;
`;

const CloseButton = styled.button`
  background: none;
  border: none;
  color: rgba(255, 255, 255, 0.7);
  cursor: pointer;
  padding: 0.5rem;
  border-radius: 8px;
  transition: all 0.2s ease;

  &:hover {
    background: rgba(255, 255, 255, 0.1);
    color: #ffffff;
  }
`;

const PromptCard = styled.div`
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  padding: 1.5rem;
  margin-bottom: 1rem;
  transition: all 0.2s ease;

  &:hover {
    border-color: rgba(29, 185, 84, 0.5);
    background: rgba(29, 185, 84, 0.05);
  }
`;

const PromptTitle = styled.h3`
  color: #1db954;
  margin: 0 0 0.5rem 0;
  font-size: 1.1rem;
  font-weight: 600;
`;

const PromptText = styled.p`
  color: #ffffff;
  margin: 0 0 1rem 0;
  line-height: 1.5;
  font-size: 0.95rem;
  background: rgba(255, 255, 255, 0.05);
  padding: 1rem;
  border-radius: 8px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  word-wrap: break-word;
`;

const ExplanationText = styled.p`
  color: rgba(255, 255, 255, 0.7);
  margin: 0 0 1rem 0;
  font-size: 0.9rem;
  line-height: 1.4;
  font-style: italic;
`;

const ButtonGroup = styled.div`
  display: flex;
  gap: 0.75rem;
  flex-wrap: wrap;
`;

const SelectButton = styled.button`
  background: #1db954;
  color: #ffffff;
  border: none;
  padding: 0.75rem 1.5rem;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.2s ease;
  flex: 1;
  min-width: 120px;

  &:hover {
    background: #1ed760;
    transform: translateY(-1px);
  }

  &:active {
    transform: translateY(0);
  }
`;

const CopyButton = styled.button<{ copied?: boolean }>`
  background: rgba(255, 255, 255, 0.1);
  color: ${props => props.copied ? '#1db954' : '#ffffff'};
  border: 1px solid rgba(255, 255, 255, 0.2);
  padding: 0.75rem 1rem;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-weight: 500;
  transition: all 0.2s ease;

  &:hover {
    background: rgba(255, 255, 255, 0.2);
    border-color: rgba(255, 255, 255, 0.3);
  }
`;

const SaveButton = styled.button`
  background: rgba(29, 185, 84, 0.1);
  color: #1db954;
  border: 1px solid rgba(29, 185, 84, 0.3);
  padding: 0.75rem 1rem;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-weight: 500;
  transition: all 0.2s ease;

  &:hover {
    background: rgba(29, 185, 84, 0.2);
    border-color: rgba(29, 185, 84, 0.5);
  }

  &:active {
    transform: translateY(1px);
  }
`;

const PromptEnhancerModal: React.FC<PromptEnhancerModalProps> = ({
  isOpen,
  optimizedPrompt,
  onSelectPrompt,
  onClose,
  onSavePrompt
}) => {
  const [copied, setCopied] = React.useState(false);

  const handleCopyPrompt = async (prompt: string) => {
    try {
      await navigator.clipboard.writeText(prompt);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (err) {
      console.error('Failed to copy text: ', err);
    }
  };

  const handleSavePrompt = () => {
    if (onSavePrompt && optimizedPrompt) {
      onSavePrompt(optimizedPrompt.optimized);
    }
  };

  if (!isOpen) return null;

  return (
    <ModalOverlay isOpen={isOpen} onClick={onClose}>
      <ModalContent onClick={e => e.stopPropagation()}>
        <ModalHeader>
          <ModalTitle>✨ Optimized Prompt</ModalTitle>
          <CloseButton onClick={onClose}>
            <X size={24} />
          </CloseButton>
        </ModalHeader>

        {!optimizedPrompt ? (
          <p style={{ color: 'rgba(255, 255, 255, 0.7)', textAlign: 'center' }}>
            No optimized prompt available.
          </p>
        ) : (
          <div>
            <PromptCard>
              <PromptTitle>Original Prompt</PromptTitle>
              <PromptText>{optimizedPrompt.original}</PromptText>
            </PromptCard>

            <PromptCard>
              <PromptTitle>✨ Optimized Version</PromptTitle>
              <ExplanationText>
                Your prompt has been enhanced with specific technical details, formatting requirements, and professional standards.
                <br /><br />
                <strong>🛡️ COMPLETELY ISOLATED AI INSTANCE:</strong> Enhanced using Claude-3-Haiku (different model from main chat).
                <br />
                <strong>🚫 NO SHARED CONTEXT:</strong> When executed, uses a completely separate AI instance with NO access to RAG, Supabase, or any external data sources.
              </ExplanationText>
              <PromptText>{optimizedPrompt.optimized}</PromptText>
              <ButtonGroup>
                <SelectButton onClick={() => onSelectPrompt(optimizedPrompt.optimized)}>
                  🚀 Execute Isolated Prompt
                </SelectButton>
                {onSavePrompt && (
                  <SaveButton onClick={handleSavePrompt}>
                    <Save size={16} />
                    Save Prompt
                  </SaveButton>
                )}
                <CopyButton
                  onClick={() => handleCopyPrompt(optimizedPrompt.optimized)}
                  copied={copied}
                >
                  {copied ? <Check size={16} /> : <Copy size={16} />}
                  {copied ? 'Copied!' : 'Copy'}
                </CopyButton>
              </ButtonGroup>
            </PromptCard>
          </div>
        )}
      </ModalContent>
    </ModalOverlay>
  );
};

export default PromptEnhancerModal;
