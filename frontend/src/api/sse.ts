import type { SSEEvent } from '@/types';

export function subscribeTaskStream(
  convId: number,
  content: string,
  onEvent: (event: SSEEvent) => void,
  onError?: (err: Event) => void
): EventSource {
  const url = `/api/v1/conversations/${convId}/messages/stream?content=${encodeURIComponent(content)}`;
  const es = new EventSource(url);

  const eventTypes = ['task_start', 'step_start', 'step_chunk', 'step_result', 'task_done', 'task_error'];

  eventTypes.forEach((type) => {
    es.addEventListener(type, (e: MessageEvent) => {
      onEvent({ event: type, data: e.data });
    });
  });

  es.onerror = (err) => {
    onError?.(err);
    es.close();
  };

  es.addEventListener('task_done', () => es.close());
  es.addEventListener('task_error', () => es.close());

  return es;
}
