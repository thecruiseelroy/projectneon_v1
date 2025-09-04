import React, { useState, useCallback } from 'react';
import styled from 'styled-components';
import { FileSearch, X, RefreshCw, Filter } from 'lucide-react';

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

interface CollectionsModalProps {
  isOpen: boolean;
  onClose: () => void;
  collections: SitemapCollection[];
  selectedCollections: Set<string>;
  discoveredUrls: DiscoveredUrl[];
  selectedUrls: Set<string>;
  scrapingProgress: { current: number; total: number; completed: boolean };
  collectionError: string;
  isLoading: boolean;
  onToggleCollection: (collectionUrl: string) => void;
  onSelectAllCollections: () => void;
  onClearAllCollections: () => void;
  onLoadUrlsFromCollections: () => void;
  onToggleUrl: (url: string) => void;
  onSelectAllUrls: () => void;
  onClearAllUrls: () => void;
  onSelectFilteredUrls: (urls: string[]) => void;
  onDeselectFilteredUrls: (urls: string[]) => void;
  onScrapeSelectedUrls: (urls: string[]) => Promise<any>;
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
  max-width: 700px;
  max-height: 90vh;
  overflow-y: auto;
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

const FilterInput = styled.input`
  width: 100%;
  padding: 0.75rem;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 6px;
  color: #ffffff;
  font-size: 0.875rem;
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

const ModalButton = styled.button<{ variant?: 'primary' | 'secondary' }>`
  padding: 0.5rem 1rem;
  border: 1px solid ${props => props.variant === 'primary' ? '#1db954' : 'rgba(255, 255, 255, 0.1)'};
  background: ${props => props.variant === 'primary' ? 'rgba(29, 185, 84, 0.1)' : 'transparent'};
  color: #ffffff;
  border-radius: 6px;
  font-size: 0.75rem;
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

const ModalButtons = styled.div`
  display: flex;
  gap: 1rem;
  justify-content: flex-end;
  margin-top: 1rem;
`;

export const CollectionsModal: React.FC<CollectionsModalProps> = ({
  isOpen,
  onClose,
  collections,
  selectedCollections,
  discoveredUrls,
  selectedUrls,
  scrapingProgress,
  collectionError,
  isLoading,
  onToggleCollection,
  onSelectAllCollections,
  onClearAllCollections,
  onLoadUrlsFromCollections,
  onToggleUrl,
  onSelectAllUrls,
  onClearAllUrls,
  onSelectFilteredUrls,
  onDeselectFilteredUrls,
  onScrapeSelectedUrls
}) => {
  const [urlFilter, setUrlFilter] = useState('');

  // Filter URLs based on the filter text
  const filteredUrls = discoveredUrls.filter(url =>
    url.url.toLowerCase().includes(urlFilter.toLowerCase())
  );

  // Handle bulk selection of filtered URLs
  const handleSelectFilteredUrls = useCallback(() => {
    const urlsToSelect = filteredUrls
      .filter(url => !selectedUrls.has(url.url))
      .map(url => url.url);

    // Use the bulk selection function from parent
    onSelectFilteredUrls(urlsToSelect);
  }, [filteredUrls, selectedUrls, onSelectFilteredUrls]);

  // Handle bulk deselection of filtered URLs
  const handleDeselectFilteredUrls = useCallback(() => {
    const urlsToDeselect = filteredUrls
      .filter(url => selectedUrls.has(url.url))
      .map(url => url.url);

    // Use the bulk deselection function from parent
    onDeselectFilteredUrls(urlsToDeselect);
  }, [filteredUrls, selectedUrls, onDeselectFilteredUrls]);

  const handleScrapeSelectedUrls = async () => {
    if (selectedUrls.size === 0) {
      console.error('Please select at least one URL to scrape.');
      return;
    }

    try {
      const urlsArray = Array.from(selectedUrls);
      await onScrapeSelectedUrls(urlsArray);
    } catch (error) {
      console.error('Error scraping URLs:', error);
    }
  };

  if (!isOpen) return null;

  return (
    <ModalOverlay>
      <ModalContent>
        <ModalHeader>
          <ModalTitle>
            <FileSearch size={20} />
            Select Collections to Scrape
          </ModalTitle>
          <CloseButton onClick={onClose}>
            <X size={20} />
          </CloseButton>
        </ModalHeader>

        <div style={{ marginBottom: '1rem' }}>
          {collectionError && (
            <div style={{
              background: 'rgba(255, 107, 107, 0.1)',
              border: '1px solid rgba(255, 107, 107, 0.3)',
              borderRadius: '6px',
              padding: '1rem',
              marginBottom: '1rem',
              color: '#ff6b6b',
              fontSize: '0.875rem'
            }}>
              <strong>Error:</strong> {collectionError}
            </div>
          )}

          <p style={{ color: 'rgba(255, 255, 255, 0.8)', marginBottom: '1rem', fontSize: '0.875rem' }}>
            Found {collections.length} collections in the sitemap. Select which collections to scrape:
          </p>

          <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1rem' }}>
            <ModalButton
              variant="secondary"
              onClick={onLoadUrlsFromCollections}
              disabled={selectedCollections.size === 0}
            >
              Load URLs from Selected Collections
            </ModalButton>
            <ModalButton
              variant="secondary"
              onClick={onSelectAllUrls}
              disabled={discoveredUrls.length === 0}
            >
              Select All URLs
            </ModalButton>
            <ModalButton
              variant="secondary"
              onClick={onClearAllUrls}
              disabled={discoveredUrls.length === 0}
            >
              Clear All
            </ModalButton>
          </div>

          {discoveredUrls.length > 0 && (
            <div style={{ marginBottom: '1rem' }}>
              <FilterInput
                type="text"
                placeholder="Filter URLs by keyword (e.g., 'blog', 'product', 'article')"
                value={urlFilter}
                onChange={(e) => setUrlFilter(e.target.value)}
              />
              {urlFilter && (
                <>
                  <div style={{
                    fontSize: '0.75rem',
                    color: 'rgba(255, 255, 255, 0.6)',
                    marginTop: '0.25rem',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.25rem'
                  }}>
                    <Filter size={12} />
                    Showing {filteredUrls.length} of {discoveredUrls.length} URLs
                    {filteredUrls.length < discoveredUrls.length && (
                      <span style={{ color: '#1db954', cursor: 'pointer', marginLeft: '0.5rem' }}
                            onClick={() => setUrlFilter('')}>
                        (Clear filter)
                      </span>
                    )}
                  </div>

                  <div style={{
                    display: 'flex',
                    gap: '0.5rem',
                    marginTop: '0.5rem',
                    flexWrap: 'wrap'
                  }}>
                    <ModalButton
                      variant="secondary"
                      onClick={handleSelectFilteredUrls}
                      disabled={filteredUrls.length === 0}
                      style={{ fontSize: '0.75rem', padding: '0.375rem 0.75rem' }}
                    >
                      Select All Filtered ({filteredUrls.length})
                    </ModalButton>
                    <ModalButton
                      variant="secondary"
                      onClick={handleDeselectFilteredUrls}
                      disabled={filteredUrls.length === 0}
                      style={{ fontSize: '0.75rem', padding: '0.375rem 0.75rem' }}
                    >
                      Deselect All Filtered ({filteredUrls.filter(url => selectedUrls.has(url.url)).length})
                    </ModalButton>
                  </div>
                </>
              )}
            </div>
          )}

          {discoveredUrls.length === 0 ? (
            <div style={{ maxHeight: '400px', overflowY: 'auto', border: '1px solid rgba(255, 255, 255, 0.1)', borderRadius: '6px', padding: '0.5rem' }}>
              {collections && collections.length > 0 ? collections.map((collection, index) => (
                <div key={index} style={{ marginBottom: '1rem' }}>
                  <div
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      padding: '0.75rem',
                      marginBottom: '0.5rem',
                      background: selectedCollections.has(collection.url) ? 'rgba(29, 185, 84, 0.1)' : 'rgba(255, 255, 255, 0.03)',
                      border: `1px solid ${selectedCollections.has(collection.url) ? 'rgba(29, 185, 84, 0.3)' : 'rgba(255, 255, 255, 0.05)'}`,
                      borderRadius: '6px',
                      cursor: 'pointer',
                      transition: 'all 0.2s ease'
                    }}
                    onClick={() => onToggleCollection(collection.url)}
                  >
                    <input
                      type="checkbox"
                      checked={selectedCollections.has(collection.url)}
                      onChange={() => {}} // Handled by onClick
                      style={{ marginRight: '0.75rem', accentColor: '#1db954' }}
                    />
                    <div style={{ flex: 1 }}>
                      <div style={{ fontSize: '0.875rem', fontWeight: 500, color: '#ffffff', marginBottom: '0.25rem' }}>
                        Collection {index + 1}
                      </div>
                      <div style={{ fontSize: '0.75rem', color: 'rgba(255, 255, 255, 0.6)', wordBreak: 'break-all' }}>
                        {collection.url}
                      </div>
                      <div style={{ fontSize: '0.75rem', color: '#1db954', marginTop: '0.25rem' }}>
                        {collection.url_count} URLs
                      </div>
                    </div>
                  </div>

                  {/* Show URLs from this collection */}
                  <div style={{
                    marginLeft: '1rem',
                    marginTop: '0.5rem',
                    opacity: selectedCollections.has(collection.url) ? 1 : 0.7
                  }}>
                    {collection.urls && collection.urls.length > 0 ? (
                      <div>
                        {collection.urls.slice(0, selectedCollections.has(collection.url) ? 8 : 3).map((url, urlIndex) => (
                          <div
                            key={urlIndex}
                            style={{
                              display: 'flex',
                              alignItems: 'center',
                              padding: '0.25rem 0',
                              fontSize: '0.7rem',
                              color: selectedCollections.has(collection.url) ? '#1db954' : 'rgba(255, 255, 255, 0.7)',
                              wordBreak: 'break-all'
                            }}
                          >
                            <span style={{
                              marginRight: '0.5rem',
                              color: 'rgba(255, 255, 255, 0.5)',
                              fontSize: '0.6rem'
                            }}>
                              •
                            </span>
                            {url}
                          </div>
                        ))}
                        {collection.urls.length > (selectedCollections.has(collection.url) ? 8 : 3) && (
                          <div style={{
                            fontSize: '0.7rem',
                            color: 'rgba(255, 193, 7, 0.8)',
                            padding: '0.25rem 0',
                            fontStyle: 'italic'
                          }}>
                            ... and {collection.urls.length - (selectedCollections.has(collection.url) ? 8 : 3)} more URLs
                          </div>
                        )}
                      </div>
                    ) : (
                      <div style={{
                        fontSize: '0.7rem',
                        color: 'rgba(255, 107, 107, 0.8)',
                        padding: '0.25rem 0',
                        fontStyle: 'italic'
                      }}>
                        No URLs loaded for this collection
                      </div>
                    )}
                  </div>
                </div>
              )) : (
                <div style={{
                  textAlign: 'center',
                  padding: '2rem',
                  color: 'rgba(255, 255, 255, 0.6)',
                  fontSize: '0.875rem'
                }}>
                  No collections found. Try a different sitemap URL.
                </div>
              )}
            </div>
          ) : (
            <div style={{ maxHeight: '400px', overflowY: 'auto', border: '1px solid rgba(255, 255, 255, 0.1)', borderRadius: '6px', padding: '0.5rem' }}>
              {filteredUrls.map((url, index) => (
                <div
                  key={index}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    padding: '0.75rem',
                    marginBottom: '0.5rem',
                    background: selectedUrls.has(url.url) ? 'rgba(29, 185, 84, 0.1)' : 'rgba(255, 255, 255, 0.03)',
                    border: `1px solid ${selectedUrls.has(url.url) ? 'rgba(29, 185, 84, 0.3)' : 'rgba(255, 255, 255, 0.05)'}`,
                    borderRadius: '6px',
                    cursor: 'pointer',
                    transition: 'all 0.2s ease'
                  }}
                  onClick={() => onToggleUrl(url.url)}
                >
                  <input
                    type="checkbox"
                    checked={selectedUrls.has(url.url)}
                    onChange={() => {}} // Handled by onClick
                    style={{ marginRight: '0.75rem', accentColor: '#1db954' }}
                  />
                  <div style={{ flex: 1 }}>
                    <div style={{ fontSize: '0.875rem', fontWeight: 500, color: '#ffffff', marginBottom: '0.25rem' }}>
                      URL {index + 1}
                    </div>
                    <div style={{ fontSize: '0.75rem', color: 'rgba(255, 255, 255, 0.6)', wordBreak: 'break-all' }}>
                      {url.url}
                    </div>
                    <div style={{ fontSize: '0.75rem', color: '#1db954', marginTop: '0.25rem' }}>
                      Status: {url.status}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}

          <div style={{ marginTop: '1rem', padding: '0.75rem', background: 'rgba(255, 255, 255, 0.03)', borderRadius: '6px' }}>
            <div style={{ fontSize: '0.875rem', color: '#ffffff', marginBottom: '0.25rem' }}>
              Step 1: Selected {selectedCollections.size} of {collections.length} collections
            </div>
            <div style={{ fontSize: '0.875rem', color: '#ffffff', marginTop: '0.5rem' }}>
              Step 2: Load URLs from collections
            </div>
            <div style={{ fontSize: '0.875rem', color: '#ffffff', marginTop: '0.5rem' }}>
              Step 3: Select URLs ({discoveredUrls.length > 0 ? `${selectedUrls.size} of ${filteredUrls.length}${urlFilter ? ` (${discoveredUrls.length} total)` : ''} discovered` : 'No URLs loaded yet'})
            </div>
            {isLoading && (
              <div style={{ fontSize: '0.875rem', color: '#1db954', marginTop: '0.5rem' }}>
                Step 4: Scraping URLs {scrapingProgress.current}/{scrapingProgress.total}
              </div>
            )}
            {scrapingProgress.completed && (
              <div style={{ fontSize: '0.875rem', color: '#1db954', marginTop: '0.5rem' }}>
                Step 5: Completed
              </div>
            )}
          </div>
        </div>

        <ModalButtons>
          <ModalButton variant="secondary" onClick={onClose}>
            Cancel
          </ModalButton>
          {discoveredUrls.length > 0 && (
            <ModalButton
              variant="primary"
              onClick={handleScrapeSelectedUrls}
              disabled={selectedUrls.size === 0 || isLoading}
            >
              {isLoading ? (
                <>
                  <RefreshCw size={16} className="spinning" />
                  Scraping and Saving...
                </>
              ) : (
                <>
                  <FileSearch size={16} />
                  Scrape and Save ({selectedUrls.size})
                </>
              )}
            </ModalButton>
          )}
        </ModalButtons>
      </ModalContent>
    </ModalOverlay>
  );
};
