import { useState, useEffect } from 'react';
import { chatService } from '../../services/api';
import { MemoryFile } from '../../types';

export const useMemoryFiles = () => {
  const [memoryFiles, setMemoryFiles] = useState<MemoryFile[]>([]);
  const [isLoadingFiles, setIsLoadingFiles] = useState(true);

  const loadMemoryFiles = async () => {
    try {
      setIsLoadingFiles(true);
      console.log('🔄 Loading memory files...');
      const files = await chatService.getMemoryFiles();
      console.log('📁 Memory files loaded:', files);
      setMemoryFiles(files);
    } catch (error) {
      console.error('Failed to load memory files:', error);
    } finally {
      setIsLoadingFiles(false);
    }
  };

  const deleteMemoryFile = async (filename: string) => {
    console.log('🗑️ Deleting memory file:', filename);
    const result = await chatService.deleteMemoryFile(filename);
    console.log('🗑️ Delete result:', result);
    if (result.success) {
      console.log('🔄 Refreshing memory files after deletion...');
      await loadMemoryFiles(); // Refresh the list
      return { success: true };
    }
    return result;
  };

  const clearMemoryFiles = async () => {
    console.log('🧹 Clearing all memory files...');
    const result = await chatService.clearMemoryFiles();
    console.log('🧹 Clear result:', result);
    if (result.success) {
      console.log('🔄 Refreshing memory files after clearing...');
      await loadMemoryFiles(); // Refresh the list
      return result;
    }
    return result;
  };

  useEffect(() => {
    loadMemoryFiles();
  }, []);

  return {
    memoryFiles,
    isLoadingFiles,
    loadMemoryFiles,
    deleteMemoryFile,
    clearMemoryFiles
  };
};
