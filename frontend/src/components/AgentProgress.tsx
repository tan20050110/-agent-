import { Steps, Card } from 'antd';
import { LoadingOutlined, CheckCircleOutlined, ClockCircleOutlined } from '@ant-design/icons';
import { useChatStore } from '@/stores/chat';

export default function AgentProgress() {
  const steps = useChatStore((s) => s.executionSteps);

  if (steps.length === 0) return null;

  const items = steps.map((s) => ({
    title: s.agent,
    description: s.description,
    icon:
      s.status === 'done' ? <CheckCircleOutlined style={{ color: '#52c41a' }} /> :
      s.status === 'running' ? <LoadingOutlined style={{ color: '#1677ff' }} /> :
      <ClockCircleOutlined />,
  }));

  return (
    <Card size="small" title="任务执行中" style={{ margin: '12px 0' }}>
      <Steps direction="vertical" size="small" current={steps.filter((s) => s.status === 'done').length} items={items} />
    </Card>
  );
}
