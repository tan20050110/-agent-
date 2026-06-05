export interface Conversation {
  id: number;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface Attachment {
  id: number;
  filename: string;
  mime_type: string;
  size: number;
  content_preview?: string;
  created_at: string;
}

export interface Message {
  id: number;
  conversation_id: number;
  role: 'user' | 'agent';
  content: string;
  agent_name?: string;
  tool_calls?: Record<string, unknown>;
  attachments: Attachment[];
  created_at: string;
}

export interface SubTask {
  agent: string;
  description: string;
}

export interface Task {
  id: number;
  conversation_id: number;
  status: 'pending' | 'running' | 'done' | 'failed';
  sub_tasks?: { sub_tasks: SubTask[] };
  result?: string;
  error_log?: string;
  started_at?: string;
  completed_at?: string;
  created_at: string;
}

export interface SSEEvent {
  event: string;
  data: string;
}

export interface UploadedFile {
  filename: string;
  stored_name: string;
  file_path: string;
  mime_type: string;
  size: number;
  content_preview?: string;
}

export interface APIResponse<T = unknown> {
  code: number;
  message: string;
  data: T;
}
