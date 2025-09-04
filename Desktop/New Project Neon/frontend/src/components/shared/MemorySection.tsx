import React from 'react';
import styled from 'styled-components';
import { FileText, Trash2 } from 'lucide-react';
import { MemoryFile } from '../../types';

interface MemorySectionProps {
  memoryFiles: MemoryFile[];
  isLoadingFiles: boolean;
  onDeleteFile: (filename: string) => void;
}

const MemorySectionContainer = styled.div`
  flex: 1;
  padding: 1rem;
  overflow-y: auto;

  &::-webkit-scrollbar {
    width: 4px;
  }

  &::-webkit-scrollbar-track {
    background: rgba(255, 255, 255, 0.1);
    border-radius: 2px;
  }

  &::-webkit-scrollbar-thumb {
    background: ${props => props.theme.primary}80;
    border-radius: 2px;
  }
`;

const MemoryTitle = styled.h3`
  margin: 0 0 1rem 0;
  font-size: 1rem;
  font-weight: 600;
  color: #ffffff;
  display: flex;
  align-items: center;
  gap: 0.5rem;
`;

const MemoryFileItem = styled.div`
  padding: 0.75rem;
  margin-bottom: 0.5rem;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.05);
  border-radius: 6px;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: space-between;

  &:hover {
    background: rgba(255, 255, 255, 0.06);
    border-color: ${props => props.theme.border};
  }

  &:last-child {
    margin-bottom: 0;
  }
`;

const MemoryFileContent = styled.div`
  flex: 1;
`;

const DeleteButton = styled.button`
  background: none;
  border: none;
  color: rgba(255, 255, 255, 0.4);
  cursor: pointer;
  padding: 0.25rem;
  border-radius: 4px;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;

  &:hover {
    color: #ff6b6b;
    background: rgba(255, 107, 107, 0.1);
  }

  &:active {
    transform: scale(0.95);
  }
`;

const MemoryFileName = styled.div`
  font-size: 0.875rem;
  font-weight: 500;
  color: #ffffff;
  margin-bottom: 0.25rem;
  word-break: break-word;
`;

const MemoryFileSize = styled.div`
  font-size: 0.75rem;
  color: rgba(255, 255, 255, 0.6);
  margin-bottom: 0.25rem;
`;

const MemoryFileStats = styled.div`
  font-size: 0.75rem;
  color: ${props => props.theme.text.secondary};
  display: flex;
  gap: 1rem;
`;

const StorageTypeBadge = styled.span<{ type: string }>`
  font-size: 0.7rem;
  padding: 0.125rem 0.375rem;
  border-radius: 3px;
  background: ${props =>
    props.type === 'supabase' ? `${props.theme.success}33` :
    props.type === 'csv' ? `${props.theme.warning}33` : 'rgba(108, 117, 125, 0.2)'};
  color: ${props =>
    props.type === 'supabase' ? props.theme.success :
    props.type === 'csv' ? props.theme.warning : '#6c757d'};
  border: 1px solid ${props =>
    props.type === 'supabase' ? `${props.theme.success}4D` :
    props.type === 'csv' ? `${props.theme.warning}4D` : 'rgba(108, 117, 125, 0.3)'};
`;

const formatFileSize = (bytes: number): string => {
  if (bytes === 0) return '0 B';
  const k = 1024;
  const sizes = ['B', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
};

export const MemorySection: React.FC<MemorySectionProps> = ({
  memoryFiles,
  isLoadingFiles,
  onDeleteFile
}) => {
  return (
    <MemorySectionContainer>
      <MemoryTitle>
        <FileText size={16} />
        Memory Files ({memoryFiles.length})
      </MemoryTitle>

      {isLoadingFiles ? (
        <div style={{ textAlign: 'center', padding: '2rem', color: 'rgba(255, 255, 255, 0.6)' }}>
          Loading files...
        </div>
      ) : memoryFiles.length === 0 ? (
        <div style={{ textAlign: 'center', padding: '2rem', color: 'rgba(255, 255, 255, 0.6)' }}>
          No memory files found
        </div>
      ) : (
        memoryFiles.map((file, index) => (
          <MemoryFileItem key={index}>
            <MemoryFileContent>
              <MemoryFileName>
                {file.name}
                {file.storage_type && (
                  <StorageTypeBadge type={file.storage_type}>
                    {file.storage_type.toUpperCase()}
                  </StorageTypeBadge>
                )}
              </MemoryFileName>
              <MemoryFileSize>{formatFileSize(file.size)}</MemoryFileSize>
              {file.record_count !== undefined && (
                <MemoryFileStats>
                  <span>{file.record_count} records</span>
                  {file.scraped_pages !== undefined && (
                    <span>{file.scraped_pages} scraped</span>
                  )}
                  {file.failed_pages !== undefined && file.failed_pages > 0 && (
                    <span style={{ color: '#ff6b6b' }}>{file.failed_pages} failed</span>
                  )}
                </MemoryFileStats>
              )}
            </MemoryFileContent>
            <DeleteButton
              onClick={() => onDeleteFile(file.name)}
              title={`Delete ${file.name}`}
            >
              <Trash2 size={14} />
            </DeleteButton>
          </MemoryFileItem>
        ))
      )}
    </MemorySectionContainer>
  );
};
