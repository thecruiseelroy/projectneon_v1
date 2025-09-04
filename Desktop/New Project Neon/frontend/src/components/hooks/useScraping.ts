import { useState } from 'react';
import { chatService } from '../../services/api';

interface SitemapCollection {
  url: string;
  url_count: number;
  urls: string[];
}

interface DiscoveredUrl {
  url: string;
  title: string;
  status: 'discovered' | 'scraped' | 'failed';
  domain: string;
}

export const useScraping = () => {
  const [isScraping, setIsScraping] = useState(false);
  const [isScrapingSitemap, setIsScrapingSitemap] = useState(false);
  const [isDiscoveringCollections, setIsDiscoveringCollections] = useState(false);
  const [collections, setCollections] = useState<SitemapCollection[]>([]);
  const [selectedCollections, setSelectedCollections] = useState<Set<string>>(new Set());
  const [discoveredUrls, setDiscoveredUrls] = useState<DiscoveredUrl[]>([]);
  const [selectedUrls, setSelectedUrls] = useState<Set<string>>(new Set());
  const [scrapingProgress, setScrapingProgress] = useState({ current: 0, total: 0, completed: false });
  const [collectionError, setCollectionError] = useState<string>('');

  const scrapeUrl = async (url: string) => {
    try {
      setIsScraping(true);
      const result = await chatService.scrapeUrl(url);
      return result;
    } catch (error) {
      console.error('Scraping error:', error);
      throw error;
    } finally {
      setIsScraping(false);
    }
  };

  const discoverCollections = async (sitemapUrl: string) => {
    try {
      console.log('useScraping: Starting collection discovery for:', sitemapUrl);
      setIsDiscoveringCollections(true);
      setCollectionError('');
      const result = await chatService.discoverCollections(sitemapUrl);
      console.log('useScraping: API response received:', result);
      console.log('useScraping: API response data:', result.data);

      if (result.success && result.data) {
        const collections = result.data.collections || [];
        console.log('useScraping: Found collections:', collections);
        const processedCollections = collections.map((col: any) => ({
          url: col.url || '',
          url_count: col.url_count || 0,
          urls: Array.isArray(col.urls) ? col.urls : []
        }));

        console.log('useScraping: Setting collections state:', processedCollections);
        setCollections(processedCollections);
        setSelectedCollections(new Set());
        console.log('useScraping: Collections state set successfully');
        return { success: true, data: { collections: processedCollections } };
      } else {
        let errorMessage = `Failed to discover collections: ${result.message}`;
        if (result.data && 'debug_info' in result.data) {
          const debug = result.data.debug_info as any;
          if (debug?.attempted_urls) {
            errorMessage += `\n\n📋 Sitemap URLs attempted:\n${debug.attempted_urls.join('\n')}`;
          }
          if (debug?.exception_type) {
            errorMessage += `\n\n⚠️ Technical details:\n${debug.exception_type}: ${debug.exception_message}`;
          }
          if (debug?.sitemap_content_preview) {
            errorMessage += `\n\n📄 Sitemap content preview:\n${debug.sitemap_content_preview}`;
          }
        }
        setCollectionError(errorMessage);
        return { success: false, message: errorMessage };
      }
    } catch (error) {
      console.error('Collections discovery error:', error);
      const errorMessage = `Failed to discover collections: ${error instanceof Error ? error.message : 'Unknown error'}`;
      setCollectionError(errorMessage);
      return { success: false, message: errorMessage };
    } finally {
      setIsDiscoveringCollections(false);
    }
  };

  const scrapeSitemap = async (sitemapUrl: string, selectedCollectionUrls: string[]) => {
    try {
      setIsScrapingSitemap(true);
      const result = await chatService.scrapeSitemap(sitemapUrl, selectedCollectionUrls);
      return result;
    } catch (error) {
      console.error('Sitemap scraping error:', error);
      throw error;
    } finally {
      setIsScrapingSitemap(false);
    }
  };

  const scrapeSelectedUrls = async (urls: string[]) => {
    try {
      setIsScrapingSitemap(true);
      setScrapingProgress({ current: 0, total: urls.length, completed: false });

      // Start progress simulation
      const scrapeWithProgress = async () => {
        for (let i = 0; i < urls.length; i++) {
          setScrapingProgress(prev => ({
            ...prev,
            current: i + 1
          }));
          await new Promise(resolve => setTimeout(resolve, 500));
        }
        setScrapingProgress(prev => ({ ...prev, completed: true }));
      };

      scrapeWithProgress();

      const result = await chatService.scrapeSelectedUrls(urls);
      return result;
    } catch (error) {
      console.error('Error scraping URLs:', error);
      throw error;
    } finally {
      setIsScrapingSitemap(false);
    }
  };

  const toggleCollectionSelection = (collectionUrl: string) => {
    const newSelected = new Set(selectedCollections);
    if (newSelected.has(collectionUrl)) {
      newSelected.delete(collectionUrl);
    } else {
      newSelected.add(collectionUrl);
    }
    setSelectedCollections(newSelected);
  };

  const selectAllCollections = () => {
    setSelectedCollections(new Set(collections.map(c => c.url)));
  };

  const clearAllCollections = () => {
    setSelectedCollections(new Set());
  };

  const toggleUrlSelection = (url: string) => {
    const newSelected = new Set(selectedUrls);
    if (newSelected.has(url)) {
      newSelected.delete(url);
    } else {
      newSelected.add(url);
    }
    setSelectedUrls(newSelected);
  };

  const selectAllUrls = () => {
    const allUrls = new Set(discoveredUrls.map(url => url.url));
    setSelectedUrls(allUrls);
  };

  const clearAllUrls = () => {
    setSelectedUrls(new Set());
  };

  const selectFilteredUrls = (filteredUrls: string[]) => {
    const newSelected = new Set(selectedUrls);
    filteredUrls.forEach(url => {
      if (!newSelected.has(url)) {
        newSelected.add(url);
      }
    });
    setSelectedUrls(newSelected);
  };

  const deselectFilteredUrls = (filteredUrls: string[]) => {
    const newSelected = new Set(selectedUrls);
    filteredUrls.forEach(url => {
      if (newSelected.has(url)) {
        newSelected.delete(url);
      }
    });
    setSelectedUrls(newSelected);
  };

  const loadUrlsFromCollections = () => {
    const allUrls: string[] = [];
    selectedCollections.forEach(collectionUrl => {
      const collection = collections.find(c => c.url === collectionUrl);
      if (collection && collection.urls) {
        allUrls.push(...collection.urls);
      }
    });

    const urlsWithMetadata: DiscoveredUrl[] = allUrls.map(url => ({
      url,
      title: 'DISCOVERED - Not yet scraped',
      status: 'discovered' as const,
      domain: url.split('/')[2] || 'unknown'
    }));

    setDiscoveredUrls(urlsWithMetadata);
    setSelectedUrls(new Set(allUrls));
  };

  const resetCollectionsState = () => {
    setCollections([]);
    setSelectedCollections(new Set());
    setDiscoveredUrls([]);
    setSelectedUrls(new Set());
    setCollectionError('');
    setScrapingProgress({ current: 0, total: 0, completed: false });
  };

  return {
    // State
    isScraping,
    isScrapingSitemap,
    isDiscoveringCollections,
    collections,
    selectedCollections,
    discoveredUrls,
    selectedUrls,
    scrapingProgress,
    collectionError,

    // Actions
    scrapeUrl,
    discoverCollections,
    scrapeSitemap,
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
  };
};
