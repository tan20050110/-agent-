import { create } from 'zustand';
import type { Conversation, Message, Task, SubTask, SSEEvent } from '@/types';

interface ChatState {
  conversations: Conversation[];
  currentConvId: number | null;
  messages: Message[];
  loading: boolean;
  currentTask: Task | null;
  executionSteps: { agent: string; description: string; status: string }[];

  setConversations: (list: Conversation[]) => void;
  setCurrentConvId: (id: number | null) => void;
  setMessages: (msgs: Message[]) => void;
  addMessage: (msg: Message) => void;
  setLoading: (v: boolean) => void;
  setCurrentTask: (t: Task | null) => void;
  addExecutionStep: (step: { agent: string; description: string; status: string }) => void;
  updateStepStatus: (agent: string, status: string) => void;
  handleSSEEvent: (evt: SSEEvent) => void;
  resetExecution: () => void;
}

export const useChatStore = create<ChatState>((set, get) => ({
  conversations: [],
  currentConvId: null,
  messages: [],
  loading: false,
  currentTask: null,
  executionSteps: [],

  setConversations: (list) => set({ conversations: list }),
  setCurrentConvId: (id) => set({ currentConvId: id }),
  setMessages: (msgs) => set({ messages: msgs }),
  addMessage: (msg) => set((s) => ({ messages: [...s.messages, msg] })),
  setLoading: (v) => set({ loading: v }),
  setCurrentTask: (t) => set({ currentTask: t }),

  addExecutionStep: (step) =>
    set((s) => ({ executionSteps: [...s.executionSteps, step] })),

  updateStepStatus: (agent, status) =>
    set((s) => ({
      executionSteps: s.executionSteps.map((st) =>
        st.agent === agent ? { ...st, status } : st
      ),
    })),

  resetExecution: () => set({ executionSteps: [], currentTask: null }),

  handleSSEEvent: (evt) => {
    const data = JSON.parse(evt.data);
    switch (evt.event) {
      case 'task_start':
        get().resetExecution();
        break;
      case 'supervisor_decision':
        get().addExecutionStep({
          agent: 'supervisor',
          description: `调度决策 → ${data.next}`,
          status: 'done',
        });
        break;
      case 'step_start':
        if (data.agent) {
          get().addExecutionStep({ agent: data.agent, description: data.description || '', status: 'running' });
        }
        break;
      case 'step_result':
        if (data.agent) {
          get().addExecutionStep({
            agent: data.agent,
            description: data.result ? data.result.substring(0, 100) : '分析完成',
            status: 'done',
          });
        }
        break;
      case 'task_done':
        get().addMessage({
          id: Date.now(),
          conversation_id: get().currentConvId!,
          role: 'agent',
          content: data.summary,
          agent_name: 'orchestrator',
          attachments: [],
          created_at: new Date().toISOString(),
        });
        break;
      case 'task_error':
        get().addMessage({
          id: Date.now(),
          conversation_id: get().currentConvId!,
          role: 'agent',
          content: `执行出错: ${data.error}`,
          agent_name: 'system',
          attachments: [],
          created_at: new Date().toISOString(),
        });
        break;
    }
  },
}));
