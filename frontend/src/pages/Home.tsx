import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { List, Button, Popconfirm, Typography, Empty } from 'antd';
import { PlusOutlined, MessageOutlined, DeleteOutlined } from '@ant-design/icons';
import { createConversation, listConversations, deleteConversation } from '@/api/client';
import { useChatStore } from '@/stores/chat';
import type { Conversation } from '@/types';

export default function HomePage() {
  const [list, setList] = useState<Conversation[]>([]);
  const setConversations = useChatStore((s) => s.setConversations);
  const navigate = useNavigate();

  useEffect(() => {
    listConversations().then((data) => {
      setList(data);
      setConversations(data);
    });
  }, []);

  const handleCreate = async () => {
    const conv = await createConversation();
    setList((prev) => [conv, ...prev]);
    navigate(`/chat/${conv.id}`);
  };

  const handleDelete = async (id: number) => {
    await deleteConversation(id);
    setList((prev) => prev.filter((c) => c.id !== id));
  };

  return (
    <div style={{ maxWidth: 700, margin: '60px auto', padding: 16 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <Typography.Title level={3} style={{ margin: 0 }}>对话列表</Typography.Title>
        <Button type="primary" icon={<PlusOutlined />} onClick={handleCreate}>
          新建对话
        </Button>
      </div>

      {list.length === 0 ? (
        <Empty description="暂无对话，点击上方按钮创建" />
      ) : (
        <List
          dataSource={list}
          renderItem={(item) => (
            <List.Item
              actions={[
                <Button type="link" icon={<MessageOutlined />} onClick={() => navigate(`/chat/${item.id}`)}>
                  进入
                </Button>,
                <Popconfirm title="确定删除此对话?" onConfirm={() => handleDelete(item.id)}>
                  <Button type="link" danger icon={<DeleteOutlined />}>删除</Button>
                </Popconfirm>,
              ]}
            >
              <List.Item.Meta
                title={item.title}
                description={new Date(item.created_at).toLocaleString('zh-CN')}
              />
            </List.Item>
          )}
        />
      )}
    </div>
  );
}
