import { Avatar, Card, Tag } from 'antd';
import { UserOutlined, RobotOutlined } from '@ant-design/icons';
import ReactMarkdown from 'react-markdown';
import type { Message } from '@/types';

interface Props {
  message: Message;
}

export default function MessageBubble({ message }: Props) {
  const isUser = message.role === 'user';

  return (
    <div style={{ display: 'flex', gap: 12, marginBottom: 16, flexDirection: isUser ? 'row-reverse' : 'row' }}>
      <Avatar icon={isUser ? <UserOutlined /> : <RobotOutlined />} style={{ background: isUser ? '#1677ff' : '#52c41a' }} />
      <Card
        size="small"
        title={
          message.agent_name ? (
            <Tag color="blue">{message.agent_name}</Tag>
          ) : isUser ? '你' : '智能体'
        }
        style={{ maxWidth: '75%' }}
      >
        <ReactMarkdown>{message.content}</ReactMarkdown>
      </Card>
    </div>
  );
}
