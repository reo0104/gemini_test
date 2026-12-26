import type { AlgorithmId, AlgorithmMeta, SimulateResponse } from './types';

const API_BASE = '/api';

export async function fetchAlgorithms(): Promise<AlgorithmMeta[]> {
  const res = await fetch(`${API_BASE}/algorithms`);
  if (!res.ok) {
    throw new Error(`アルゴリズム一覧の取得に失敗しました (${res.status})`);
  }
  return res.json();
}

export async function simulateAlgorithm(
  algorithmId: AlgorithmId,
  params: Record<string, unknown>,
  buggyMode: boolean,
): Promise<SimulateResponse> {
  const res = await fetch(`${API_BASE}/simulate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      algorithm_id: algorithmId,
      params,
      buggy_mode: buggyMode,
    }),
  });
  if (!res.ok) {
    throw new Error(`シミュレーション実行に失敗しました (${res.status})`);
  }
  return res.json();
}
