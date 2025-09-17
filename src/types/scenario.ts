export interface Scenario {
  id: string;
  title: string;
  description: string;
  difficulty: 'beginner' | 'intermediate' | 'advanced';
  downloadFileUrl: string;
  requirements: string[];
  checkPoints: string[];
  isActive: boolean;
  createdAt: string;
}

export interface ScenarioState {
  scenarios: Scenario[];
  selectedScenario: string | null;
  loading: boolean;
  error: string | null;
}