import { useEffect, useRef, useState } from 'react';
import { useParams } from 'react-router-dom';
import { Input, Button, Space, Typography } from 'antd';
import { SendOutlined } from '@ant-design/icons';
import { useChatStore } from '@/stores/chat';
import { getConversation } from '@/api/client';
import { subscribeTaskStream } from '@/api/sse';
import MessageBubble from '@/components/MessageBubble';
import AgentProgress from '@/components/AgentProgress';
import FileUpload from '@/components/FileUpload';
import type { UploadedFile } from '@/types';

export default function ChatPage() {
  const { id } = useParams<{ id: string }>();
  const convId = Number(id);
  const [inputText, setInputText] = useState('');
  const [files, setFiles] = useState<UploadedFile[]>([]);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const {
    messages,
    loading,
    setMessages,
    setLoading,
    setCurrentConvId,
    handleSSEEvent,
    resetExecution,
  } = useChatStore();

  useEffect(() => {
    if (convId) {
      setCurrentConvId(convId);
      resetExecution();
      getConversation(convId).then((conv) => setMessages(conv.messages || []));
    }
  }, [convId]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = () => {
    if (!inputText.trim() || !convId) return;
    setLoading(true);

    const userMsg = {
      id: Date.now(),
      conversation_id: convId,
      role: 'user' as const,
      content: inputText,
      attachments: [],
      created_at: new Date().toISOString(),
    };
    useChatStore.getState().addMessage(userMsg);

    subscribeTaskStream(
      convId,
      inputText,
      (evt) => handleSSEEvent(evt),
      () => setLoading(false)
    );

    setInputText('');
    setFiles([]);
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100vh', padding: 16 }}>
      <Typography.Title level={4} style={{ margin: 0, padding: '8px 0' }}>
        多模态智能体协助平台
      </Typography.Title>

      <div style={{ flex: 1, overflow: 'auto', padding: '16px 0' }}>
        {messages.map((m) => (
          <MessageBubble key={m.id} message={m} />
        ))}
        <AgentProgress />
        <div ref={messagesEndRef} />
      </div>

      <div style={{ padding: '12px 0', borderTop: '1px solid #f0f0f0' }}>
        <FileUpload files={files} onChange={setFiles} />

        <Space.Compact style={{ width: '100%', marginTop: 12 }}>
          <Input.TextArea
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            onPressEnter={(e) => {
              if (!e.shiftKey) { e.preventDefault(); handleSend(); }
            }}
            placeholder="输入任务描述... (Enter 发送，Shift+Enter 换行)"
            autoSize={{ minRows: 1, maxRows: 4 }}
            disabled={loading}
          />
          <Button type="primary" icon={<SendOutlined />} onClick={handleSend} loading={loading}>
            发送
          </Button>
        </Space.Compact>
      </div>
    </div>
  );
}
