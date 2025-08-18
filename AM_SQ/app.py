from flask import Flask, request, jsonify, render_template
import subprocess
import json
import re

app = Flask(__name__)

# Global state (simulate session)
chat_history = {}
essay_versions = {}
turn = 0
perf_AM = True
memory = "{}"
question = ""
essay = ""

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/start", methods=["POST"])
def start():
    global question, essay, turn, chat_history, essay_versions, perf_AM, memory
    data = request.json
    question = data["question"]
    essay = data["essay"]
    turn = 0
    perf_AM = True
    memory = "{}"
    chat_history = {}
    essay_versions = {}
    return jsonify({"message": "Session started."})

@app.route("/message", methods=["POST"])
def message():
    global turn, perf_AM, memory, essay
    user_message = request.json["message"]

    # Update chat history with user message
    chat_history[str(turn)] = {"role": "user", "content": user_message}
    essay_versions[str(turn)] = essay

    # Serialize data to JSON strings
    chat_history_json = json.dumps(chat_history)
    essay_versions_json = json.dumps(essay_versions)

    # Call launch_main.py with subprocess
    cmd = [
        "python3", "launch_main.py",
        "--question_essay", question,
        "--essay", essay,
        "--chat_history", chat_history_json,
        "--essay_versions", essay_versions_json,
        "--perf_AM", str(perf_AM),
        "--memory", memory
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    output = result.stdout

    # Clean ANSI codes and extract JSON
    clean_output = re.sub(r'\x1B\[[0-9;]*[mK]', '', output)
    json_match = re.search(r"===JSON_OUTPUT_START===\n(.*?)\n===JSON_OUTPUT_END===", clean_output, re.DOTALL)
    
    if not json_match:
        return jsonify({"error": "Failed to extract JSON."}), 500

    json_output = json_match.group(1)
    data = json.loads(json_output)

    final_output = data.get("final_output", "")
    memory = data.get("memory", memory)
    annotated_essay = data.get("annotated_essay", "")

    turn += 1
    chat_history[str(turn)] = {"role": "AI", "content": final_output}
    turn += 1

    return jsonify({
        "response": final_output,
        "annotated_essay": annotated_essay,
        "arg_id": data.get("arg_id", ""),
        "arg_text": data.get("arg_text", ""),
        "arg_type": data.get("arg_type", ""),
        "arg_eff": data.get("arg_eff", "")
    })

if __name__ == "__main__":
    app.run(debug=True)
