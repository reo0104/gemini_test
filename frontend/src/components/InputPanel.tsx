import { useEffect, useState } from 'react';
import { RefreshCw, Shuffle, SlidersHorizontal } from 'lucide-react';
import type { AlgorithmId } from '../types';

interface InputPanelProps {
  algorithmId: AlgorithmId;
  params: Record<string, unknown>;
  onApply: (nextParams: Record<string, unknown>) => void;
}

export function InputPanel({ algorithmId, params, onApply }: InputPanelProps) {
  const [nVal, setNVal] = useState<number>(15);
  const [arrayText, setArrayText] = useState<string>('5, 3, 8, 4, 2');
  const [targetVal, setTargetVal] = useState<string>('23');
  const [exprVal, setExprVal] = useState<string>('({[]})');

  useEffect(() => {
    if (algorithmId === 'fizzbuzz' || algorithmId === 'recursion_factorial') {
      setNVal(Number(params.n ?? (algorithmId === 'fizzbuzz' ? 15 : 4)));
    } else if (algorithmId === 'bubble_sort') {
      const arr = Array.isArray(params.array) ? params.array : [5, 3, 8, 4, 2];
      setArrayText(arr.join(', '));
    } else if (algorithmId === 'binary_search') {
      const arr = Array.isArray(params.array) ? params.array : [2, 5, 8, 12, 16, 23, 38, 56, 72, 91];
      setArrayText(arr.join(', '));
      setTargetVal(String(params.target ?? 23));
    } else if (algorithmId === 'bracket_stack') {
      setExprVal(String(params.expression ?? '({[]})'));
    }
  }, [algorithmId, params]);

  const parseArray = (text: string): number[] =>
    text
      .split(/[\s,、]+/)
      .map((s) => Number(s.trim()))
      .filter((num) => !Number.isNaN(num));

  const handleRandomArray = () => {
    const len = algorithmId === 'bubble_sort' ? 6 : 9;
    const nums: number[] = [];
    while (nums.length < len) {
      const v = Math.floor(Math.random() * 88) + 5;
      if (!nums.includes(v)) nums.push(v);
    }
    if (algorithmId === 'binary_search') {
      nums.sort((a, b) => a - b);
      const picked = nums[Math.floor(Math.random() * nums.length)];
      setArrayText(nums.join(', '));
      setTargetVal(String(picked));
      onApply({ array: nums, target: picked });
    } else {
      setArrayText(nums.join(', '));
      onApply({ array: nums });
    }
  };

  return (
    <div className="card">
      <div className="card-header">
        <div className="card-header-title">
          <SlidersHorizontal size={16} color="#4f46e5" />
          入力データを変えて実験する
        </div>
      </div>
      <div className="card-body">
        {algorithmId === 'fizzbuzz' && (
          <div>
            <div className="input-panel">
              <div className="field-group">
                <label className="field-label">上限の数 n（1〜30）: {nVal}</label>
                <input
                  type="range"
                  min={5}
                  max={30}
                  value={nVal}
                  onChange={(e) => {
                    const next = Number(e.target.value);
                    setNVal(next);
                    onApply({ n: next });
                  }}
                />
              </div>
              <button className="btn-primary-sm" onClick={() => onApply({ n: 15 })}>
                15に戻す
              </button>
            </div>
            <div className="preset-row">
              <button className="preset-chip" onClick={() => onApply({ n: 15 })}>
                基本 (n=15)
              </button>
              <button className="preset-chip" onClick={() => onApply({ n: 20 })}>
                少し長め (n=20)
              </button>
              <button className="preset-chip" onClick={() => onApply({ n: 30 })}>
                FizzBuzz 2回 (n=30)
              </button>
            </div>
          </div>
        )}

        {algorithmId === 'bubble_sort' && (
          <div>
            <div className="input-panel">
              <div className="field-group">
                <label className="field-label">並べ替える配列（カンマ区切り・3〜9個）</label>
                <input
                  className="text-input mono"
                  value={arrayText}
                  onChange={(e) => setArrayText(e.target.value)}
                />
              </div>
              <button className="btn-secondary" onClick={handleRandomArray}>
                <Shuffle size={14} />
                ランダム
              </button>
              <button
                className="btn-primary-sm"
                onClick={() => onApply({ array: parseArray(arrayText) })}
              >
                <RefreshCw size={14} />
                実行
              </button>
            </div>
            <div className="preset-row">
              <button className="preset-chip" onClick={() => onApply({ array: [5, 3, 8, 4, 2] })}>
                定番 [5, 3, 8, 4, 2]
              </button>
              <button className="preset-chip" onClick={() => onApply({ array: [9, 7, 5, 3, 1] })}>
                最悪ケース（逆順）
              </button>
              <button className="preset-chip" onClick={() => onApply({ array: [1, 2, 3, 5, 4] })}>
                ほぼ整列済み
              </button>
            </div>
          </div>
        )}

        {algorithmId === 'binary_search' && (
          <div>
            <div className="input-panel">
              <div className="field-group" style={{ flex: 2 }}>
                <label className="field-label">ソート済み配列（自動整列されます）</label>
                <input
                  className="text-input mono"
                  value={arrayText}
                  onChange={(e) => setArrayText(e.target.value)}
                />
              </div>
              <div className="field-group" style={{ maxWidth: 110, minWidth: 90 }}>
                <label className="field-label">探す値 target</label>
                <input
                  className="text-input mono"
                  type="number"
                  value={targetVal}
                  onChange={(e) => setTargetVal(e.target.value)}
                />
              </div>
              <button className="btn-secondary" onClick={handleRandomArray}>
                <Shuffle size={14} />
              </button>
              <button
                className="btn-primary-sm"
                onClick={() =>
                  onApply({ array: parseArray(arrayText), target: Number(targetVal) })
                }
              >
                <RefreshCw size={14} />
                実行
              </button>
            </div>
            <div className="preset-row">
              <button
                className="preset-chip"
                onClick={() =>
                  onApply({ array: [2, 5, 8, 12, 16, 23, 38, 56, 72, 91], target: 23 })
                }
              >
                見つかる (23)
              </button>
              <button
                className="preset-chip"
                onClick={() =>
                  onApply({ array: [2, 5, 8, 12, 16, 23, 38, 56, 72, 91], target: 91 })
                }
              >
                右端の91（バグ版で無限ループ！）
              </button>
              <button
                className="preset-chip"
                onClick={() =>
                  onApply({ array: [2, 5, 8, 12, 16, 23, 38, 56, 72, 91], target: 40 })
                }
              >
                見つからない (40)
              </button>
            </div>
          </div>
        )}

        {algorithmId === 'recursion_factorial' && (
          <div>
            <div className="input-panel">
              <div className="field-group">
                <label className="field-label">計算する階乗 n!（1〜6）: {nVal}!</label>
                <input
                  type="range"
                  min={1}
                  max={6}
                  value={nVal}
                  onChange={(e) => {
                    const next = Number(e.target.value);
                    setNVal(next);
                    onApply({ n: next });
                  }}
                />
              </div>
            </div>
            <div className="preset-row">
              {[2, 3, 4, 5, 6].map((v) => (
                <button key={v} className="preset-chip" onClick={() => onApply({ n: v })}>
                  factorial({v})
                </button>
              ))}
            </div>
          </div>
        )}

        {algorithmId === 'bracket_stack' && (
          <div>
            <div className="input-panel">
              <div className="field-group">
                <label className="field-label">括弧の文字列（ ( ) [ ] {'{ }'} ）</label>
                <input
                  className="text-input mono"
                  value={exprVal}
                  onChange={(e) => setExprVal(e.target.value)}
                />
              </div>
              <button
                className="btn-primary-sm"
                onClick={() => onApply({ expression: exprVal })}
              >
                <RefreshCw size={14} />
                検証
              </button>
            </div>
            <div className="preset-row">
              <button className="preset-chip" onClick={() => onApply({ expression: '({[]})' })}>
                正しい入れ子 ({'({[]})'})
              </button>
              <button className="preset-chip" onClick={() => onApply({ expression: '([)]' })}>
                交差バグ ([)]
              </button>
              <button className="preset-chip" onClick={() => onApply({ expression: '((())' })}>
                閉じ忘れ ((())
              </button>
              <button className="preset-chip" onClick={() => onApply({ expression: ')(' })}>
                逆順 )(
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
