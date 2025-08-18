#!/opt/homebrew/bin/bash

# Initialize variables
essay=""
simu_user_bool=false
declare -A chat_history
declare -A essay_versions
perf_AM=true
memory="{}"


# Function to display chat history
function show_chat_history {
    echo "------ Chat History ------"
    for turn in "${!chat_history[@]}"; do
        echo "Turn $turn:"
        echo "${chat_history[$turn]}"
        echo
    done
}

# Main conversation loop
turn=0
    echo "--------------------------------------------"
    echo " Enter the question you want to answer in your essay:"
    read -r question
    echo "Enter your essay(or 'exit' to quit):"
    read -r essay

    if [[ "$essay" == "exit" ]]; then
        echo "Exiting..."
        break
    fi

while true; do
    if [[ $turn -eq 0 ]]; then
        user_message='help me'
        echo "Initial user message: $user_message"
    else
        if [[ $simu_user_bool == true ]]; then
            user_message=$(python resp_simu.py --final_output "$final_output" --essay "$essay")
            echo "Simulated user: $user_message"
        else
            echo "Enter your message (or 'exit' to quit):"
            read -r user_message
            if [[ "$user_message" == "exit" ]]; then
                echo "Exiting..."
                break
            fi
        fi
    fi

    # Update chat history with user message
    chat_history[$turn]=$(jq -n --arg role "user" --arg content "$user_message" '{role: $role, content: $content}')


    # Serialize chat history to JSON
    chat_history_json="{"
    for k in "${!chat_history[@]}"; do
        chat_history_json+="\"$k\": [${chat_history[$k]}], "
    done
    chat_history_json="${chat_history_json%, }"  # remove trailing comma
    chat_history_json+="}"
    # Save essay version (simulate revisions)
    essay_versions[$turn]="$essay"

    # Serialize essay_versions to JSON
    essay_versions_json="{"
    for k in "${!essay_versions[@]}"; do
        escaped_essay=$(echo "${essay_versions[$k]}" | sed 's/"/\\"/g')
        essay_versions_json+="\"$k\": \"${escaped_essay}\", "
    done
    essay_versions_json="${essay_versions_json%, }"
    essay_versions_json+="}"

    # Run Python script
    python3 launch_main.py \
        --question_essay "$question" \
        --essay "$essay" \
        --chat_history "$chat_history_json" \
        --essay_versions "$essay_versions_json" \
        --perf_AM "$perf_AM" \
        --memory "$memory" > output.txt
    perf_AM=false
    # Post-process the output____________________________________________
    # Remove ANSI escape codes
    sed -r "s/\x1B\[[0-9;]*[mK]//g" output.txt > clean_output.txt

    # Extract the JSON block between the markers
    json_output=$(awk '/===JSON_OUTPUT_START===/{flag=1;next}/===JSON_OUTPUT_END===/{flag=0}flag' clean_output.txt)

    # Save JSON to a temp file
    echo "$json_output" > json_output.json

    # Parse with jq
    arg_id=$(jq -r '.arg_id' <<< "$json_output")
    arg_text=$(jq -r '.arg_text' <<< "$json_output")
    arg_type=$(jq -r '.arg_type' <<< "$json_output")
    arg_eff=$(jq -r '.arg_eff' <<< "$json_output")
    final_output=$(jq -r '.final_output' <<< "$json_output")
    memory=$(jq -r '.memory' <<< "$json_output")
    annotated_essay=$(jq -r '.annotated_essay' <<< "$json_output")

    # Print results
    echo "---------------------------------------------------------------------------"
    echo "performance_AM: $perf_AM"
    echo "arg_id: $arg_id"
    echo "arg_text: $arg_text"
    echo "arg_type: $arg_type"
    echo "arg_eff: $arg_eff"
    echo "annotated_essay: $annotated_essay"
    echo "history: $chat_history_json"
    echo "final_output: $final_output"
    echo "---------------------------------------------------------------------------"

    ((turn++))
    chat_history[$turn]=$(jq -n --arg role "AI" --arg content "$final_output" '{role: $role, content: $content}')
    # Print AI response
    echo "AI: $final_output"

    ((turn++))
done
