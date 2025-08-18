

from langchain_ollama import OllamaLLM
def main(final_output,essay):
    llm = OllamaLLM(model='llama3.1', keep_alive=0)
    result = llm.invoke("You are a student that is writing an essay: "+essay +" Here a question that will help you improve your essay:" + \
                        final_output +"Answer to it shortly:" )
    print(result)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--final_output", type=str, default="")
    parser.add_argument("--essay", type=str, default="")
    args = parser.parse_args()
    main(args.final_output, args.essay)

