import axios from 'axios';
import type { APIResponse, Conversation, Message, Task, UploadedFile } from '@/types';

const api = axios.create({ baseURL: '/api/v1' });

export async function createConversation(title = '新对话'): Promise<Conversation> {
  const res = await api.post<APIResponse<Conversation>>('/conversations', { title });
  return res.data.data;
}

export async function listConversations(): Promise<Conversation[]> {
  const res = await api.get<APIResponse<Conversation[]>>('/conversations');
  return res.data.data;
}

export async function getConversation(id: number): Promise<Conversation & { messages: Message[] }> {
  const res = await api.get<APIResponse<Conversation & { messages: Message[] }>>(`/conversations/${id}`);
  return res.data.data;
}

export async function deleteConversation(id: number): Promise<void> {
  await api.delete(`/conversations/${id}`);
}

export async function sendMessage(convId: number, content: string, files: UploadedFile[] = []): Promise<{ message_id: number; task_id: number }> {
  const res = await api.post<APIResponse<{ message_id: number; task_id: number }>>(`/conversations/${convId}/messages`, {
    content,
    files,
  });
  return res.data.data;
}

export async function getMessages(convId: number): Promise<Message[]> {
  const res = await api.get<APIResponse<Message[]>>(`/conversations/${convId}/messages`);
  return res.data.data;
}

export async function getTask(convId: number, taskId: number): Promise<Task | null> {
  const res = await api.get<APIResponse<Task>>(`/conversations/${convId}/tasks/${taskId}`);
  return res.data.data;
}

export async function uploadFile(file: File): Promise<UploadedFile> {
  const form = new FormData();
  form.append('file', file);
  const res = await api.post<APIResponse<UploadedFile>>('/files/upload', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return res.data.data;
}
