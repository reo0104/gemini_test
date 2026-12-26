export type AlgorithmId =
  | 'fizzbuzz'
  | 'bubble_sort'
  | 'binary_search'
  | 'recursion_factorial'
  | 'bracket_stack';

export interface AlgorithmMeta {
  id: AlgorithmId;
  emoji: string;
  title: string;
  friendly_title: string;
  subtitle: string;
  difficulty: 'かんたん' | 'ちょいムズ';
  category: string;
  summary: string;
  analogy_title: string;
  analogy_text: string;
  real_world_uses: string[];
  pitfall_title: string;
  pitfall_description: string;
  key_takeaways: string[];
  code: string[];
  buggy_code: string[] | null;
  buggy_label: string | null;
  default_params: Record<string, unknown>;
}

export interface TraceStep {
  step_index: number;
  line: number;
  phase: string;
  title: string;
  explanation: string;
  expression: string | null;
  friendly_expr: string | null;
  expression_result: boolean | null;
  variables: Record<string, unknown>;
  changed_vars: string[];
  output: string[];
  visual: Record<string, unknown>;
}

export interface SimulateResponse {
  algorithm_id: AlgorithmId;
  buggy_mode: boolean;
  code: string[];
  params: Record<string, unknown>;
  total_steps: number;
  steps: TraceStep[];
  stats: Record<string, unknown>;
}
