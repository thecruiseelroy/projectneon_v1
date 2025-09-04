import React, { useState, useEffect } from 'react';
import styled from 'styled-components';
import { BookOpen, Plus, Trash2, Edit2, X, Search, ChevronDown, SortAsc, SortDesc, X as XIcon, Brain, Loader2, Sparkles } from 'lucide-react';

interface Prompt {
  id: string;
  title: string;
  content: string;
  tags: string[];
  createdAt: Date;
}

interface RightSidebarProps {
  onLoadPrompt: (content: string) => void;
  refreshTrigger?: number;
}

const RightSidebarContainer = styled.div<{ isOpen?: boolean; isMobile?: boolean }>`
  width: 40%;
  min-width: 320px;
  max-width: 500px;
  background: ${props => props.theme.background.secondary}CC;
  border-left: 1px solid ${props => props.theme.border};
  display: flex;
  flex-direction: column;
  backdrop-filter: blur(10px);
  position: relative;
  z-index: 1000;

  @media (max-width: 1024px) {
    min-width: 300px;
    max-width: 450px;
  }

  @media (max-width: 768px) {
    position: fixed;
    top: 0;
    right: 0;
    height: 100vh;
    width: 320px;
    z-index: 1000;
    transform: ${props => props.isOpen ? 'translateX(0)' : 'translateX(100%)'};
    transition: transform 0.3s ease;
  }
`;

const MobileMenuButton = styled.button`
  display: none;
  position: fixed;
  top: 1rem;
  right: 1rem;
  z-index: 1001;
  background: ${props => props.theme.primary}1A;
  border: 1px solid ${props => props.theme.primary}4D;
  border-radius: 8px;
  color: ${props => props.theme.primary};
  padding: 0.75rem;
  cursor: pointer;
  backdrop-filter: blur(10px);
  transition: all 0.2s ease;

  &:hover {
    background: ${props => props.theme.primary}33;
    border-color: ${props => props.theme.primary}80;
  }

  @media (max-width: 768px) {
    display: flex;
    align-items: center;
    justify-content: center;
  }
`;

const SidebarOverlay = styled.div<{ isOpen: boolean }>`
  display: none;

  @media (max-width: 768px) {
    display: ${props => props.isOpen ? 'block' : 'none'};
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.5);
    z-index: 999;
    backdrop-filter: blur(2px);
  }
`;

const SidebarHeader = styled.div`
  padding: 1.5rem 1rem;
  border-bottom: 1px solid ${props => props.theme.border};
`;

const SidebarTitle = styled.h2`
  margin: 0;
  font-size: 1.125rem;
  font-weight: 600;
  color: ${props => props.theme.text.accent};
  display: flex;
  align-items: center;
  gap: 0.5rem;
`;

const PromptLibraryContainer = styled.div`
  flex: 1;
  overflow-y: auto;
  padding: 0.75rem;
`;

const PromptLibraryHeader = styled.div`
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 1rem;
`;

const SearchAndFilterContainer = styled.div`
  display: flex;
  gap: 0.75rem;
  margin-bottom: 1rem;
  flex-wrap: wrap;

  @media (max-width: 768px) {
    flex-direction: column;
    gap: 0.5rem;
  }
`;

const SearchContainer = styled.div`
  position: relative;
  flex: 1;
  min-width: 200px;

  @media (max-width: 768px) {
    min-width: unset;
  }
`;

const SearchInput = styled.input`
  width: 100%;
  padding: 0.5rem 0.75rem 0.5rem 2.5rem;
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.05);
  color: #ffffff;
  font-size: 0.875rem;
  outline: none;
  transition: all 0.2s ease;

  &::placeholder {
    color: rgba(255, 255, 255, 0.5);
  }

  &:focus {
    border-color: #1db954;
    background: rgba(255, 255, 255, 0.08);
    box-shadow: 0 0 0 2px rgba(29, 185, 84, 0.2);
  }
`;

const SearchIcon = styled(Search)`
  position: absolute;
  left: 0.75rem;
  top: 50%;
  transform: translateY(-50%);
  color: rgba(255, 255, 255, 0.5);
  width: 16px;
  height: 16px;
`;

const ClearSearchButton = styled.button`
  position: absolute;
  right: 0.75rem;
  top: 50%;
  transform: translateY(-50%);
  background: none;
  border: none;
  color: rgba(255, 255, 255, 0.5);
  cursor: pointer;
  padding: 0.25rem;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;

  &:hover {
    color: rgba(255, 255, 255, 0.8);
    background: rgba(255, 255, 255, 0.1);
  }
`;

const TagContainer = styled.div`
  display: flex;
  flex-wrap: wrap;
  gap: 0.25rem;
  margin: 0.5rem 0;
  max-height: 60px;
  overflow-y: auto;
`;

const Tag = styled.span<{ clickable?: boolean; selected?: boolean }>`
  display: inline-flex;
  align-items: center;
  gap: 0.25rem;
  background: ${props => props.selected ? props.theme.hover : `${props.theme.primary}1A`};
  border: 1px solid ${props => props.selected ? props.theme.primary : `${props.theme.primary}4D`};
  color: ${props => props.selected ? props.theme.primary : props.theme.primary};
  padding: 0.125rem 0.375rem;
  border-radius: 12px;
  font-size: 0.7rem;
  font-weight: 500;
  white-space: nowrap;
  cursor: ${props => props.clickable ? 'pointer' : 'default'};
  transition: all 0.2s ease;

  &:hover {
    ${props => props.clickable && `
      background: ${props.theme.primary}33;
      border-color: ${props.theme.primary}80;
      transform: translateY(-1px);
    `}
  }
`;

const TagRemoveButton = styled.button`
  background: none;
  border: none;
  color: ${props => props.theme.primary};
  cursor: pointer;
  padding: 0;
  margin-left: 0.125rem;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  width: 12px;
  height: 12px;
  transition: all 0.2s ease;

  &:hover {
    background: rgba(255, 255, 255, 0.2);
    transform: scale(1.2);
  }
`;

const TagInputContainer = styled.div`
  position: relative;
  margin-bottom: 1rem;
`;

const TagInput = styled.input`
  width: 100%;
  padding: 0.5rem 2.5rem 0.5rem 0.75rem;
  border: 1px solid ${props => props.theme.border};
  border-radius: 8px;
  background: ${props => props.theme.background.secondary};
  color: ${props => props.theme.text.primary};
  font-size: 0.875rem;
  outline: none;
  transition: all 0.2s ease;

  &::placeholder {
    color: ${props => props.theme.text.secondary};
  }

  &:focus {
    border-color: ${props => props.theme.primary};
    background: ${props => props.theme.background.secondary};
    box-shadow: 0 0 0 2px ${props => props.theme.primary}33;
  }
`;

const TagAddButton = styled.button`
  position: absolute;
  right: 0.5rem;
  top: 50%;
  transform: translateY(-50%);
  background: ${props => props.theme.primary}1A;
  border: 1px solid ${props => props.theme.primary}4D;
  border-radius: 6px;
  color: ${props => props.theme.primary};
  cursor: pointer;
  padding: 0.25rem 0.5rem;
  font-size: 0.75rem;
  font-weight: 500;
  transition: all 0.2s ease;

  &:hover {
    background: ${props => props.theme.primary}33;
    border-color: ${props => props.theme.primary}80;
  }

  &:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
`;

const TagSuggestions = styled.div<{ isOpen: boolean }>`
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  background: rgba(0, 0, 0, 0.9);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 8px;
  margin-top: 0.25rem;
  z-index: 1000;
  backdrop-filter: blur(10px);
  opacity: ${props => props.isOpen ? 1 : 0};
  transform: ${props => props.isOpen ? 'translateY(0)' : 'translateY(-10px)'};
  pointer-events: ${props => props.isOpen ? 'auto' : 'none'};
  transition: all 0.2s ease;
  max-height: 150px;
  overflow-y: auto;
`;

const TagSuggestion = styled.button`
  width: 100%;
  padding: 0.5rem 0.75rem;
  border: none;
  background: transparent;
  color: ${props => props.theme.text.primary};
  text-align: left;
  font-size: 0.875rem;
  cursor: pointer;
  transition: all 0.2s ease;

  &:hover {
    background: ${props => props.theme.hover};
    color: ${props => props.theme.primary};
  }

  &:first-child {
    border-radius: 6px 6px 0 0;
  }

  &:last-child {
    border-radius: 0 0 6px 6px;
  }

  &:not(:last-child) {
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  }
`;

const EnhanceButton = styled.button<{ disabled?: boolean }>`
  background: ${props => props.theme.primary}1A;
  border: 1px solid ${props => props.theme.primary}4D;
  border-radius: 8px;
  color: ${props => props.theme.primary};
  padding: 0.5rem 0.75rem;
  cursor: ${props => props.disabled ? 'not-allowed' : 'pointer'};
  display: flex;
  align-items: center;
  gap: 0.375rem;
  font-size: 0.875rem;
  font-weight: 500;
  transition: all 0.2s ease;
  opacity: ${props => props.disabled ? 0.5 : 1};

  &:hover:not(:disabled) {
    background: ${props => props.theme.primary}33;
    border-color: ${props => props.theme.primary}80;
    transform: translateY(-1px);
  }

  &:active:not(:disabled) {
    transform: translateY(0);
  }
`;

const TitleActions = styled.div`
  display: flex;
  gap: 0.5rem;
  align-items: center;
`;

const ContentActions = styled.div`
  display: flex;
  gap: 0.5rem;
  align-items: center;
  margin-top: 0.5rem;
`;

const SortContainer = styled.div`
  position: relative;
  min-width: 150px;

  @media (max-width: 768px) {
    min-width: unset;
  }
`;

const SortButton = styled.button`
  width: 100%;
  padding: 0.5rem 0.75rem 0.5rem 2.5rem;
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.05);
  color: #ffffff;
  font-size: 0.875rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: space-between;
  transition: all 0.2s ease;

  &:hover {
    border-color: rgba(29, 185, 84, 0.3);
    background: rgba(255, 255, 255, 0.08);
  }

  &:focus {
    outline: none;
    border-color: #1db954;
    box-shadow: 0 0 0 2px rgba(29, 185, 84, 0.2);
  }
`;

const SortIcon = styled.div`
  position: absolute;
  left: 0.75rem;
  top: 50%;
  transform: translateY(-50%);
  display: flex;
  align-items: center;
  justify-content: center;
`;

const SortDropdown = styled.div<{ isOpen: boolean }>`
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  background: rgba(0, 0, 0, 0.9);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 8px;
  margin-top: 0.25rem;
  z-index: 1000;
  backdrop-filter: blur(10px);
  opacity: ${props => props.isOpen ? 1 : 0};
  transform: ${props => props.isOpen ? 'translateY(0)' : 'translateY(-10px)'};
  pointer-events: ${props => props.isOpen ? 'auto' : 'none'};
  transition: all 0.2s ease;
`;

const SortOption = styled.button<{ active?: boolean }>`
  width: 100%;
  padding: 0.75rem 1rem;
  border: none;
  background: ${props => props.active ? props.theme.hover : 'transparent'};
  color: ${props => props.active ? props.theme.primary : props.theme.text.primary};
  text-align: left;
  font-size: 0.875rem;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  gap: 0.5rem;

  &:hover {
    background: ${props => props.theme.hover};
    color: ${props => props.theme.primary};
  }

  &:first-child {
    border-radius: 6px 6px 0 0;
  }

  &:last-child {
    border-radius: 0 0 6px 6px;
  }

  &:not(:last-child) {
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  }
`;

const AddButton = styled.button`
  background: ${props => props.theme.primary}1A;
  border: 1px solid ${props => props.theme.primary}4D;
  border-radius: 8px;
  color: ${props => props.theme.primary};
  padding: 0.5rem 0.75rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.875rem;
  transition: all 0.2s ease;

  &:hover {
    background: ${props => props.theme.primary}33;
    border-color: ${props => props.theme.primary}80;
  }
`;

const PromptList = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 0.75rem;
  padding: 0.25rem;

  @media (max-width: 1024px) {
    grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
    gap: 0.5rem;
  }

  @media (max-width: 768px) {
    grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
    gap: 0.5rem;
  }

  @media (max-width: 480px) {
    grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
    gap: 0.4rem;
  }
`;

const PromptItem = styled.div`
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.03) 0%, rgba(255, 255, 255, 0.07) 100%);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  padding: 0.75rem;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  backdrop-filter: blur(10px);
  min-height: 120px;
  display: flex;
  flex-direction: column;
  position: relative;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  overflow: hidden;

  &::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: linear-gradient(45deg, transparent 30%, ${props => props.theme.primary}0A 50%, transparent 70%);
    opacity: 0;
    transition: opacity 0.3s ease;
    pointer-events: none;
  }

  &::after {
    content: '✏️';
    position: absolute;
    top: 0.5rem;
    right: 0.5rem;
    background: rgba(0, 0, 0, 0.6);
    color: rgba(255, 255, 255, 0.7);
    border-radius: 50%;
    width: 20px;
    height: 20px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 10px;
    opacity: 0;
    transition: opacity 0.3s ease;
    pointer-events: none;
    backdrop-filter: blur(5px);
  }

  &:hover {
    background: linear-gradient(135deg, ${props => props.theme.primary}14 0%, ${props => props.theme.primary}1F 100%);
    border-color: ${props => props.theme.primary}66;
    transform: translateY(-3px) scale(1.02);
    box-shadow: 0 8px 25px ${props => props.theme.shadow};

    &::before {
      opacity: 1;
    }

    &::after {
      opacity: 0.8;
    }
  }

  &:active {
    transform: translateY(-1px) scale(0.98);
  }
`;

const PromptTitle = styled.h4`
  margin: 0 0 0.25rem 0;
  font-size: 0.85rem;
  font-weight: 600;
  color: #ffffff;
  line-height: 1.2;
  overflow: hidden;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
`;

const PromptContent = styled.p`
  margin: 0;
  font-size: 0.75rem;
  color: rgba(255, 255, 255, 0.7);
  line-height: 1.3;
  overflow: hidden;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  flex: 1;
`;

const PromptTimestamp = styled.span`
  font-size: 0.65rem;
  color: rgba(255, 255, 255, 0.5);
  margin-top: auto;
  padding-top: 0.25rem;
  display: block;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
`;

const PromptActions = styled.div`
  display: flex;
  gap: 0.25rem;
  margin-top: 0.5rem;
  position: absolute;
  top: 0.5rem;
  right: 0.5rem;
  opacity: 0;
  transition: opacity 0.2s ease;
  background: rgba(0, 0, 0, 0.3);
  border-radius: 4px;
  padding: 0.25rem;
  backdrop-filter: blur(5px);
  z-index: 10;

  ${PromptItem}:hover & {
    opacity: 1;
  }
`;

const ActionButton = styled.button<{ danger?: boolean; primary?: boolean; disabled?: boolean }>`
  background: ${props =>
    props.primary ? `${props.theme.primary}1A` :
    props.danger ? 'rgba(220, 53, 69, 0.1)' :
    'rgba(255, 255, 255, 0.1)'};
  border: 1px solid ${props =>
    props.primary ? `${props.theme.primary}4D` :
    props.danger ? 'rgba(220, 53, 69, 0.3)' :
    'rgba(255, 255, 255, 0.2)'};
  border-radius: 3px;
  color: ${props =>
    props.primary ? props.theme.primary :
    props.danger ? '#dc3545' :
    props.theme.text.primary};
  padding: 0.2rem;
  width: 20px;
  height: 20px;
  cursor: ${props => props.disabled ? 'not-allowed' : 'pointer'};
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
  opacity: ${props => props.disabled ? 0.5 : 1};

  &:hover:not(:disabled) {
    background: ${props =>
      props.primary ? `${props.theme.primary}33` :
      props.danger ? 'rgba(220, 53, 69, 0.2)' :
      'rgba(255, 255, 255, 0.2)'};
    border-color: ${props =>
      props.primary ? `${props.theme.primary}80` :
      props.danger ? 'rgba(220, 53, 69, 0.5)' :
      `${props.theme.primary}80`};
    transform: scale(1.1);
  }
`;

const Modal = styled.div`
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2000;
  backdrop-filter: blur(5px);
`;

const ModalContent = styled.div`
  background: rgba(0, 0, 0, 0.9);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  padding: 2rem;
  width: 95%;
  max-width: 1200px;
  min-height: 80vh;
  max-height: 90vh;
  backdrop-filter: blur(10px);
  overflow-y: auto;

  @media (max-width: 768px) {
    width: 98%;
    max-width: none;
    min-height: 85vh;
    padding: 1.5rem;
  }

  @media (max-width: 480px) {
    width: 99%;
    padding: 1rem;
    min-height: 90vh;
  }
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
    background: rgba(255, 255, 255, 0.1);
    color: #ffffff;
  }
`;

const FormGroup = styled.div`
  margin-bottom: 1.5rem;
`;

const Label = styled.label`
  display: block;
  margin-bottom: 0.5rem;
  color: #ffffff;
  font-weight: 500;
`;

const Input = styled.input`
  width: 100%;
  padding: 0.75rem;
  border: 1px solid ${props => props.theme.border};
  border-radius: 8px;
  background: ${props => props.theme.background.secondary};
  color: ${props => props.theme.text.primary};
  font-family: inherit;
  font-size: 1rem;
  outline: none;
  transition: all 0.2s ease;

  &:focus {
    border-color: ${props => props.theme.primary};
    background: ${props => props.theme.background.secondary};
  }

  &::placeholder {
    color: ${props => props.theme.text.secondary};
  }
`;

const TextArea = styled.textarea`
  width: 100%;
  padding: 0.75rem;
  border: 1px solid ${props => props.theme.border};
  border-radius: 8px;
  background: ${props => props.theme.background.secondary};
  color: ${props => props.theme.text.primary};
  font-family: inherit;
  font-size: 1rem;
  outline: none;
  resize: vertical;
  min-height: 300px;
  max-height: 500px;
  transition: all 0.2s ease;

  &:focus {
    border-color: ${props => props.theme.primary};
    background: ${props => props.theme.background.secondary};
  }

  &::placeholder {
    color: ${props => props.theme.text.secondary};
  }
`;

const ButtonGroup = styled.div`
  display: flex;
  gap: 0.75rem;
  justify-content: flex-end;
`;

const ModalButton = styled.button<{ primary?: boolean; danger?: boolean }>`
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 8px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;

  ${props => props.primary && `
    background: ${props.theme.primary};
    color: ${props.theme.text.primary};

    &:hover {
      background: ${props.theme.secondary};
    }
  `}

  ${props => props.danger && `
    background: rgba(220, 53, 69, 0.1);
    color: #dc3545;
    border: 1px solid rgba(220, 53, 69, 0.3);

    &:hover {
      background: rgba(220, 53, 69, 0.2);
      border-color: rgba(220, 53, 69, 0.5);
    }
  `}

  ${props => !props.primary && !props.danger && `
    background: rgba(255, 255, 255, 0.1);
    color: #ffffff;
    border: 1px solid rgba(255, 255, 255, 0.2);

    &:hover {
      background: rgba(255, 255, 255, 0.2);
      border-color: rgba(255, 255, 255, 0.3);
    }
  `}
`;

const EmptyState = styled.div`
  text-align: center;
  padding: 2rem 1rem;
  color: rgba(255, 255, 255, 0.6);
`;

const EmptyStateIcon = styled.div`
  margin-bottom: 1rem;
  opacity: 0.5;
`;

const EmptyStateText = styled.p`
  margin: 0;
  font-size: 1rem;
`;

const RightSidebar: React.FC<RightSidebarProps> = ({ onLoadPrompt, refreshTrigger }) => {
  const [prompts, setPrompts] = useState<Prompt[]>([]);
  const [filteredPrompts, setFilteredPrompts] = useState<Prompt[]>([]);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingPrompt, setEditingPrompt] = useState<Prompt | null>(null);
  const [modalTitle, setModalTitle] = useState('');
  const [modalContent, setModalContent] = useState('');
  const [isMobile, setIsMobile] = useState(false);
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const [deletingPromptId, setDeletingPromptId] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [sortBy, setSortBy] = useState<'title' | 'date'>('date');
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc');
  const [isSortDropdownOpen, setIsSortDropdownOpen] = useState(false);
  const [selectedTags, setSelectedTags] = useState<string[]>([]);
  const [tagInputValue, setTagInputValue] = useState('');
  const [showTagSuggestions, setShowTagSuggestions] = useState(false);
  const [isEnhancingContent, setIsEnhancingContent] = useState(false);
  const [isGeneratingTitle, setIsGeneratingTitle] = useState(false);

  // Load prompts from API on component mount and when refreshTrigger changes
  useEffect(() => {
    const loadPrompts = async () => {
      try {
        const { chatService } = await import('../services/api');
        const promptsFromApi = await chatService.getPrompts();
        const promptsWithDates = promptsFromApi.map((prompt: any) => ({
          ...prompt,
          tags: prompt.tags || [],
          createdAt: new Date(prompt.createdAt)
        }));
        setPrompts(promptsWithDates);
      } catch (error) {
        console.error('Error loading prompts from API:', error);
      }
    };

    loadPrompts();
  }, [refreshTrigger]);

  // Filter and sort prompts
  useEffect(() => {
    let filtered = [...prompts];

    // Filter by search term
    if (searchTerm.trim()) {
      const term = searchTerm.toLowerCase();
      filtered = filtered.filter(prompt =>
        prompt.title.toLowerCase().includes(term) ||
        prompt.content.toLowerCase().includes(term) ||
        prompt.tags.some(tag => tag.toLowerCase().includes(term))
      );
    }

    // Filter by selected tags
    if (selectedTags.length > 0) {
      filtered = filtered.filter(prompt =>
        selectedTags.every(selectedTag =>
          prompt.tags.some(promptTag =>
            promptTag.toLowerCase() === selectedTag.toLowerCase()
          )
        )
      );
    }

    // Sort prompts
    filtered.sort((a, b) => {
      let comparison = 0;

      if (sortBy === 'title') {
        comparison = a.title.localeCompare(b.title);
      } else if (sortBy === 'date') {
        comparison = a.createdAt.getTime() - b.createdAt.getTime();
      }

      return sortOrder === 'asc' ? comparison : -comparison;
    });

    setFilteredPrompts(filtered);
  }, [prompts, searchTerm, selectedTags, sortBy, sortOrder]);

  // Handle responsive behavior
  useEffect(() => {
    const handleResize = () => {
      const mobile = window.innerWidth <= 768;
      setIsMobile(mobile);
      if (!mobile) {
        setIsSidebarOpen(false);
      }
    };

    handleResize();
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  // Close sort dropdown when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      const target = event.target as Element;
      if (!target.closest('[data-sort-container]')) {
        setIsSortDropdownOpen(false);
      }
    };

    if (isSortDropdownOpen) {
      document.addEventListener('mousedown', handleClickOutside);
      return () => document.removeEventListener('mousedown', handleClickOutside);
    }
  }, [isSortDropdownOpen]);

  const savePrompt = async () => {
    if (!modalTitle.trim() || !modalContent.trim()) return;

    try {
      const { chatService } = await import('../services/api');

      if (editingPrompt) {
        // Edit existing prompt
        const response = await chatService.updatePrompt(editingPrompt.id, modalTitle.trim(), modalContent.trim(), selectedTags);
        if (response.success) {
          // Refresh prompts from API
          const promptsFromApi = await chatService.getPrompts();
          const promptsWithDates = promptsFromApi.map((prompt: any) => ({
            ...prompt,
            tags: prompt.tags || [],
            createdAt: new Date(prompt.createdAt)
          }));
          setPrompts(promptsWithDates);
        }
      } else {
        // Create new prompt
        const response = await chatService.savePrompt(modalContent.trim(), modalTitle.trim(), selectedTags);
        if (response.success) {
          // Refresh prompts from API
          const promptsFromApi = await chatService.getPrompts();
          const promptsWithDates = promptsFromApi.map((prompt: any) => ({
            ...prompt,
            tags: prompt.tags || [],
            createdAt: new Date(prompt.createdAt)
          }));
          setPrompts(promptsWithDates);
        }
      }

      closeModal();
    } catch (error) {
      console.error('Error saving prompt:', error);
      alert('Failed to save prompt. Please try again.');
    }
  };

  const deletePrompt = async (id: string) => {
    // Prevent multiple delete requests for the same prompt
    if (deletingPromptId === id) {
      return;
    }

    // Check if prompt still exists in current state
    const promptExists = prompts.some(prompt => prompt.id === id);
    if (!promptExists) {
      console.log('Prompt no longer exists, skipping delete');
      return;
    }

    setDeletingPromptId(id);

    try {
      const { chatService } = await import('../services/api');
      const response = await chatService.deletePrompt(id);

      if (response.success) {
        // Immediately remove from local state to prevent UI issues
        setPrompts(prev => prev.filter(prompt => prompt.id !== id));
        console.log('Prompt deleted successfully');
      } else {
        console.error('Failed to delete prompt:', response.message);

        // If it's a 404 error, the prompt was already deleted
        if (response.message && response.message.includes('not found')) {
          // Remove from local state anyway
          setPrompts(prev => prev.filter(prompt => prompt.id !== id));
          console.log('Prompt was already deleted');
        } else {
          alert('Failed to delete prompt. Please try again.');
        }
      }
    } catch (error: any) {
      console.error('Error deleting prompt:', error);

      // Check if it's a 404 error (prompt already deleted)
      if (error?.response?.status === 404) {
        // Remove from local state anyway
        setPrompts(prev => prev.filter(prompt => prompt.id !== id));
        console.log('Prompt was already deleted (404 error)');
      } else {
        alert('Failed to delete prompt. Please try again.');
      }
    } finally {
      setDeletingPromptId(null);
    }
  };

  const editPrompt = (prompt: Prompt) => {
    setEditingPrompt(prompt);
    setModalTitle(prompt.title);
    setModalContent(prompt.content);
    setSelectedTags(prompt.tags || []);
    setIsModalOpen(true);
  };

  const openModal = () => {
    setEditingPrompt(null);
    setModalTitle('');
    setModalContent('');
    setSelectedTags([]);
    setTagInputValue('');
    setIsModalOpen(true);
  };

  const closeModal = () => {
    setIsModalOpen(false);
    setEditingPrompt(null);
    setModalTitle('');
    setModalContent('');
    setSelectedTags([]);
    setTagInputValue('');
    setShowTagSuggestions(false);
  };

  const loadPrompt = (content: string) => {
    onLoadPrompt(content);
    if (isMobile) {
      setIsSidebarOpen(false);
    }
  };

  const handleSortChange = (newSortBy: 'title' | 'date', newSortOrder: 'asc' | 'desc') => {
    setSortBy(newSortBy);
    setSortOrder(newSortOrder);
    setIsSortDropdownOpen(false);
  };

  const handleSortButtonClick = () => {
    setIsSortDropdownOpen(!isSortDropdownOpen);
  };

  const handleSearchChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setSearchTerm(e.target.value);
  };

  const handleClearSearch = () => {
    setSearchTerm('');
  };

  const handleTagInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setTagInputValue(e.target.value);
    setShowTagSuggestions(e.target.value.length > 0);
  };

  const handleTagAdd = () => {
    if (tagInputValue.trim() && !selectedTags.includes(tagInputValue.trim())) {
      setSelectedTags([...selectedTags, tagInputValue.trim()]);
      setTagInputValue('');
      setShowTagSuggestions(false);
    }
  };

  const handleTagRemove = (tagToRemove: string) => {
    setSelectedTags(selectedTags.filter(tag => tag !== tagToRemove));
  };

  const handleTagKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      handleTagAdd();
    }
  };

  const handleTagClick = (tag: string) => {
    if (selectedTags.includes(tag)) {
      setSelectedTags(selectedTags.filter(t => t !== tag));
    } else {
      setSelectedTags([...selectedTags, tag]);
    }
  };

  const getAllTags = () => {
    const allTags = new Set<string>();
    prompts.forEach(prompt => {
      prompt.tags.forEach(tag => allTags.add(tag));
    });
    return Array.from(allTags).sort();
  };

  const getSuggestedTags = () => {
    const allTags = getAllTags();
    return allTags.filter(tag =>
      tag.toLowerCase().includes(tagInputValue.toLowerCase()) &&
      !selectedTags.includes(tag)
    );
  };

  const handleEnhanceContent = async () => {
    if (!modalContent.trim() || isEnhancingContent) return;

    setIsEnhancingContent(true);
    try {
      const { chatService } = await import('../services/api');

      // Create a simple enhancement prompt
      const enhancementPrompt = `Restructure this prompt as a report with 3 sections:

Original:
${modalContent}

Format as a report with these sections:
# Clear Objective
# Context & Background
# Detailed Requirements

Use markdown and bullet points. Always mention this is a "report" in the final output.`;

      const response = await chatService.sendMessage(enhancementPrompt);

      if (response.success && response.response) {
        setModalContent(response.response);
      } else {
        alert('Failed to enhance content. Please try again.');
      }
    } catch (error) {
      console.error('Error enhancing content:', error);
      alert('Failed to enhance content. Please try again.');
    } finally {
      setIsEnhancingContent(false);
    }
  };

  const handleGenerateTitle = async () => {
    if (!modalContent.trim() || isGeneratingTitle) return;

    setIsGeneratingTitle(true);
    try {
      // Use the AI to generate a title based on the content
      const { chatService } = await import('../services/api');

      // Create a direct title generation prompt
      const titlePrompt = `Generate a concise title (max 60 chars) for this prompt:

${modalContent.substring(0, 500)}${modalContent.length > 500 ? '...' : ''}

Requirements:
- Capture main objective
- Action-oriented language
- Under 60 characters
- Clear and specific

Output only the title.`;

      const response = await chatService.sendMessage(titlePrompt);

      if (response.success && response.response) {
        // Clean up the generated title (remove quotes, extra spaces, etc.)
        const generatedTitle = response.response
          .replace(/^["']|["']$/g, '') // Remove surrounding quotes
          .replace(/\n/g, ' ') // Replace newlines with spaces
          .trim()
          .substring(0, 60); // Limit to 60 characters

        setModalTitle(generatedTitle);
      } else {
        alert('Failed to generate title. Please try again.');
      }
    } catch (error) {
      console.error('Error generating title:', error);
      alert('Failed to generate title. Please try again.');
    } finally {
      setIsGeneratingTitle(false);
    }
  };

  const getSortLabel = () => {
    const orderIcon = sortOrder === 'asc' ?
      <SortAsc size={14} /> :
      <SortDesc size={14} />;
    const field = sortBy === 'title' ? 'Title' : 'Date';
    const order = sortOrder === 'asc' ? 'A-Z' : sortOrder === 'desc' && sortBy === 'title' ? 'Z-A' : 'Newest';
    return (
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
        <span>{field} {order}</span>
        {orderIcon}
      </div>
    );
  };

  return (
    <>
      {isMobile && (
        <MobileMenuButton onClick={() => setIsSidebarOpen(!isSidebarOpen)}>
          <BookOpen size={20} />
        </MobileMenuButton>
      )}

      <SidebarOverlay isOpen={isSidebarOpen} onClick={() => setIsSidebarOpen(false)} />

      <RightSidebarContainer isOpen={isSidebarOpen} isMobile={isMobile}>
        <SidebarHeader>
          <SidebarTitle>
            <BookOpen size={20} />
            Prompt Library
          </SidebarTitle>
        </SidebarHeader>

        <PromptLibraryContainer>
          <PromptLibraryHeader>
            <h3 style={{ margin: 0, color: '#ffffff', fontSize: '1rem' }}>Saved Prompts</h3>
            <AddButton onClick={openModal}>
              <Plus size={16} />
              Add New
            </AddButton>
          </PromptLibraryHeader>

          <SearchAndFilterContainer>
            <SearchContainer>
              <SearchIcon />
              <SearchInput
                type="text"
                placeholder="Search prompts..."
                value={searchTerm}
                onChange={handleSearchChange}
                style={{
                  paddingRight: searchTerm ? '2.5rem' : '0.75rem'
                }}
              />
              {searchTerm && (
                <ClearSearchButton onClick={handleClearSearch} title="Clear search">
                  <XIcon size={14} />
                </ClearSearchButton>
              )}
            </SearchContainer>

            {getAllTags().length > 0 && (
              <div style={{ width: '100%', marginTop: '0.75rem' }}>
                <Label style={{ marginBottom: '0.5rem', display: 'block', fontSize: '0.8rem' }}>
                  Filter by Tags:
                </Label>
                <TagContainer style={{ gap: '0.375rem', margin: 0 }}>
                  {getAllTags().slice(0, 8).map((tag, index) => (
                    <Tag
                      key={index}
                      clickable={true}
                      selected={selectedTags.includes(tag)}
                      onClick={() => handleTagClick(tag)}
                    >
                      {tag}
                    </Tag>
                  ))}
                  {getAllTags().length > 8 && (
                    <Tag style={{ opacity: 0.7 }}>
                      +{getAllTags().length - 8} more
                    </Tag>
                  )}
                </TagContainer>
              </div>
            )}

            <SortContainer data-sort-container>
              <SortButton onClick={handleSortButtonClick}>
                <SortIcon>
                  {sortBy === 'title' ? (sortOrder === 'asc' ? <SortAsc size={14} /> : <SortDesc size={14} />) : (sortOrder === 'asc' ? <SortAsc size={14} /> : <SortDesc size={14} />)}
                </SortIcon>
                {getSortLabel()}
                <ChevronDown size={14} style={{ marginLeft: 'auto' }} />
              </SortButton>

              <SortDropdown isOpen={isSortDropdownOpen}>
                <SortOption
                  active={sortBy === 'date' && sortOrder === 'desc'}
                  onClick={() => handleSortChange('date', 'desc')}
                >
                  <SortDesc size={14} />
                  Date (Newest First)
                </SortOption>
                <SortOption
                  active={sortBy === 'date' && sortOrder === 'asc'}
                  onClick={() => handleSortChange('date', 'asc')}
                >
                  <SortAsc size={14} />
                  Date (Oldest First)
                </SortOption>
                <SortOption
                  active={sortBy === 'title' && sortOrder === 'asc'}
                  onClick={() => handleSortChange('title', 'asc')}
                >
                  <SortAsc size={14} />
                  Title (A-Z)
                </SortOption>
                <SortOption
                  active={sortBy === 'title' && sortOrder === 'desc'}
                  onClick={() => handleSortChange('title', 'desc')}
                >
                  <SortDesc size={14} />
                  Title (Z-A)
                </SortOption>
              </SortDropdown>
            </SortContainer>
          </SearchAndFilterContainer>

          {prompts.length === 0 ? (
            <EmptyState>
              <EmptyStateIcon>
                <BookOpen size={48} />
              </EmptyStateIcon>
              <EmptyStateText>
                No saved prompts yet.<br />
                Click "Add New" to create your first prompt.
              </EmptyStateText>
            </EmptyState>
          ) : filteredPrompts.length === 0 ? (
            <EmptyState>
              <EmptyStateIcon>
                <Search size={48} />
              </EmptyStateIcon>
              <EmptyStateText>
                No prompts match your search.<br />
                Try different keywords or clear the search.
              </EmptyStateText>
            </EmptyState>
          ) : (
            <PromptList>
              {filteredPrompts.map((prompt) => (
                <PromptItem
                  key={prompt.id}
                  onClick={(e) => {
                    // Prevent opening editor if clicking on action buttons or tags
                    if ((e.target as HTMLElement).closest('[data-action-button]') ||
                        (e.target as HTMLElement).closest('[data-tag-clickable]')) {
                      return;
                    }
                    editPrompt(prompt);
                  }}
                >
                  <PromptTitle>{prompt.title}</PromptTitle>
                  <PromptContent>{prompt.content}</PromptContent>
                  {prompt.tags && prompt.tags.length > 0 && (
                    <TagContainer>
                      {prompt.tags.slice(0, 3).map((tag, index) => (
                        <Tag
                          key={index}
                          clickable={true}
                          data-tag-clickable
                          onClick={(e) => {
                            e.stopPropagation();
                            handleTagClick(tag);
                          }}
                        >
                          {tag}
                        </Tag>
                      ))}
                      {prompt.tags.length > 3 && (
                        <Tag>+{prompt.tags.length - 3}</Tag>
                      )}
                    </TagContainer>
                  )}
                  <PromptTimestamp>
                    {prompt.createdAt.toLocaleDateString()}
                  </PromptTimestamp>
                  <PromptActions onClick={(e) => e.stopPropagation()}>
                    <ActionButton
                      data-action-button
                      primary
                      onClick={(e) => {
                        e.stopPropagation();
                        loadPrompt(prompt.content);
                      }}
                      title="Load prompt"
                    >
                      <BookOpen size={14} />
                    </ActionButton>
                    <ActionButton
                      data-action-button
                      onClick={async (e) => {
                        e.stopPropagation();
                        // Quick enhance functionality for existing prompts
                        try {
                          const { chatService } = await import('../services/api');
                          const response = await chatService.enhancePrompt(prompt.content);

                          if (response.success && response.optimized_prompt) {
                            // Update the prompt with enhanced content
                            await chatService.updatePrompt(prompt.id, prompt.title, response.optimized_prompt, prompt.tags);
                            // Refresh prompts
                            const promptsFromApi = await chatService.getPrompts();
                            const promptsWithDates = promptsFromApi.map((p: any) => ({
                              ...p,
                              tags: p.tags || [],
                              createdAt: new Date(p.createdAt)
                            }));
                            setPrompts(promptsWithDates);
                          }
                        } catch (error) {
                          console.error('Error enhancing prompt:', error);
                        }
                      }}
                      title="Enhance prompt content"
                    >
                      <Brain size={14} />
                    </ActionButton>
                    <ActionButton
                      data-action-button
                      onClick={(e) => {
                        e.stopPropagation();
                        editPrompt(prompt);
                      }}
                      title="Edit prompt"
                    >
                      <Edit2 size={14} />
                    </ActionButton>
                    <ActionButton
                      data-action-button
                      danger
                      onClick={(e) => {
                        e.stopPropagation();
                        deletePrompt(prompt.id);
                      }}
                      title="Delete prompt"
                      disabled={deletingPromptId === prompt.id}
                    >
                      {deletingPromptId === prompt.id ? (
                        <div style={{
                          width: '14px',
                          height: '14px',
                          border: '2px solid #ffffff',
                          borderTop: '2px solid transparent',
                          borderRadius: '50%',
                          animation: 'spin-fast 0.8s linear infinite'
                        }} />
                      ) : (
                        <Trash2 size={14} />
                      )}
                    </ActionButton>
                  </PromptActions>
                </PromptItem>
              ))}
            </PromptList>
          )}
        </PromptLibraryContainer>
      </RightSidebarContainer>

      {isModalOpen && (
        <Modal onClick={closeModal}>
          <ModalContent onClick={e => e.stopPropagation()}>
            <ModalHeader>
              <ModalTitle>{editingPrompt ? 'Edit Prompt' : 'Add New Prompt'}</ModalTitle>
              <CloseButton onClick={closeModal}>
                <X size={20} />
              </CloseButton>
            </ModalHeader>

            <FormGroup>
              <Label htmlFor="prompt-title">Prompt Title</Label>
              <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'stretch' }}>
                <Input
                  id="prompt-title"
                  type="text"
                  placeholder="Enter a title for your prompt..."
                  value={modalTitle}
                  onChange={(e) => setModalTitle(e.target.value)}
                  style={{ flex: 1 }}
                />
                <EnhanceButton
                  onClick={handleGenerateTitle}
                  disabled={!modalContent.trim() || isGeneratingTitle}
                  title="Auto-generate title from content"
                >
                  {isGeneratingTitle ? (
                    <Loader2 size={16} className="spinning" />
                  ) : (
                    <Sparkles size={16} />
                  )}
                  {isGeneratingTitle ? 'Generating...' : 'Generate'}
                </EnhanceButton>
              </div>
            </FormGroup>

            <FormGroup>
              <Label htmlFor="prompt-content">Prompt Content</Label>
              <TextArea
                id="prompt-content"
                placeholder={`
                  Enhance the users prompt into a structured report format. Be concise and to the point.
                  Just make it more professional and add steps, primary goal.
                  `}
                value={modalContent}
                onChange={(e) => setModalContent(e.target.value)}
              />
              <ContentActions>
                <EnhanceButton
                  onClick={handleEnhanceContent}
                  disabled={!modalContent.trim() || isEnhancingContent}
                  title="Enhance prompt into a structured report format"
                >
                  {isEnhancingContent ? (
                    <Loader2 size={16} className="spinning" />
                  ) : (
                    <Brain size={16} />
                  )}
                  {isEnhancingContent ? 'Enhancing...' : 'Enhance to Report'}
                </EnhanceButton>
              </ContentActions>
            </FormGroup>

            <FormGroup>
              <Label htmlFor="prompt-tags">Tags</Label>
              <TagInputContainer>
                <TagInput
                  id="prompt-tags"
                  type="text"
                  placeholder="Add tags (press Enter to add)"
                  value={tagInputValue}
                  onChange={handleTagInputChange}
                  onKeyPress={handleTagKeyPress}
                />
                <TagAddButton
                  onClick={handleTagAdd}
                  disabled={!tagInputValue.trim()}
                  title="Add tag"
                >
                  Add
                </TagAddButton>

                <TagSuggestions isOpen={showTagSuggestions && getSuggestedTags().length > 0}>
                  {getSuggestedTags().slice(0, 5).map((tag, index) => (
                    <TagSuggestion
                      key={index}
                      onClick={() => {
                        setSelectedTags([...selectedTags, tag]);
                        setTagInputValue('');
                        setShowTagSuggestions(false);
                      }}
                    >
                      {tag}
                    </TagSuggestion>
                  ))}
                </TagSuggestions>
              </TagInputContainer>

              {selectedTags.length > 0 && (
                <TagContainer>
                  {selectedTags.map((tag, index) => (
                    <Tag key={index}>
                      {tag}
                      <TagRemoveButton
                        onClick={() => handleTagRemove(tag)}
                        title="Remove tag"
                      >
                        <X size={10} />
                      </TagRemoveButton>
                    </Tag>
                  ))}
                </TagContainer>
              )}
            </FormGroup>

            <ButtonGroup>
              <ModalButton onClick={closeModal}>Cancel</ModalButton>
              <ModalButton primary onClick={savePrompt}>
                {editingPrompt ? 'Update' : 'Save'} Prompt
              </ModalButton>
            </ButtonGroup>
          </ModalContent>
        </Modal>
      )}
    </>
  );
};

export default RightSidebar;
