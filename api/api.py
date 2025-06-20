from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
import os, subprocess, json

app = FastAPI()

from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
)

class AnalysisInput(BaseModel):
    question_essay: str
    essay: str
    chat_history: Dict[int, List[Dict[str, str]]]
    essay_versions: Dict[int, str]
    perf_AM: bool
    memory: Dict[str, Any]

class AnalysisOutput(BaseModel):
    arg_id: List[str]
    arg_text: List[str]
    arg_type: List[str]
    arg_eff: List[float]
    final_output: str
    memory: Dict[str, Any]

def run_argument_mining(input_data: AnalysisInput, timeout: int = 600) -> Dict[str, Any]:
    payload = json.dumps({
        "question_essay": input_data.question_essay,
        "essay": input_data.essay,
        "chat_history": input_data.chat_history,
        "essay_versions": input_data.essay_versions,
        "perf_AM": input_data.perf_AM,
        "memory": input_data.memory
    })

    # Redirect only stderr to log; keep stdout for Popen stdout
    ssh_cmd = [
        "ssh", "-p", "22023",
        "marta@antarescloud.synology.me",
        "bash -lc \". $HOME/miniconda3/etc/profile.d/conda.sh && "
        "conda activate soc && "
        "export OMP_NUM_THREADS=$(nproc) && "
        "taskset -c 0-$(($(nproc)-1)) "
        "python /mnt/ia_data/AM_SQ/launch_main.py 2>> /mnt/ia_data/api/launch_main.log\""
    ]

    proc = subprocess.Popen(
        ssh_cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,  # JSON + markers will come here
        stderr=subprocess.PIPE,
        text=True,
        env={**os.environ}
    )

    out, err = proc.communicate(payload + "\n", timeout=timeout)
    if proc.returncode != 0:
        raise RuntimeError(f"Remote model error: {err.strip()}")

    # extract JSON between markers
    start_marker = "===JSON_OUTPUT_START==="
    end_marker   = "===JSON_OUTPUT_END==="
    start = out.find(start_marker)
    end   = out.find(end_marker)
    if start == -1 or end == -1:
        raise HTTPException(500, "No JSON output markers found")
    chunk = out[start+len(start_marker):end].strip()

    try:
        result = json.loads(chunk)
    except json.JSONDecodeError as e:
        raise HTTPException(500, f"Invalid JSON payload: {e}")

    # normalize types
    result["arg_id"]  = [str(x)   for x in result["arg_id"]]
    result["arg_eff"] = [float(x) for x in result["arg_eff"]]

    return result

@app.post("/analyze", response_model=AnalysisOutput)
async def analyze(args: AnalysisInput):
    if not args.perf_AM:
        return AnalysisOutput(arg_id=[],arg_text=[],arg_type=[],arg_eff=[],final_output="",memory=args.memory)
    try:
        res = run_argument_mining(args)
        missing = {"arg_id","arg_text","arg_type","arg_eff","final_output","memory"} - set(res.keys())
        if missing:
            raise KeyError(f"Missing keys: {missing}")
        return AnalysisOutput(**res)
    except Exception as e:
        raise HTTPException(500, str(e))