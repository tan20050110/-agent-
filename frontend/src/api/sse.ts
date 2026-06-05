import type { SSEEvent } from '@/types';

let lastStepCount = 0;

export function subscribeTaskStream(
  convId: number,
  taskId: number,
  onEvent: (event: SSEEvent) => void,
  onError?: () => void,
  onComplete?: () => void
): () => void {
  lastStepCount = 0;
  let active = true;

  const poll = async () => {
    if (!active) return;

    try {
      const res = await fetch(`/api/v1/conversations/${convId}/tasks/${taskId}`);
      const json = await res.json();
      const task = json.data;
      if (!task) return;

      // 有 sub_tasks 就推送步骤
      const steps = task.sub_tasks?.sub_tasks || [];

      // task_start 只发一次
      if (lastStepCount === 0 && steps.length > 0) {
        onEvent({ event: 'task_start', data: JSON.stringify({ task_id: task.id, sub_tasks: steps }) });
      }

      // 发送新步骤
      while (lastStepCount < steps.length) {
        const step = steps[lastStepCount];
        onEvent({
          event: step.event || 'step_result',
          data: JSON.stringify(step.data || step),
        });
        lastStepCount++;
      }

      if (task.status === 'done') {
        onEvent({ event: 'task_done', data: JSON.stringify({ summary: task.result }) });
        onComplete?.();
        return;
      }

      if (task.status === 'failed') {
        onEvent({ event: 'task_error', data: JSON.stringify({ error: task.error_log }) });
        onError?.();
        return;
      }

      if (active) setTimeout(poll, 1000);
    } catch (err) {
      if (active) {
        onError?.();
      }
    }
  };

  setTimeout(poll, 500);
  return () => { active = false; };
}
