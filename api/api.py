from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
import os, subprocess, json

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

# Define the input data model for analysis
class AnalysisInput(BaseModel):
    question_essay: str                 # The essay prompt or question
    essay: str                         # The essay text to analyze
    chat_history: Dict[int, List[Dict[str, str]]]  # Conversation history
    essay_versions: Dict[int, str]     # Different versions of the essay
    perf_AM: bool                      # Flag to perform argument mining
    memory: Dict[str, Any]             # Memory or context storage

# Define the output data model for analysis
class AnalysisOutput(BaseModel):
    arg_id: List[str]      # List of argument identifiers (as strings)
    arg_text: List[str]    # List of argument texts
    arg_type: List[str]    # List of argument types
    arg_eff: List[float]   # List of argument effectiveness scores
    final_output: str      # Final generated output summary
    memory: Dict[str, Any] # Updated memory/context


def run_argument_mining(input_data: AnalysisInput, timeout: int = 600) -> Dict[str, Any]:
    """
    Executes the local `launch_main.py` script with the provided arguments
    and extracts JSON output between defined markers.
    """
    # Build the command to run the script in the current directory
    cmd = [
        "python3", "launch_main.py",
        "--question_essay", input_data.question_essay,
        "--essay", input_data.essay,
        "--chat_history", json.dumps(input_data.chat_history),
        "--essay_versions", json.dumps(input_data.essay_versions),
        "--perf_AM", str(input_data.perf_AM),
        "--memory", json.dumps(input_data.memory),
    ]

    # Run the process and capture stdout and stderr
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        env={**os.environ},
        timeout=timeout
    )

    # If the script fails, raise an error with stderr details
    if proc.returncode != 0:
        raise RuntimeError(f"Error running launch_main.py: {proc.stderr.strip()}")

    out = proc.stdout

    # Define markers to locate the JSON payload in stdout
    start_marker = "===JSON_OUTPUT_START==="
    end_marker   = "===JSON_OUTPUT_END==="

    # Find marker positions
    start = out.find(start_marker)
    end   = out.find(end_marker)
    if start == -1 or end == -1:
        # If markers are missing, include full stdout for debugging
        raise HTTPException(
            500,
            f"JSON markers not found in output. Full output:\n{out}"
        )

    # Extract the JSON string between the markers
    chunk = out[start + len(start_marker):end].strip()

    # Parse the JSON payload
    try:
        result = json.loads(chunk)
    except json.JSONDecodeError as e:
        # Handle invalid JSON
        raise HTTPException(500, f"Invalid JSON: {e.msg}")

    # Normalize types for arg_id and arg_eff
    result["arg_id"]  = [str(x)   for x in result.get("arg_id", [])]
    result["arg_eff"] = [float(x) for x in result.get("arg_eff", [])]

    return result


@app.post("/analyze", response_model=AnalysisOutput)
async def analyze(args: AnalysisInput):
    """
    FastAPI endpoint to analyze an essay. If perf_AM is False,
    returns empty analysis; otherwise, delegates to run_argument_mining.
    """
    # If argument mining flag is disabled, return empty structures
    if not args.perf_AM:
        return AnalysisOutput(
            arg_id=[],
            arg_text=[],
            arg_type=[],
            arg_eff=[],
            final_output="",
            memory=args.memory
        )

    try:
        # Perform argument mining via subprocess
        res = run_argument_mining(args)

        # Ensure all required keys are present
        required = {"arg_id", "arg_text", "arg_type", "arg_eff", "final_output", "memory"}
        missing = required - set(res.keys())
        if missing:
            raise KeyError(f"Missing keys in result: {missing}")

        # Return validated output
        return AnalysisOutput(**res)
    except Exception as e:
        # On any error, return HTTP 500 with message
        raise HTTPException(500, str(e))