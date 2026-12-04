import {create} from 'zustand';
import {AgentState, AgentName, AgentActivityRecord, AGENT_DEFINITIONS} from '../types/agents';

const initialAgentStates = (): Record<AgentName, AgentState> => {
  const result = {} as Record<AgentName, AgentState>;
  for (const def of AGENT_DEFINITIONS) {
    result[def.name] = {name: def.name, status: 'idle'};
  }
  return result;
};

interface AgentStoreState {
  agents: Record<AgentName, AgentState>;
  activityLog: AgentActivityRecord[];
  currentWorkflowId?: string;
  revisionCount: number;
  setAgentStatus: (name: AgentName, status: AgentState['status'], summary?: string) => void;
  addActivity: (activity: AgentActivityRecord) => void;
  setWorkflow: (workflowId: string | undefined) => void;
  setRevisionCount: (n: number) => void;
  reset: () => void;
}

export const useAgentStore = create<AgentStoreState>(set => ({
  agents: initialAgentStates(),
  activityLog: [],
  currentWorkflowId: undefined,
  revisionCount: 0,

  setAgentStatus: (name, status, summary) =>
    set(s => ({
      agents: {
        ...s.agents,
        [name]: {
          ...s.agents[name],
          status,
          last_run: new Date().toISOString(),
          last_output_summary: summary ?? s.agents[name].last_output_summary,
        },
      },
    })),

  addActivity: activity =>
    set(s => ({activityLog: [activity, ...s.activityLog].slice(0, 100)})),

  setWorkflow: id => set({currentWorkflowId: id}),

  setRevisionCount: n => set({revisionCount: n}),

  reset: () => set({agents: initialAgentStates(), activityLog: [], currentWorkflowId: undefined, revisionCount: 0}),
}));
