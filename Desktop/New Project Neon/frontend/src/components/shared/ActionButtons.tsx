import React from 'react';
import styled from 'styled-components';
import { Trash2, HelpCircle, Save, FileText, Database, RefreshCw, Globe, FileSearch, Trash, Upload, RotateCw, Cloud, HardDrive, Settings } from 'lucide-react';

interface ActionButtonsProps {
  onClearChat: () => void;
  onSaveLast: () => void;
  onShowHelp: () => void;
  onRefreshMemory: () => void;
  onClearMemory: () => void;
  onScrapeUrl: () => void;
  onScrapeSitemap: () => void;
  onAddMemoryFile: () => void;
  onOpenSettings: () => void;
  // onBidirectionalSync?: () => void;
  // onGetSyncStatus?: () => void;
  // onClearCache?: () => void;
}

const ActionButtonsContainer = styled.div`
  padding: 1rem;
  border-bottom: 1px solid ${props => props.theme.border};
`;

const ActionButton = styled.button`
  width: 100%;
  padding: 0.875rem 1rem;
  margin-bottom: 0.5rem;
  background: ${props => props.theme.background.secondary};
  border: 1px solid ${props => props.theme.border};
  border-radius: 8px;
  color: ${props => props.theme.text.primary};
  font-size: 0.875rem;
  font-weight: 500;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 0.75rem;
  transition: all 0.2s ease;
  backdrop-filter: blur(10px);

  &:hover {
    background: ${props => props.theme.hover};
    border-color: ${props => props.theme.primary};
    transform: translateY(-1px);
  }

  &:active {
    transform: translateY(0);
  }

  &:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  &:last-child {
    margin-bottom: 0;
  }
`;

export const ActionButtons: React.FC<ActionButtonsProps> = ({
  onClearChat,
  onSaveLast,
  onShowHelp,
  onRefreshMemory,
  onClearMemory,
  onScrapeUrl,
  onScrapeSitemap,
  onAddMemoryFile,
  onOpenSettings
  // onBidirectionalSync,
  // onGetSyncStatus,
  // onClearCache
}) => {
  return (
    <ActionButtonsContainer>
      <ActionButton onClick={onClearChat}>
        <Trash2 size={16} />
        Clear Chat
      </ActionButton>
      <ActionButton onClick={onSaveLast}>
        <Save size={16} />
        Save Last Message
      </ActionButton>
      <ActionButton onClick={onShowHelp}>
        <HelpCircle size={16} />
        Help & Guide
      </ActionButton>
      <ActionButton onClick={onOpenSettings}>
        <Settings size={16} />
        Settings
      </ActionButton>
      <ActionButton onClick={onRefreshMemory}>
        <RefreshCw size={16} />
        Refresh Memory
      </ActionButton>
      <ActionButton onClick={onClearMemory}>
        <Trash size={16} />
        Clear Memory
      </ActionButton>
      <ActionButton onClick={onAddMemoryFile}>
        <Upload size={16} />
        Add Memory File
      </ActionButton>
      <ActionButton onClick={onScrapeUrl}>
        <Globe size={16} />
        Scrape URL
      </ActionButton>
      <ActionButton onClick={onScrapeSitemap}>
        <FileSearch size={16} />
        Scrape Sitemap
      </ActionButton>

      {/* Sync Section */}
      {/* {(onBidirectionalSync || onGetSyncStatus || onClearCache) && (
        <>
          <div style={{
            margin: '1rem 0 0.5rem 0',
            padding: '0.5rem 0',
            borderTop: '1px solid rgba(255, 255, 255, 0.1)',
            fontSize: '0.75rem',
            color: 'rgba(255, 255, 255, 0.6)',
            textAlign: 'center'
          }}>
            Sync Controls
          </div>
          {onBidirectionalSync && (
            <ActionButton onClick={onBidirectionalSync}>
              <RotateCw size={16} />
              Bidirectional Sync
            </ActionButton>
          )}
          {onGetSyncStatus && (
            <ActionButton onClick={onGetSyncStatus}>
              <Cloud size={16} />
              Sync Status
            </ActionButton>
          )}
          {onClearCache && (
            <ActionButton onClick={onClearCache}>
              <HardDrive size={16} />
              Clear Cache
            </ActionButton>
          )}
        </>
      )} */}
    </ActionButtonsContainer>
  );
};
