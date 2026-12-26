from typing import Any, Literal, Optional
from pydantic import BaseModel, Field


class AlgorithmMeta(BaseModel):
    id: str
    emoji: str
    title: str
    friendly_title: str
    subtitle: str
    difficulty: Literal["かんたん", "ちょいムズ"]
    category: str
    summary: str
    analogy_title: str
    analogy_text: str
    real_world_uses: list[str]
    pitfall_title: str
    pitfall_description: str
    key_takeaways: list[str]
    code: list[str]
    buggy_code: Optional[list[str]] = None
    buggy_label: Optional[str] = None
    default_params: dict[str, Any]


class TraceStep(BaseModel):
    step_index: int
    line: int
    phase: str
    title: str
    explanation: str
    expression: Optional[str] = None
    friendly_expr: Optional[str] = None
    expression_result: Optional[bool] = None
    variables: dict[str, Any] = Field(default_factory=dict)
    changed_vars: list[str] = Field(default_factory=list)
    output: list[str] = Field(default_factory=list)
    visual: dict[str, Any] = Field(default_factory=dict)


class SimulateRequest(BaseModel):
    algorithm_id: str
    params: dict[str, Any] = Field(default_factory=dict)
    buggy_mode: bool = False


class SimulateResponse(BaseModel):
    algorithm_id: str
    buggy_mode: bool
    code: list[str]
    params: dict[str, Any]
    total_steps: int
    steps: list[TraceStep]
    stats: dict[str, Any] = Field(default_factory=dict)
