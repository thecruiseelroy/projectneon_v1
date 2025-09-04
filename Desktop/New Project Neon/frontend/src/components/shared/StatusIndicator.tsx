import React from 'react';
import styled from 'styled-components';
import { RefreshCw } from 'lucide-react';

interface StatusIndicatorProps {
  status: 'online' | 'offline' | 'loading';
  children: React.ReactNode;
  onRefresh?: () => void;
}

const StatusContainer = styled.div<{ status: 'online' | 'offline' | 'loading' }>`
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  padding: 0.75rem 1rem;
  background: ${props =>
    props.status === 'online' ? `${props.theme.success}1A` :
    props.status === 'offline' ? `${props.theme.error}1A` :
    `${props.theme.warning}1A`};
  border: 1px solid ${props =>
    props.status === 'online' ? `${props.theme.success}4D` :
    props.status === 'offline' ? `${props.theme.error}4D` :
    `${props.theme.warning}4D`};
  border-radius: 8px;
  margin: 1rem;
  font-size: 0.875rem;
  color: ${props =>
    props.status === 'online' ? props.theme.success :
    props.status === 'offline' ? props.theme.error :
    props.theme.warning};
`;

const StatusContent = styled.div`
  display: flex;
  align-items: center;
  gap: 0.5rem;
`;

const RefreshButton = styled.button`
  background: none;
  border: none;
  color: inherit;
  cursor: pointer;
  padding: 0.25rem;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background-color 0.2s;

  &:hover {
    background: rgba(255, 255, 255, 0.1);
  }

  &:active {
    transform: scale(0.95);
  }
`;

const StatusDot = styled.div<{ status: 'online' | 'offline' | 'loading' }>`
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: ${props =>
    props.status === 'online' ? props.theme.success :
    props.status === 'offline' ? props.theme.error :
    props.theme.warning};
  animation: ${props => props.status === 'loading' ? 'pulse 2s infinite' : 'none'};

  @keyframes pulse {
    0% { opacity: 1; }
    50% { opacity: 0.5; }
    100% { opacity: 1; }
  }
`;

export const StatusIndicator: React.FC<StatusIndicatorProps> = ({ status, children, onRefresh }) => {
  return (
    <StatusContainer status={status}>
      <StatusContent>
        <StatusDot status={status} />
        {children}
      </StatusContent>
      {(status === 'offline' || status === 'loading') && onRefresh && (
        <RefreshButton onClick={onRefresh} title="Retry connection">
          <RefreshCw size={14} />
        </RefreshButton>
      )}
    </StatusContainer>
  );
};
