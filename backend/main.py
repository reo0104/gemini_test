from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from algorithms import ORDERED_IDS, REGISTRY
from models import AlgorithmMeta, SimulateRequest, SimulateResponse

app = FastAPI(
    title="LogicLens API",
    description="プログラミング初心者が躓きやすいロジックのステップ実行トレースエンジン",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/algorithms", response_model=list[AlgorithmMeta])
def list_algorithms() -> list[AlgorithmMeta]:
    return [REGISTRY[algo_id].META for algo_id in ORDERED_IDS]


@app.post("/api/simulate", response_model=SimulateResponse)
def simulate_algorithm(req: SimulateRequest) -> SimulateResponse:
    module = REGISTRY.get(req.algorithm_id)
    if module is None:
        raise HTTPException(status_code=404, detail=f"Unknown algorithm: {req.algorithm_id}")

    use_buggy = bool(req.buggy_mode and module.META.buggy_code is not None)
    steps, stats, clean_params = module.simulate(req.params, buggy_mode=use_buggy)
    code = module.META.buggy_code if use_buggy and module.META.buggy_code else module.META.code

    return SimulateResponse(
        algorithm_id=req.algorithm_id,
        buggy_mode=use_buggy,
        code=code,
        params=clean_params,
        total_steps=len(steps),
        steps=steps,
        stats=stats,
    )
