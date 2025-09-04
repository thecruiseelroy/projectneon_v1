import { useState } from 'react';

export const useModalState = () => {
  const [showUrlInput, setShowUrlInput] = useState(false);
  const [showSitemapInput, setShowSitemapInput] = useState(false);
  const [showCollectionsModal, setShowCollectionsModal] = useState(false);
  const [showAddMemoryFileModal, setShowAddMemoryFileModal] = useState(false);
  const [showSettingsModal, setShowSettingsModal] = useState(false);
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
  const [showClearAllConfirm, setShowClearAllConfirm] = useState(false);
  const [fileToDelete, setFileToDelete] = useState<string | null>(null);

  const openUrlModal = () => setShowUrlInput(true);
  const closeUrlModal = () => setShowUrlInput(false);

  const openSitemapModal = () => setShowSitemapInput(true);
  const closeSitemapModal = () => setShowSitemapInput(false);

  const openCollectionsModal = () => setShowCollectionsModal(true);
  const closeCollectionsModal = () => setShowCollectionsModal(false);

  const openAddMemoryFileModal = () => setShowAddMemoryFileModal(true);
  const closeAddMemoryFileModal = () => setShowAddMemoryFileModal(false);

  const openSettingsModal = () => setShowSettingsModal(true);
  const closeSettingsModal = () => setShowSettingsModal(false);

  const openDeleteConfirm = (filename: string) => {
    setFileToDelete(filename);
    setShowDeleteConfirm(true);
  };

  const closeDeleteConfirm = () => {
    setShowDeleteConfirm(false);
    setFileToDelete(null);
  };

  const openClearAllConfirm = () => setShowClearAllConfirm(true);
  const closeClearAllConfirm = () => setShowClearAllConfirm(false);

  return {
    // State
    showUrlInput,
    showSitemapInput,
    showCollectionsModal,
    showAddMemoryFileModal,
    showSettingsModal,
    showDeleteConfirm,
    showClearAllConfirm,
    fileToDelete,

    // Actions
    openUrlModal,
    closeUrlModal,
    openSitemapModal,
    closeSitemapModal,
    openCollectionsModal,
    closeCollectionsModal,
    openAddMemoryFileModal,
    closeAddMemoryFileModal,
    openSettingsModal,
    closeSettingsModal,
    openDeleteConfirm,
    closeDeleteConfirm,
    openClearAllConfirm,
    closeClearAllConfirm
  };
};
