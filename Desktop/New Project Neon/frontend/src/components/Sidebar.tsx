import React, { useState, useEffect } from 'react';
import styled from 'styled-components';
import { Menu, Database } from 'lucide-react';
import { chatService } from '../services/api';
import { StatusIndicator } from './shared/StatusIndicator';
import { ActionButtons } from './shared/ActionButtons';
import { MemorySection } from './shared/MemorySection';
import { UrlScrapeModal } from './modals/UrlScrapeModal';
import { SitemapScrapeModal } from './modals/SitemapScrapeModal';
import { CollectionsModal } from './modals/CollectionsModal';
import { AddMemoryFileModal } from './modals/AddMemoryFileModal';
import { ConfirmModal } from './modals/ConfirmModal';
import { SettingsModal } from './modals/SettingsModal';
import { useMemoryFiles } from './hooks/useMemoryFiles';
import { useScraping } from './hooks/useScraping';
import { useModalState } from './hooks/useModalState';
import { useResponsive } from './hooks/useResponsive';
// import { useAutoSync } from './hooks/useAutoSync';

interface SidebarProps {
  onClearChat: () => void;
  onSaveLast: () => void;
  onShowHelp: () => void;
}

const SidebarContainer = styled.div<{ isOpen?: boolean; isMobile?: boolean }>`
  width: 40%;
  min-width: 320px;
  max-width: 500px;
  background: ${props => props.theme.background.secondary}CC;
  border-right: 1px solid ${props => props.theme.border};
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
    left: 0;
    height: 100vh;
    width: 320px;
    z-index: 1000;
    transform: ${props => props.isOpen ? 'translateX(0)' : 'translateX(-100%)'};
    transition: transform 0.3s ease;
  }
`;

const MobileMenuButton = styled.button`
  display: none;
  position: fixed;
  top: 1rem;
  left: 1rem;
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

const Sidebar: React.FC<SidebarProps> = ({ onClearChat, onSaveLast, onShowHelp }) => {
  const [status, setStatus] = useState<'online' | 'offline' | 'loading'>('loading');
  const [successMessage, setSuccessMessage] = useState<string>('');
  const [isUploadingFile, setIsUploadingFile] = useState(false);

  // Custom hooks
  const { memoryFiles, isLoadingFiles, loadMemoryFiles, deleteMemoryFile, clearMemoryFiles } = useMemoryFiles();

  // Auto sync hook with completion handler
  // const handleSyncComplete = useCallback((result: any) => {
  //   if (result.success && result.synced > 0) {
  //     setSuccessMessage(`Auto sync: ${result.synced} records synced`);
  //     // Refresh memory files after sync
  //     setTimeout(() => loadMemoryFiles(), 1000);
  //   }
  // }, [loadMemoryFiles]);

  // const { triggerSyncAfterScraping } = useAutoSync(handleSyncComplete);
  const {
    isScraping,
    isScrapingSitemap,
    isDiscoveringCollections,
    collections,
    selectedCollections,
    discoveredUrls,
    selectedUrls,
    scrapingProgress,
    collectionError,
    scrapeUrl,
    discoverCollections,
    scrapeSelectedUrls,
    toggleCollectionSelection,
    selectAllCollections,
    clearAllCollections,
    toggleUrlSelection,
    selectAllUrls,
    clearAllUrls,
    selectFilteredUrls,
    deselectFilteredUrls,
    loadUrlsFromCollections,
    resetCollectionsState
  } = useScraping();
  const {
    showUrlInput,
    showSitemapInput,
    showCollectionsModal,
    showAddMemoryFileModal,
    showSettingsModal,
    showDeleteConfirm,
    showClearAllConfirm,
    fileToDelete,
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
  } = useModalState();
  const { isMobile, isSidebarOpen, setIsSidebarOpen } = useResponsive();

  useEffect(() => {
    checkHealth();

    // Set up periodic health checks every 30 seconds
    const interval = setInterval(() => {
      checkHealth();
    }, 30000);

    return () => clearInterval(interval);
  }, []);

  // Auto-clear success message after 5 seconds
  useEffect(() => {
    if (successMessage) {
      const timer = setTimeout(() => {
        setSuccessMessage('');
      }, 5000);
      return () => clearTimeout(timer);
    }
  }, [successMessage]);

  const checkHealth = async (retryCount = 0) => {
    try {
      // Add a small delay for initial load
      if (retryCount === 0) {
        await new Promise(resolve => setTimeout(resolve, 2000));
      }

      await chatService.healthCheck();
      setStatus('online');
    } catch (error) {
      console.error('Health check failed:', error);

      // Retry up to 3 times with increasing delay
      if (retryCount < 3) {
        const delay = (retryCount + 1) * 2000; // 2s, 4s, 6s
        setTimeout(() => checkHealth(retryCount + 1), delay);
        setStatus('loading');
      } else {
        setStatus('offline');
      }
    }
  };

  const handleScrapeUrl = async (url: string) => {
    try {
      const result = await scrapeUrl(url);
      if (result.success) {
        setSuccessMessage('Successfully scraped and saved to Supabase');
        loadMemoryFiles();
        // Trigger auto sync after successful scraping
        // triggerSyncAfterScraping();
      }
      return result;
    } catch (error) {
      console.error('Scraping error:', error);
      throw error;
    }
  };

  const handleDiscoverCollections = async (sitemapUrl: string) => {
    console.log('Sidebar: handleDiscoverCollections called with:', sitemapUrl);
    const result = await discoverCollections(sitemapUrl);
    console.log('Sidebar: discoverCollections result:', result);
    if (result.success) {
      console.log('Sidebar: Collections discovered successfully');
      // Don't reset state here - let the discoverCollections hook handle state updates
    } else {
      console.log('Sidebar: Collections discovery failed:', result.message);
      // Reset state on failure to clear any partial data
      resetCollectionsState();
    }
    return result;
  };

  const handleScrapeSelectedUrls = async (urls: string[]) => {
    try {
      const result = await scrapeSelectedUrls(urls);
      if (result.success) {
        // Show success message with details
        const totalScraped = result.data?.total_scraped || 0;
        const totalSaved = result.data?.total_saved || 0;
        let message = `Successfully scraped ${totalSaved}/${totalScraped} URLs to Supabase`;
        setSuccessMessage(message);
        loadMemoryFiles();
        resetCollectionsState();
        closeCollectionsModal();
        // Trigger auto sync after successful scraping
        // triggerSyncAfterScraping();
      }
      return result;
    } catch (error) {
      console.error('Error scraping URLs:', error);
      throw error;
    }
  };

  const handleDeleteMemoryFile = async (filename: string) => {
    openDeleteConfirm(filename);
  };

  const confirmDeleteFile = async () => {
    if (!fileToDelete) return;

    try {
      const result = await deleteMemoryFile(fileToDelete);
      if (result.success) {
        setSuccessMessage(`Deleted memory file: ${fileToDelete}`);
        // Force refresh memory files after deletion
        setTimeout(() => loadMemoryFiles(), 500);
      } else {
        setSuccessMessage('Failed to delete memory file');
      }
    } catch (error) {
      console.error('Error deleting memory file:', error);
      setSuccessMessage('Error deleting memory file');
    }

    closeDeleteConfirm();
  };

  // const handleBidirectionalSync = async () => {
  //   try {
  //     setSuccessMessage('Starting bidirectional sync...');
  //     const result = await chatService.bidirectionalSync();
  //     if (result.success) {
  //       setSuccessMessage(`Sync completed: ${result.total_synced} synced, ${result.total_skipped} skipped`);
  //       loadMemoryFiles(); // Refresh the memory files list
  //     } else {
  //       setSuccessMessage('Sync failed');
  //     }
  //   } catch (error) {
  //     console.error('Error performing bidirectional sync:', error);
  //     setSuccessMessage('Error performing bidirectional sync');
  //   }
  // };

  // const handleGetSyncStatus = async () => {
  //   try {
  //     const result = await chatService.getSyncStatus();
  //     if (result.success) {
  //       const status = result.status;
  //       setSuccessMessage(`Cache: ${status.cache_records} records, Supabase: ${status.supabase_records} records`);
  //     } else {
  //       setSuccessMessage('Failed to get sync status');
  //     }
  //   } catch (error) {
  //     console.error('Error getting sync status:', error);
  //     setSuccessMessage('Error getting sync status');
  //   }
  // };

  // const handleClearCache = async () => {
  //   try {
  //     const result = await chatService.clearCache();
  //     if (result.success) {
  //       setSuccessMessage('Local cache cleared successfully');
  //       loadMemoryFiles(); // Refresh the memory files list
  //     } else {
  //       setSuccessMessage('Failed to clear cache');
  //     }
  //   } catch (error) {
  //     console.error('Error clearing cache:', error);
  //     setSuccessMessage('Error clearing cache');
  //   }
  // };

  const handleClearMemory = async () => {
    if (memoryFiles.length === 0) {
      setSuccessMessage('No memory files to clear');
      return;
    }
    openClearAllConfirm();
  };

  const confirmClearAll = async () => {
    try {
      const result = await clearMemoryFiles();
      if (result.success) {
        setSuccessMessage(`Cleared ${result.data?.deleted_count || memoryFiles.length} memory files`);
        // Force refresh memory files after clearing
        setTimeout(() => loadMemoryFiles(), 500);
      } else {
        setSuccessMessage('Failed to clear memory files');
      }
    } catch (error) {
      console.error('Error clearing memory files:', error);
      setSuccessMessage('Error clearing memory files');
    }
    closeClearAllConfirm();
  };

  const handleCloseCollectionsModal = () => {
    resetCollectionsState();
    closeCollectionsModal();
  };

  const handleUploadMemoryFile = async (file: File) => {
    setIsUploadingFile(true);
    try {
      const result = await chatService.uploadMemoryFile(file);

      if (result.success) {
        setSuccessMessage(`Uploaded memory file: ${file.name}`);
        loadMemoryFiles(); // Refresh the memory files list
        // Trigger auto sync after successful file upload
        // triggerSyncAfterScraping();
      }
      return result;
    } catch (error) {
      console.error('Upload error:', error);
      return {
        success: false,
        message: 'Failed to upload file. Please try again.'
      };
    } finally {
      setIsUploadingFile(false);
    }
  };

  return (
    <>
      {isMobile && (
        <MobileMenuButton onClick={() => setIsSidebarOpen(!isSidebarOpen)}>
          <Menu size={20} />
        </MobileMenuButton>
      )}

      <SidebarOverlay isOpen={isSidebarOpen} onClick={() => setIsSidebarOpen(false)} />

      <SidebarContainer isOpen={isSidebarOpen} isMobile={isMobile}>
      <SidebarHeader>
        <SidebarTitle>
          <Database size={20} />
          Neon Assistant
        </SidebarTitle>
      </SidebarHeader>

      <StatusIndicator status={status}>
        {status === 'online' && 'API Connected'}
        {status === 'offline' && 'API Offline'}
        {status === 'loading' && 'Connecting...'}
      </StatusIndicator>

      {successMessage && (
        <StatusIndicator status="online">
          {successMessage}
        </StatusIndicator>
      )}

        <ActionButtons
          onClearChat={onClearChat}
          onSaveLast={onSaveLast}
          onShowHelp={onShowHelp}
          onRefreshMemory={loadMemoryFiles}
          onClearMemory={handleClearMemory}
          onScrapeUrl={openUrlModal}
          onScrapeSitemap={openSitemapModal}
          onAddMemoryFile={openAddMemoryFileModal}
          onOpenSettings={openSettingsModal}
          // onBidirectionalSync={handleBidirectionalSync}
          // onGetSyncStatus={handleGetSyncStatus}
          // onClearCache={handleClearCache}
        />

        <MemorySection
          memoryFiles={memoryFiles}
          isLoadingFiles={isLoadingFiles}
          onDeleteFile={handleDeleteMemoryFile}
        />
      </SidebarContainer>

      <UrlScrapeModal
        isOpen={showUrlInput}
        onClose={closeUrlModal}
        onScrape={handleScrapeUrl}
        isLoading={isScraping}
      />

      <SitemapScrapeModal
        isOpen={showSitemapInput}
        onClose={closeSitemapModal}
        onDiscoverCollections={handleDiscoverCollections}
        onOpenCollectionsModal={openCollectionsModal}
        isLoading={isDiscoveringCollections}
      />

      <CollectionsModal
        isOpen={showCollectionsModal}
        onClose={handleCloseCollectionsModal}
        collections={collections}
        selectedCollections={selectedCollections}
        discoveredUrls={discoveredUrls}
        selectedUrls={selectedUrls}
        scrapingProgress={scrapingProgress}
        collectionError={collectionError}
        isLoading={isScrapingSitemap}
        onToggleCollection={toggleCollectionSelection}
        onSelectAllCollections={selectAllCollections}
        onClearAllCollections={clearAllCollections}
        onLoadUrlsFromCollections={loadUrlsFromCollections}
        onToggleUrl={toggleUrlSelection}
        onSelectAllUrls={selectAllUrls}
        onClearAllUrls={clearAllUrls}
        onSelectFilteredUrls={selectFilteredUrls}
        onDeselectFilteredUrls={deselectFilteredUrls}
        onScrapeSelectedUrls={handleScrapeSelectedUrls}
      />

      <AddMemoryFileModal
        isOpen={showAddMemoryFileModal}
        onClose={closeAddMemoryFileModal}
        onUpload={handleUploadMemoryFile}
        isLoading={isUploadingFile}
      />

      <ConfirmModal
        isOpen={showDeleteConfirm}
        onClose={closeDeleteConfirm}
        onConfirm={confirmDeleteFile}
        title="Delete Memory File"
        message={`Are you sure you want to delete "${fileToDelete}"? This action cannot be undone.`}
        confirmText="Delete File"
        isDanger={true}
      />

      <ConfirmModal
        isOpen={showClearAllConfirm}
        onClose={closeClearAllConfirm}
        onConfirm={confirmClearAll}
        title="Clear All Memory Files"
        message={`Are you sure you want to delete all ${memoryFiles.length} memory files? This action cannot be undone.`}
        confirmText="Clear All Files"
        isDanger={true}
      />

      <SettingsModal
        isOpen={showSettingsModal}
        onClose={closeSettingsModal}
      />
    </>
  );
};

export default Sidebar;