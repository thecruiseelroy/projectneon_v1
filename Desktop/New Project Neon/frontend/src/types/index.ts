export interface ChatMessage {
  id: string;
  content: string;
  sender: 'user' | 'bot';
  timestamp: Date;
}

export interface ChatRequest {
  message: string;
}

export interface ChatResponse {
  response: string;
  success: boolean;
}

export interface MemoryFile {
  name: string;
  size: number;
  path: string;
  record_count?: number;
  scraped_pages?: number;
  failed_pages?: number;
  storage_type?: string;
}

export interface ApiResponse<T> {
  data?: T;
  error?: string;
}

export interface Theme {
  name: string;
  primary: string;
  secondary: string;
  accent: string;
  background: {
    primary: string;
    secondary: string;
    tertiary: string;
  };
  text: {
    primary: string;
    secondary: string;
    accent: string;
  };
  border: string;
  shadow: string;
  gradient: string;
  hover: string;
  success: string;
  error: string;
  warning: string;
}
