import axios from 'axios';
import { ChatRequest, ChatResponse, MemoryFile } from '../types';

interface ScrapeRequest {
  url: string;
}

interface ScrapeResponse {
  success: boolean;
  message: string;
  data?: any;
}

interface SitemapScrapeRequest {
  url: string;
  scrape_collections?: string[];
}

interface EnhancePromptRequest {
  prompt: string;
}

export interface EnhancedPrompt {
  title: string;
  prompt: string;
  explanation: string;
}

interface EnhancePromptResponse {
  success: boolean;
  original_prompt: string;
  optimized_prompt: string;
  error?: string;
}

interface DiscoverCollectionsResponse {
  success: boolean;
  message: string;
  data?: {
    success: boolean;
    sitemap_url?: string;
    type?: string;
    collections?: Array<{
      url: string;
      url_count: number;
      urls: string[];
    }>;
    total_collections?: number;
    error?: string;
  };
}

interface Prompt {
  id: string;
  title: string;
  content: string;
  tags: string[];
  createdAt: string;
}

interface PromptsResponse {
  success: boolean;
  prompts: Prompt[];
}

interface SavePromptResponse {
  success: boolean;
  message: string;
  prompt?: Prompt;
}

const API_BASE_URL = process.env.NODE_ENV === 'production' ? '' : 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000, // Increased to 60 seconds for prompt enhancement
});

export const chatService = {
  async sendMessage(message: string): Promise<ChatResponse> {
    try {
      const response = await api.post<ChatResponse>('/api/chat', { message });
      return response.data;
    } catch (error) {
      console.error('Error sending message:', error);
      throw new Error('Failed to send message');
    }
  },

  async executeEnhancedPrompt(message: string): Promise<ChatResponse> {
    try {
      console.log('🚀 Executing enhanced prompt with COMPLETELY ISOLATED CLAUDE-3-HAIKU AI INSTANCE...');
      const response = await api.post<ChatResponse>('/api/execute-enhanced-prompt', { message });
      console.log('✅ Enhanced prompt executed with COMPLETELY ISOLATED CLAUDE-3-HAIKU - NO SHARED CONTEXT');
      return response.data;
    } catch (error) {
      console.error('Error executing enhanced prompt:', error);
      throw new Error('Failed to execute enhanced prompt');
    }
  },

  async getMemoryFiles(): Promise<MemoryFile[]> {
    try {
      const response = await api.get<{ files: MemoryFile[] }>('/api/memory-files');
      return response.data.files;
    } catch (error) {
      console.error('Error fetching memory files:', error);
      throw new Error('Failed to fetch memory files');
    }
  },

  async getLastResponse(): Promise<string> {
    try {
      const response = await api.get<{ content: string }>('/api/last-response');
      return response.data.content;
    } catch (error) {
      console.error('Error fetching last response:', error);
      throw new Error('Failed to fetch last response');
    }
  },

  async saveResponse(content: string): Promise<void> {
    try {
      await api.post('/api/save-response', { message: content });
    } catch (error) {
      console.error('Error saving response:', error);
      throw new Error('Failed to save response');
    }
  },

  async clearChat(): Promise<void> {
    try {
      await api.post('/api/clear-chat');
    } catch (error) {
      console.error('Error clearing chat:', error);
      throw new Error('Failed to clear chat');
    }
  },

  async healthCheck(): Promise<{ status: string; agent_model: string }> {
    try {
      const response = await api.get<{ status: string; agent_model: string }>('/api/health');
      return response.data;
    } catch (error) {
      console.error('Health check failed:', error);
      throw new Error('Health check failed');
    }
  },

  async scrapeUrl(url: string): Promise<ScrapeResponse> {
    try {
      const response = await api.post<ScrapeResponse>('/api/scrape-url', { url });
      return response.data;
    } catch (error) {
      console.error('Error scraping URL:', error);
      throw new Error('Failed to scrape URL');
    }
  },

  async scrapeSitemap(url: string, scrapeCollections?: string[]): Promise<ScrapeResponse> {
    try {
      const request: SitemapScrapeRequest = { url };
      if (scrapeCollections && scrapeCollections.length > 0) {
        request.scrape_collections = scrapeCollections;
      }
      const response = await api.post<ScrapeResponse>('/api/scrape-sitemap', request);
      return response.data;
    } catch (error) {
      console.error('Error scraping sitemap:', error);
      throw new Error('Failed to scrape sitemap');
    }
  },

  async discoverCollections(url: string): Promise<DiscoverCollectionsResponse> {
    try {
      const response = await api.post<DiscoverCollectionsResponse>('/api/discover-sitemap-collections', { url });
      return response.data;
    } catch (error) {
      console.error('Error discovering collections:', error);
      throw new Error('Failed to discover collections');
    }
  },

  async deleteMemoryFile(filename: string): Promise<ScrapeResponse> {
    try {
      const response = await api.delete<ScrapeResponse>('/api/memory-files', {
        data: { filename }
      });
      return response.data;
    } catch (error) {
      console.error('Error deleting memory file:', error);
      throw new Error('Failed to delete memory file');
    }
  },

  async clearMemoryFiles(): Promise<ScrapeResponse> {
    try {
      const response = await api.delete<ScrapeResponse>('/api/memory-files/all');
      return response.data;
    } catch (error) {
      console.error('Error clearing memory files:', error);
      throw new Error('Failed to clear memory files');
    }
  },

  async scrapeSelectedUrls(urls: string[]): Promise<ScrapeResponse> {
    try {
      const response = await api.post<ScrapeResponse>('/api/scrape-selected-urls', { urls });
      return response.data;
    } catch (error) {
      console.error('Error scraping selected URLs:', error);
      throw new Error('Failed to scrape selected URLs');
    }
  },

  async enhancePrompt(prompt: string): Promise<EnhancePromptResponse> {
    try {
      const request: EnhancePromptRequest = { prompt };
      console.log('🚀 Starting prompt enhancement...', { promptLength: prompt.length });

      // Add cache-busting parameter to prevent cached responses
      const cacheBuster = Date.now();
      const response = await api.post<EnhancePromptResponse>(`/api/enhance-prompt?_cb=${cacheBuster}`, request, {
        headers: {
          'Cache-Control': 'no-cache',
          'Pragma': 'no-cache'
        }
      });

      console.log('✅ Prompt enhancement completed:', response.data.success);
      return response.data;
    } catch (error: any) {
      console.error('❌ Error enhancing prompt:', error);

      // Provide more specific error messages
      if (error.code === 'ECONNABORTED') {
        throw new Error('Request timed out. The prompt may be too long or the server is busy. Try a shorter prompt or try again later.');
      } else if (error.response?.status === 500) {
        throw new Error('Server error occurred. Please check your API key configuration and try again.');
      } else if (error.response?.status === 429) {
        throw new Error('Rate limit exceeded. Please wait a moment before trying again.');
      } else if (!error.response) {
        throw new Error('Network error. Please check your connection and ensure the backend server is running.');
      } else {
        throw new Error(`Enhancement failed: ${error.message || 'Unknown error'}`);
      }
    }
  },

  async getPrompts(): Promise<Prompt[]> {
    try {
      const response = await api.get<PromptsResponse>('/api/prompts');
      return response.data.prompts || [];
    } catch (error) {
      console.error('Error fetching prompts:', error);
      throw new Error('Failed to fetch prompts');
    }
  },

  async savePrompt(content: string, title?: string, tags?: string[]): Promise<SavePromptResponse> {
    try {
      const promptTitle = title || (content.length > 50 ? content.substring(0, 50) + '...' : content);
      const response = await api.post<SavePromptResponse>('/api/prompts', {
        title: promptTitle,
        content,
        tags: tags || []
      });
      return response.data;
    } catch (error) {
      console.error('Error saving prompt:', error);
      throw new Error('Failed to save prompt');
    }
  },

  async updatePrompt(promptId: string, title: string, content: string, tags?: string[]): Promise<SavePromptResponse> {
    try {
      const response = await api.put<SavePromptResponse>(`/api/prompts/${promptId}`, {
        title,
        content,
        tags: tags || []
      });
      return response.data;
    } catch (error) {
      console.error('Error updating prompt:', error);
      throw new Error('Failed to update prompt');
    }
  },

  async deletePrompt(promptId: string): Promise<SavePromptResponse> {
    try {
      const response = await api.delete<SavePromptResponse>(`/api/prompts/${promptId}`);
      return response.data;
    } catch (error: any) {
      console.error('Error deleting prompt:', error);

      // Handle 404 errors (prompt already deleted) gracefully
      if (error?.response?.status === 404) {
        return {
          success: true,
          message: 'Prompt was already deleted',
          prompt: { id: promptId }
        };
      }

      throw new Error('Failed to delete prompt');
    }
  },

  async updateModel(model: string): Promise<{success: boolean; message: string; model: string}> {
    try {
      const response = await api.post('/api/update-model', { model });
      return response.data;
    } catch (error) {
      console.error('Error updating model:', error);
      throw new Error('Failed to update model');
    }
  },

  async getCurrentModel(): Promise<{success: boolean; model: string}> {
    try {
      const response = await api.get('/api/current-model');
      return response.data;
    } catch (error) {
      console.error('Error getting current model:', error);
      throw new Error('Failed to get current model');
    }
  },

  async uploadMemoryFile(file: File): Promise<ScrapeResponse> {
    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await api.post<ScrapeResponse>('/api/upload-memory-file', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      return response.data;
    } catch (error: any) {
      console.error('Error uploading memory file:', error);

      // Handle specific error responses
      if (error.response?.data?.detail) {
        return {
          success: false,
          message: error.response.data.detail,
        };
      }

      throw new Error('Failed to upload memory file');
    }
  },

  async bidirectionalSync(): Promise<any> {
    try {
      const response = await api.post('/api/bidirectional-sync');
      return response.data;
    } catch (error) {
      console.error('Error performing bidirectional sync:', error);
      throw new Error('Failed to perform bidirectional sync');
    }
  },

  async getSyncStatus(): Promise<any> {
    try {
      const response = await api.get('/api/sync-status');
      return response.data;
    } catch (error) {
      console.error('Error getting sync status:', error);
      throw new Error('Failed to get sync status');
    }
  },

  async clearCache(): Promise<any> {
    try {
      const response = await api.post('/api/clear-cache');
      return response.data;
    } catch (error) {
      console.error('Error clearing cache:', error);
      throw new Error('Failed to clear cache');
    }
  },

  async syncDomain(domain: string): Promise<any> {
    try {
      const response = await api.post('/api/sync-domain', { domain });
      return response.data;
    } catch (error) {
      console.error('Error syncing domain:', error);
      throw new Error('Failed to sync domain');
    }
  },

  async getSettings(): Promise<{success: boolean; message: string; settings: any}> {
    try {
      const response = await api.get('/api/settings');
      return response.data;
    } catch (error) {
      console.error('Error getting settings:', error);
      throw new Error('Failed to get settings');
    }
  },

  async updateSettings(settings: {
    api_key?: string;
    model?: string;
    supabase_url?: string;
    supabase_key?: string;
    use_supabase_memory?: boolean;
    max_rag_context_length?: number;
    token_limit?: number;
  }): Promise<{success: boolean; message: string}> {
    try {
      const response = await api.post('/api/settings', settings);
      return response.data;
    } catch (error) {
      console.error('Error updating settings:', error);
      throw new Error('Failed to update settings');
    }
  },

  // async autoSync(): Promise<any> {
  //   try {
  //     const response = await api.post('/api/auto-sync');
  //     return response.data;
  //   } catch (error) {
  //     console.error('Error performing auto sync:', error);
  //     return { success: false, message: 'Auto sync failed', synced: 0, skipped: 0 };
  //   }
  // }
};
