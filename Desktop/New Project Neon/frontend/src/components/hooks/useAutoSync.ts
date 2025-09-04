import { useEffect, useRef, useCallback } from 'react';
import { chatService } from '../../services/api';

export const useAutoSync = (onSyncComplete?: (result: any) => void) => {
  const syncIntervalRef = useRef<NodeJS.Timeout | null>(null);
  const isSyncingRef = useRef(false);
  const onSyncCompleteRef = useRef(onSyncComplete);

  // Update the ref when onSyncComplete changes
  onSyncCompleteRef.current = onSyncComplete;

  const performAutoSync = useCallback(async (showMessage: boolean = false) => {
    if (isSyncingRef.current) {
      console.log('🔄 Auto sync already in progress, skipping...');
      return;
    }

    try {
      isSyncingRef.current = true;
      console.log('🔄 Performing automatic sync...');

      const result = await chatService.autoSync();

      if (result.success && result.synced > 0) {
        console.log(`✅ Auto sync completed: ${result.synced} synced, ${result.skipped} skipped`);
        if (showMessage && onSyncCompleteRef.current) {
          onSyncCompleteRef.current(result);
        }
      } else if (result.success && result.synced === 0) {
        console.log('✅ Auto sync: No changes needed');
      } else {
        console.log(`⚠️ Auto sync failed: ${result.message}`);
      }

    } catch (error) {
      console.log('⚠️ Auto sync error (non-critical):', error);
    } finally {
      isSyncingRef.current = false;
    }
  }, []);

  // Auto sync on mount (app startup)
  useEffect(() => {
    console.log('🚀 App startup - performing initial auto sync...');
    performAutoSync(false);

    // Set up periodic sync every 5 minutes
    syncIntervalRef.current = setInterval(() => {
      performAutoSync(false);
    }, 5 * 60 * 1000); // 5 minutes

    return () => {
      if (syncIntervalRef.current) {
        clearInterval(syncIntervalRef.current);
      }
    };
  }, [performAutoSync]);

  // Auto sync when window regains focus
  useEffect(() => {
    const handleFocus = () => {
      console.log('🎯 Window regained focus - checking for sync...');
      performAutoSync(false);
    };

    const handleVisibilityChange = () => {
      if (!document.hidden) {
        console.log('👁️ Tab became visible - checking for sync...');
        performAutoSync(false);
      }
    };

    window.addEventListener('focus', handleFocus);
    document.addEventListener('visibilitychange', handleVisibilityChange);

    return () => {
      window.removeEventListener('focus', handleFocus);
      document.removeEventListener('visibilitychange', handleVisibilityChange);
    };
  }, [performAutoSync]);

  // Manual trigger for after scraping operations
  const triggerSyncAfterScraping = useCallback(() => {
    console.log('🕷️ Scraping completed - triggering sync...');
    // Wait a moment for scraping to complete, then sync
    setTimeout(() => performAutoSync(true), 2000);
  }, [performAutoSync]);

  return {
    triggerSyncAfterScraping,
    performAutoSync: () => performAutoSync(true)
  };
};
