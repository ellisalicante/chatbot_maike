from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Union
import os, subprocess, json, sys

# Initialize FastAPI application
app = FastAPI()

# Enable CORS for all origins, methods, and headers
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class BaseInput(BaseModel):
    """
    Shared request payload for both endpoints.

    - `essay` MUST already be wrapped with <para-body>…</para-body>.
    - `chat_history`: {"0":[{role,content},…], "1":[…], ...}.
    - `essay_versions`: {"0":"<para-body>…</para-body>", ...}.
    - `memory`: latest model state previously returned.
    """
    question_essay: str
    essay: str
    chat_history: Dict[str, List[Dict[str, str]]]
    essay_versions: Dict[str, str]
    memory: Dict[str, Any]


class AnalysisOutput(BaseModel):
    """
    Normalized response.

    - Arrays are co-indexed (same length/order).
    - `arg_eff` is a list of strings (e.g., "strong", "weak", "1", "0").
    - `final_output` is the assistant-style message for the student.
    - `memory` is the updated state to persist client-side.
    """
    arg_id: List[str]
    arg_text: List[str]
    arg_type: List[str]
    arg_eff: List[str]
    final_output: str
    memory: Dict[str, Any]


def run_argument_mining_with_mode(body: BaseInput, perf_am: bool, timeout: int = 600) -> Dict[str, Any]:
    """
    Run local `launch_main.py` with the given mode and extract JSON between markers.
    """
    cmd = [
        sys.executable, "launch_main.py",
        "--question_essay", body.question_essay,
        "--essay", body.essay,
        "--chat_history", json.dumps(body.chat_history),
        "--essay_versions", json.dumps(body.essay_versions),
        "--perf_AM", str(perf_am),
        "--memory", json.dumps(body.memory),
    ]

    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        env={**os.environ},
        timeout=timeout,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"Error running launch_main.py:\nSTDERR:\n{proc.stderr}\n\nSTDOUT:\n{proc.stdout}"
        )

    out = proc.stdout
    start_marker = "===JSON_OUTPUT_START==="
    end_marker = "===JSON_OUTPUT_END==="

    start = out.find(start_marker)
    end = out.find(end_marker)
    if start == -1 or end == -1:
        raise HTTPException(500, f"JSON markers not found in output. Full output:\n{out}")

    chunk = out[start + len(start_marker):end].strip()
    try:
        res = json.loads(chunk)
    except json.JSONDecodeError as e:
        raise HTTPException(500, f"Invalid JSON: {e.msg}")

    # Normalize: keep IDs and effectiveness as strings
    res["arg_id"] = [str(x) for x in res.get("arg_id", [])]
    res["arg_eff"] = [str(x) for x in res.get("arg_eff", [])]

    return res


@app.post("/analyze", response_model=AnalysisOutput)
async def analyze(body: BaseInput):
    """
    Argument mining for essays/versions (server forces perf_AM=True).
    Returns argument arrays, a natural-language `final_output`, and updated `memory`.
    """
    try:
        res = run_argument_mining_with_mode(body, perf_am=True)
        required = {"arg_id", "arg_text", "arg_type", "arg_eff", "final_output", "memory"}
        missing = required - set(res.keys())
        if missing:
            raise KeyError(f"Missing keys in result: {missing}")
        return AnalysisOutput(**res)
    except Exception as e:
        raise HTTPException(500, str(e))


@app.post("/message", response_model=AnalysisOutput)
async def message(body: BaseInput):
    """
    Chat message handling (server forces perf_AM=False).
    Returns a stable schema where argument arrays are empty; the useful payload is
    `final_output` (assistant reply) plus updated `memory`.
    """
    try:
        res = run_argument_mining_with_mode(body, perf_am=False)
        return AnalysisOutput(
            arg_id=[],
            arg_text=[],
            arg_type=[],
            arg_eff=[],
            final_output=res.get("final_output", ""),
            memory=res.get("memory", body.memory),
        )
    except Exception as e:
        raise HTTPException(500, str(e))