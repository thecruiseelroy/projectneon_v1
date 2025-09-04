import React, { useState } from 'react';
import styled from 'styled-components';
import { FileSearch, X, RefreshCw } from 'lucide-react';

interface SitemapScrapeModalProps {
  isOpen: boolean;
  onClose: () => void;
  onDiscoverCollections: (sitemapUrl: string) => Promise<{ success: boolean; message?: string; data?: any }>;
  onOpenCollectionsModal: () => void;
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

export const SitemapScrapeModal: React.FC<SitemapScrapeModalProps> = ({
  isOpen,
  onClose,
  onDiscoverCollections,
  onOpenCollectionsModal,
  isLoading
}) => {
  const [sitemapInput, setSitemapInput] = useState('');

  const normalizeSitemapUrl = (input: string): string => {
    // Remove leading/trailing whitespace
    const trimmed = input.trim();

    // If it's already a full URL, return as-is
    if (trimmed.startsWith('http://') || trimmed.startsWith('https://')) {
      return trimmed;
    }

    // If it looks like a domain, add https:// and /sitemap.xml
    if (trimmed.includes('.') && !trimmed.includes('/')) {
      return `https://${trimmed}/sitemap.xml`;
    }

    // If it's a partial URL, add https://
    return `https://${trimmed}`;
  };

  const handleDiscoverCollections = async () => {
    if (!sitemapInput.trim()) return;

    const normalizedUrl = normalizeSitemapUrl(sitemapInput);
    console.log('Original input:', sitemapInput);
    console.log('Normalized URL:', normalizedUrl);

    try {
      console.log('Starting collections discovery for:', normalizedUrl);
      const result = await onDiscoverCollections(normalizedUrl);
      console.log('Collections discovery result:', result);

      if (result.success) {
        console.log('Collections discovered successfully, opening collections modal');
        setSitemapInput('');
        onClose();
        onOpenCollectionsModal();
      } else {
        console.error('Collections discovery failed:', result.message);
        // Show error message to user
        alert(`Failed to discover collections: ${result.message}`);
      }
    } catch (error) {
      console.error('Collections discovery error:', error);
      alert(`Error discovering collections: ${error}`);
    }
  };

  const handleSitemapInputKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleDiscoverCollections();
    }
  };

  const handleClose = () => {
    setSitemapInput('');
    onClose();
  };

  if (!isOpen) return null;

  return (
    <ModalOverlay>
      <ModalContent>
        <ModalHeader>
          <ModalTitle>
            <FileSearch size={20} />
            Scrape Sitemap
          </ModalTitle>
          <CloseButton onClick={handleClose}>
            <X size={20} />
          </CloseButton>
        </ModalHeader>

        <UrlInput
          type="url"
          placeholder="Enter sitemap URL (e.g., https://medicanhealth.com/sitemap.xml) or just domain (medicanhealth.com)"
          value={sitemapInput}
          onChange={(e) => setSitemapInput(e.target.value)}
          onKeyPress={handleSitemapInputKeyPress}
          disabled={isLoading}
        />

        <ModalButtons>
          <ModalButton variant="secondary" onClick={handleClose}>
            Cancel
          </ModalButton>
          <ModalButton
            variant="primary"
            onClick={handleDiscoverCollections}
            disabled={!sitemapInput.trim() || isLoading}
          >
            {isLoading ? (
              <>
                <RefreshCw size={16} className="spinning" />
                Discovering Collections...
              </>
            ) : (
              <>
                <FileSearch size={16} />
                Discover Collections
              </>
            )}
          </ModalButton>
        </ModalButtons>
      </ModalContent>
    </ModalOverlay>
  );
};
