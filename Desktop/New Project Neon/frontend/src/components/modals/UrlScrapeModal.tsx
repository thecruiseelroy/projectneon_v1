import React, { useState } from 'react';
import styled from 'styled-components';
import { Globe, X, RefreshCw } from 'lucide-react';

interface UrlScrapeModalProps {
  isOpen: boolean;
  onClose: () => void;
  onScrape: (url: string) => Promise<{ success: boolean; message?: string; data?: any }>;
  isLoading: boolean;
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
  z-index: 1000;
  backdrop-filter: blur(5px);
`;

const ModalContent = styled.div`
  background: rgba(0, 0, 0, 0.95);
  border: 1px solid rgba(29, 185, 84, 0.3);
  border-radius: 12px;
  padding: 2rem;
  width: 90%;
  max-width: 500px;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.5);
`;

const ModalHeader = styled.div`
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 1.5rem;
`;

const ModalTitle = styled.h3`
  margin: 0;
  color: #1db954;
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

const UrlInput = styled.input`
  width: 100%;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  color: #ffffff;
  font-size: 1rem;
  margin-bottom: 1rem;

  &:focus {
    outline: none;
    border-color: #1db954;
    box-shadow: 0 0 0 2px rgba(29, 185, 84, 0.2);
  }

  &::placeholder {
    color: rgba(255, 255, 255, 0.5);
  }
`;

const ModalButtons = styled.div`
  display: flex;
  gap: 1rem;
  justify-content: flex-end;
`;

const ModalButton = styled.button<{ variant?: 'primary' | 'secondary' }>`
  padding: 0.75rem 1.5rem;
  border: 1px solid ${props => props.variant === 'primary' ? '#1db954' : 'rgba(255, 255, 255, 0.1)'};
  background: ${props => props.variant === 'primary' ? 'rgba(29, 185, 84, 0.1)' : 'transparent'};
  color: #ffffff;
  border-radius: 6px;
  font-size: 0.875rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  gap: 0.5rem;

  &:hover {
    background: ${props => props.variant === 'primary' ? 'rgba(29, 185, 84, 0.2)' : 'rgba(255, 255, 255, 0.05)'};
    border-color: ${props => props.variant === 'primary' ? '#1db954' : 'rgba(255, 255, 255, 0.2)'};
  }

  &:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
`;

export const UrlScrapeModal: React.FC<UrlScrapeModalProps> = ({
  isOpen,
  onClose,
  onScrape,
  isLoading
}) => {
  const [urlInput, setUrlInput] = useState('');

  const handleScrape = async () => {
    if (!urlInput.trim()) return;

    try {
      const result = await onScrape(urlInput);
      if (result.success) {
        setUrlInput('');
        onClose();
      }
    } catch (error) {
      console.error('Scraping error:', error);
    }
  };

  const handleUrlInputKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleScrape();
    }
  };

  const handleClose = () => {
    setUrlInput('');
    onClose();
  };

  if (!isOpen) return null;

  return (
    <ModalOverlay>
      <ModalContent>
        <ModalHeader>
          <ModalTitle>
            <Globe size={20} />
            Scrape URL
          </ModalTitle>
          <CloseButton onClick={handleClose}>
            <X size={20} />
          </CloseButton>
        </ModalHeader>

        <UrlInput
          type="url"
          placeholder="Enter website URL (with or without https://)"
          value={urlInput}
          onChange={(e) => setUrlInput(e.target.value)}
          onKeyPress={handleUrlInputKeyPress}
          disabled={isLoading}
        />

        <ModalButtons>
          <ModalButton variant="secondary" onClick={handleClose}>
            Cancel
          </ModalButton>
          <ModalButton
            variant="primary"
            onClick={handleScrape}
            disabled={!urlInput.trim() || isLoading}
          >
            {isLoading ? (
              <>
                <RefreshCw size={16} className="spinning" />
                Scraping...
              </>
            ) : (
              <>
                <Globe size={16} />
                Scrape & Save
              </>
            )}
          </ModalButton>
        </ModalButtons>
      </ModalContent>
    </ModalOverlay>
  );
};
