import re
import pandas as pd
import json
import ast
from typing import Any, List
from pathlib import Path
from langchain_ollama import OllamaLLM
from openai import OpenAI
from dotenv import load_dotenv

from sentence_transformers import SentenceTransformer
import torch.nn.functional as F
from UTILS.util_prompts_llm import *
from UTILS.AM.util_eval_AM import *
from UTILS.AM.util_eval_S import *
from UTILS.util_llms import *
from UTILS.util_proc_text import clean_string, remove_tags,find_best_match,extract_segments,compute_cos_similarity


def structure_output(whole_text): #get out sq in a dico fct from compet
    cqs_list = whole_text.split('\n')
    final = []
    valid = []
    not_valid = []
    for cq in cqs_list:
        if re.match('.*\?(\")?( )?(\([a-zA-Z0-9\.\'\-,\? ]*\))?([a-zA-Z \.,\"\']*)?(\")?$', cq):
            valid.append(cq)
        else:
            not_valid.append(cq)

    still_not_valid = []
    for text in not_valid:
        new_cqs = re.split("\?\"", text+'end')
        if len(new_cqs) > 1:
            for cq in new_cqs[:-1]:
                valid.append(cq+'?\"')
        else:
            still_not_valid.append(text)

    for i, cq in enumerate(valid):
        occurrence = re.search(r'[A-Z]', cq)
        if occurrence:
            final.append(cq[occurrence.start():])
        else:
            continue

    output = []
    try:
        for i in range(len(final)):
            output.append({'id':i, 'cq':final[i]})
        return output
    except:
        raise ValueError('The output is not in the right format')

def set_llm_models(args, log, idx_repetition):
    
    # Define LLM configurations
    LLMs = {'S':{'model_name': args.agent.model.S,}, 
            'P':{'model_name': args.agent.model.P,},
            'T':{'model_name': args.agent.model.T,}, 
            'Q':{'model_name': args.agent.model.Q,}, 
            'T_Q':{'model_name': args.agent.model.T_Q,}, 
            'L':{'model_name': args.agent.model.L,}, 
            'G':{'model_name': args.agent.model.G,}, 
            'C':{'model_name': args.agent.model.C,},
            'F':{'model_name': args.agent.model.F,}}

    # Initialize all LLMs
    for key, value in LLMs.items():
        if value['model_name'] is None:
            LLMs[key]['model'] = None
            LLMs[key]['kind'] = None
        elif 'gpt' in value['model_name'].lower() or 'mini' in value['model_name'].lower() :
            load_dotenv()
            LLMs[key]['model'] = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            LLMs[key]['kind'] = 'gpt'   
            log(f"{key}: {value['model_name']} set (GPT)")
            
        else:
            LLMs[key]['model']  = OllamaLLM(model=value['model_name'],num_predict= 10000,keep_alive=0, cache=False)#, seed=args.run.seed[idx_repetition], cache = False) 
            LLMs[key]['kind'] = 'ollama'
            log(f"{key}: {value['model_name']}  set (Ollama)")
    #end for key, value in LLMs.items():    
    
    return LLMs


def get_llm_output(llm,prompt,nb_sample = 1, log=None,idx_essay=None, idx_repetition=None,idx_segment=None):
    """
    Retrieve output from a specified large language model (LLM) based on the provided prompt.
    """
    #len(prompt.split())
    llm_output_list = []
    for idx_sample in range(nb_sample):
        llm_output = ''
        count = 0
        while count < 3 and llm_output == '':
            #GPT        
            if llm['kind'] == 'gpt':
                completion = llm['model'].chat.completions.create(
                    model=llm['model_name'],messages=[{ "role": "user","content": prompt}])
                llm_output = completion.choices[0].message.content
            #OLLAMA
            else: 
                llm_output =  llm['model'].invoke(prompt)
                # url = "http://localhost:11434/api/generate"
                # payload = {"model": llm['model_name'], "keep_alive": 0}
                # response = requests.post(url, json=payload, timeout=30)
                # if response.status_code != 200:
                #     raise ValueError(f"Failed to unload {llm['model_name']}: {response.text}")
        # Raise an error if no valid LLM configuration is provided
        if llm_output=='':
            raise ValueError("No valid LLM output.")
        
        # Logging the LLM output for the first essay and repetition_______________________________
        if log and idx_essay == 0 and idx_repetition == 0 and (idx_segment == 0 or idx_segment is None):
            log(f"\n{llm['model_name']} output {str(idx_sample)} ____________________________________________________________________________________________________________________________\n{llm_output}")
        llm_output_list.append(llm_output)
        
    return llm_output_list[0]

    #util extract llm+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
    #+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

    

#+++++++++++++++++++++++++++++++++++++++++++++EXTRACT++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def extract_clean_llm_output(llm_output,clean_bool=True):
    # if llm_output.count('#OUTPUT') >1:  
    #     raise ValueError(f"Multiple #OUTPUT tags found in the output: {llm_output}")    
    # try: 
    #     llm_output = llm_output.split('</think>', 1)[0]
    # except IndexError:
    #     pass
    try:
        llm_output=llm_output.split('#OUTPUT:', 1)[1].strip()
    except:
        llm_output=llm_output.split('#OUTPUT', 1)[1].strip()
    llm_output=llm_output.split('#END', 1)[0].strip()
    
    if clean_bool:
        return clean_string(llm_output, allow_unicode_accents=True, to_lower=False, normalize_ellipsis=True)
    else:
        return llm_output


def extract_text_labels(pip,llm_output, task):
    """  if task = S:  grab the segments between < > and <\> or before < > 
         if task = T or Q: grab the label and segment between < > and <\> or before < > 
         if task = T_Q: grab the label and segment for both T and Q. between < > and <\> or before < > """

    #0 initialisation_______________________________________________________________________________________
    args = pip.args
    missing_percentage = []
    
    #1. extract the segments and labels for T and Q ____________________________________________________________________________________
    # Common regex patterns
    pattern_tagged = re.compile(r"<(?P<label>[A-Za-z]+)>(.*?)</\s*(?P=label)\s*>", re.DOTALL)
    pattern_inline = re.compile(r"(?P<segment>.*?)(?:\s*)<(?P<label>[A-Za-z]+)>", re.DOTALL)

    if task == 'T_Q':
        if args.run.id.double_labels:  # Match <Type, Quality>...</Type>
            pattern_tq = re.compile(r"<\s*([a-zA-Z]+)\s*,\s*([a-zA-Z]+)\s*>(.*?)</\s*\1\s*>", re.DOTALL)
            matches = pattern_tq.findall(llm_output)
            
            pip.arg_T_temp = [m[0] for m in matches]
            pip.arg_Q_temp = [m[1] for m in matches]
            segment_list = [m[2].strip() for m in matches]

    elif task in ('T', 'Q'):
        # if args.run.id.double_labels:
        #     matches = pattern_tagged.findall(llm_output)
        #     setattr(pip, f'arg_{task}_temp', [m[0] for m in matches])
        #     segment_list= [m[1].strip() for m in matches]
        # else:
            matches = pattern_inline.findall(llm_output)
            setattr(pip, f'arg_{task}_temp', [m[1] for m in matches])
            segment_list = [m[0].strip() for m in matches]

    elif task == 'S':
        if args.run.id.double_labels:
            matches = pattern_tagged.findall(llm_output)
            segment_list = [m[1].strip() for m in matches]
        else:
            matches = pattern_inline.findall(llm_output)
            segment_list = [m[0].strip() for m in matches]
    else:
        raise ValueError(f"Invalid output_query '{task}'. Expected one of ['T_Q', 'T', 'Q', 'S'].")

    # 2. Post proc segments______________________________________________________________________________________
    # remove remove leading dash if present
    segment_list= [segment[1:] if segment.startswith('-') else segment for segment in segment_list]

    for sentence in segment_list:
        _, _, missing_percentage_temp = find_best_match(sentence, pip.essay)  #TODO: improve the function
        missing_percentage.append(missing_percentage_temp)
    pip.miss_per[task] = np.mean(missing_percentage)
    
    if pip.args.agent.prompt_config.lvl_para:  # takes only the segments that are at the paragraph level
        nb_labels =  pip.essay_ann.count('<AC>') 
    else:
         nb_labels =  pip.essay_ann.count('<AC>') + pip.essay_ann.count('<Position>') # if segmentation all text will also grab the segment of the position
    if args.agent.segm_given and len(segment_list) != nb_labels:
        raise Exception('Different number of segments: generated: ' +str(len(segment_list))+' true: '+str(nb_labels))
    
    #store segmentation
    pip.arg_S_temp = clean_string(segment_list) 
        
    #3. Post processing labels___________________________________________________________________________________
    if task in ['T', 'Q', 'T_Q']:
        post_proc_labels(pip, task)


def extract_link_to_type(llm_output, essay):
    orginial_output = llm_output
    #1. get labels and segment of the essay____________________________________________________________________________________
    #remove the paragraph tags
    #remove the prompt
    essay_proc = essay.split('</prompt>')[-1]
    tags_to_remove = ['prompt','para-intro','para-body','para-conclusion']
    essay_proc = re.sub(r'<\s*\/?\s*(' + '|'.join(tags_to_remove) + r')\s*[^>]*>', '', essay_proc)
    pattern = re.compile(
        r'<(?P<tag>[a-zA-Z][a-zA-Z0-9]*)\b[^>]*>'   # opening tag, capture tag name
        r'(.*?)'                                     # non-greedy inner text
        r'</(?P=tag)>',                              # closing tag matching same name
        re.DOTALL)
    label_list = []
    segment_list = []
    for m in pattern.finditer(essay):
        label_list.append(m.group(1))
        segment_list.append(m.group(2))        
    
    # Set up CPU optimization
    torch.set_num_threads(os.cpu_count())
    # Load the model to compute sentence embeddings
    model_eval_simi = SentenceTransformer("stsb-mpnet-base-v2").to(torch.device("cpu"))
    with torch.no_grad():
        reference_embedding = model_eval_simi.encode(segment_list, batch_size=32, convert_to_tensor=True)
    # extract the essay: keep the text between #OUTPUT and #END
    try:
        llm_output=llm_output.split('#OUTPUT:', 1)[1].strip()
    except:
        llm_output=llm_output.split('#OUTPUT', 1)[1].strip()
    llm_output=llm_output.split('#END', 1)[0].strip()
    llm_output = ' '.join(llm_output.split())
    ACs_with_link = re.split(r'(?<!<support>)<AC>', llm_output)
    ACs_with_link =ACs_with_link[1:]
    # if len(label_list) != len(ACs_with_link):
    #     raise ValueError(f"lenght between  prediction and true no equal: true:{len(label_list)} !=  predicted: {len(ACs_with_link)}")

    # grab all the links
    AC1_IDX = []
    AC2_IDX = []
    AC2_list = []
    for idx_AC, AC_with_link in enumerate(ACs_with_link):
        # verif it is the correct AC 
        # check the similarity between the predicted and the true essay when performing the segmentation, raise error if lower than a threshold     
        try:
            AC1,AC2 = AC_with_link.split('</AC> <Support>')
        except:
            try:
                AC1,AC2 = AC_with_link.split('</AC><support>')
            except:
                try:
                    AC1,AC2 = AC_with_link.split('</AC> <Attack>')
                except:
                        AC1,AC2 = AC_with_link.split('</AC><Attack>')
            #AC1,AC2 = AC_with_link.split('<attack>')
        AC1 = AC1.replace('</AC>','').replace('<AC>','')
        AC2 = AC2.replace('</AC>','').replace('<AC>','')
        #find to which segment the claim belongs
        with torch.no_grad():
            sentence_embedding1 = model_eval_simi.encode(AC1, batch_size=32, convert_to_tensor=True)
            sentence_embedding1 = sentence_embedding1.unsqueeze(0)
            # Compute similarities
            sims1 = F.cosine_similarity(sentence_embedding1, reference_embedding, dim=1).cpu().numpy()
            AC1_idx = np.argmax(sims1)
            
            sentence_embedding2 = model_eval_simi.encode(AC2, batch_size=32, convert_to_tensor=True)
            sentence_embedding2 = sentence_embedding2.unsqueeze(0)
            # Compute similarities
            sims2 = F.cosine_similarity(sentence_embedding2, reference_embedding, dim=1).cpu().numpy()
            AC2_idx = np.argmax(sims2)
            
        if sims1[AC1_idx] < 0.6:# make sure the similarity of the winning reference sentence is at least 0.6
            raise ValueError(f"Predicted AC contains only few of the words in the true AC (similarity score: {sims1[AC1_idx]})")
        if sims2[AC2_idx] < 0.6:# make sure the similarity of the winning reference sentence is at least 0.6
            raise ValueError(f"Predicted AC contains only few of the words in the true AC (similarity score: {sims2[AC2_idx]})")
        
        AC1_IDX.append(AC1_idx)
        AC2_IDX.append(AC2_idx)
        
        AC2_list.append(AC2)
        
    pred_list = label_list.copy()
    # detect the claims
    for idx_AC in range(len(AC1_IDX)):    
        if label_list[AC2_IDX[idx_AC]] == 'Position':
            pred_list[AC1_IDX[idx_AC]] = 'Claim'
    # All the remaining are premises
    for idx in range(len(pred_list)):
        pred_list[idx] = 'Premise' if pred_list[idx] == 'AC' else pred_list[idx]
        
    return pred_list, AC2_list
    
def extract_dico(pip,llm_output, task):
    """
    Extracts the list under `target_label` from a block of text that contains JSON.
    
    This function:
     - Finds the first JSON object in the text.
     - Quotes any unquoted list items (e.g. [foo, bar] → ["foo","bar"]).
     - Strips surrounding angle-brackets from the extracted list, if present.
     - Falls back to a simpler literal-eval strategy if JSON parsing fails.

    Args:
        llm_output:  A string which contains (somewhere) a JSON object.
        target_label: The key whose list value we want to extract.

    Returns:
        The Python list corresponding to that key. Raises KeyError if not found.
    """
    # 1) Extract the JSON object
    json_obj = None
    try:
        match = re.search(r"\{.*?\}", llm_output, re.DOTALL)
        if not match:
            raise ValueError("No JSON object found in input")
        raw = match.group(0)

        # 2) Ensure list items are quoted (only inside arrays)
        #    e.g. [foo, bar] -> ["foo", "bar"]
        #    Look for barewords between [ or , and , or ].
        def quote_items(m):
            return f'{m.group(1)}"{m.group(2)}"{m.group(3)}'
        item_pattern = re.compile(r'([\[,]\s*)([A-Za-z0-9_]+)(\s*[\],])')
        # Apply repeatedly until no unquoted words remain
        prev = None
        while raw != prev:
            prev = raw
            raw = item_pattern.sub(quote_items, raw)

        # 3) Remove stray backslashes
        raw = raw.replace("\\", "")

        json_obj = json.loads(raw)
        
    except (ValueError, json.JSONDecodeError):
        # Fallback: pull out the first [...] and ast.literal_eval it
        try:
            between = re.search(r"\[.*?\]", llm_output, re.DOTALL).group(0)
            json_obj = {task: ast.literal_eval(between)}
        except Exception as e:
            raise RuntimeError(f"Could not parse JSON or list fallback: {e!r}")

    # 4) Pull out the list and strip angle-brackets if present
    segement_target = json_obj[task]
    
    if isinstance(segement_target, str):
        # e.g. "<item1,item2,...>"
        segement_target = segement_target.strip("<>")
        segement_target = [s.strip() for s in segement_target.split(",") if s.strip()]
    elif isinstance(segement_target, list):
        # sometimes items come in as "<foo>" etc.
        segement_target = [item.strip("<>") if isinstance(item, str) else item
                for item in segement_target]
    else:
        raise TypeError(f"Expected list or string under '{task}', got {type(segement_target)}")

    setattr(pip, f'arg_{task}',segement_target)
    post_proc_labels(pip, task)

def extract_gene_sq(args,llm_output):
    llm_output=llm_output.replace('#CRITICAL QUESTIONS:','')
    llm_output=llm_output.split('</think>', 1)[-1].strip()
    pred_list = structure_output(llm_output)
    if len(pred_list) !=  args.agent.nb_questions:
        print(f"Invalid number of critical questions: {len(pred_list)} instead of {args.agent.nb_questions}")
        #raise ValueError(f"Invalid number of critical questions: {len(pred_list)} instead of {args.nb_questions}")
    return pred_list

def extract_choice_sq(args,sq_list_llm,sq_list_sch,llm_output,pred_list):
    llm_output=llm_output.split('</think>', 1)[-1].strip()
    llm_output=llm_output.split('#CRITICAL QUESTIONS:', 1)[-1].strip()
    pred_list = structure_output(llm_output)
    
    #check validity output____________________________________________________________________________________
    # are the critical questions in the list of possible questions
    for idx_question in range(len(pred_list)):
        pred_list[idx_question]['kind'] = ''
        idx_true_question = 0
        missing_percentage = 1
        stopping_criterion_llm = -1
        stopping_criterion_sch = -1
        if 'G' in args.agent.task_id:
            stopping_criterion_llm = len(sq_list_llm)
        if 'H' in args.agent.task_id or 'E' in args.agent.task_id:
            stopping_criterion_sch = len(sq_list_sch)
        #for no sch generation     
        while missing_percentage > 0.1 and idx_true_question <stopping_criterion_llm:# and idx_true_question <=len(sq_list_sch) :
            import string
            from UTILS.AM.util_eval_S import count_diff_orginal_vs_predicted 
            from UTILS.AM.util_eval_S import align_text 
                    
            original = re.sub(r'<.*?>', ' ', pred_list[idx_question]['cq'].lower())
            modified = re.sub(r'<.*?>', ' ', sq_list_llm[idx_true_question].lower())
            translator = str.maketrans('', '', string.punctuation)
            original = original.translate(translator)
            modified = modified.translate(translator)
            miss, add, _= count_diff_orginal_vs_predicted(original.split(), modified.split())
            replace_original, replace_modified, del_from_original,\
                add_in_modified ,miss,add = align_text(original.split(),  modified.split())
            missing_percentage = miss/len(original.split())
            if missing_percentage < 0.1:
                pred_list[idx_question]['kind'] = 'llm'
                break
            #print(missing_percentage)
            idx_true_question += 1
        idx_true_question = 0
        missing_percentage = 1
        
        #for sch generation
        while missing_percentage > 0.1 and idx_true_question <stopping_criterion_sch:# and idx_true_question <=len(sq_list_sch) :

            original = re.sub(r'<.*?>', ' ', pred_list[idx_question]['cq'].lower())
            modified = re.sub(r'<.*?>', ' ', sq_list_sch[idx_true_question].lower())
            translator = str.maketrans('', '', string.punctuation)
            original = original.translate(translator)
            modified = modified.translate(translator)
            miss, add= count_diff_orginal_vs_predicted(original.split(), modified.split())
            replace_original, replace_modified, del_from_original,\
                add_in_modified ,miss,add = align_text(original.split(),  modified.split())
            missing_percentage = miss/len(original.split())
            if missing_percentage < 0.1:
                pred_list[idx_question]['kind'] = 'sch'
                break
            #print(missing_percentage)
            idx_true_question += 1
        
    if idx_true_question>stopping_criterion_llm and idx_true_question>stopping_criterion_sch :
        raise ValueError(f"Invalid critical question: '{pred_list[idx_question]['cq']}' not in genrated questions")
    # else:
    #     print(f" {miss} words missing, {add} words added")
            
    if len(pred_list) !=  3: #at the end we want to select 3 questions
        #print(f"Invalid number of critical questions: {len(pred_list)} instead of {args.nb_questions}")
        raise ValueError(f"Invalid number of critical questions: {len(pred_list)} instead of 3")
    #_____________________________________________________________________________________________________
        
    return pred_list, missing_percentage, add, miss


#++++++++++++++++++++++++++++++++++++++++++++ POST PROC+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def post_proc_labels(pip, task):
    args = pip.args
    #tags_to_remove = ['prompt','para-intro','para-body','para-conclusion']

    nb_labels = len(pip.arg_S_temp) if pip.arg_S_temp is not None else 0
        
    labels_list = get_target_labels(args.agent.task_id, args.agent.labels_dict)
    
    #type------------------------------------------------------------------------------
    if 'T' in task: # T or T_Q
        type_list = [str(x).lower().title() for x in pip.arg_T_temp]
        labels_list_type = labels_list[0] if type(labels_list[0]) == list else labels_list
        
        # grab the labels that are not in the list of true labels
        if any(item not in labels_list_type for item in type_list):
            # raise error if the predicted labels are not in the list of true labels
            pip.arg_T_temp = None
            raise ValueError(f"Predicted labels {type_list} are not in the list of true labels {labels_list_type}.")
            
        if  nb_labels != 0 and len(type_list) != nb_labels:
            pip.arg_T_temp =[ None]*nb_labels
            raise Exception('Different number of labels: generated: ' +str(len(type_list))+' true: '+str(nb_labels))

    # Q------------------------------------------------------------------------------
    if  'Q' in task:
        eff_list = [str(x).lower().title() for x in pip.arg_Q_temp]
        labels_list_eff = labels_list[-1] if type(labels_list[0]) == list else labels_list
        
        # grab the labels that are not in the list of true labels
        if any(item not in labels_list_eff for item in eff_list):
            # raise error if the predicted labels are not in the list of true labels
            pip.arg_Q_temp = None
            raise ValueError(f"Predicted labels {eff_list} are not in the list of true labels {labels_list_eff}.")

        if  nb_labels != 0 and len(eff_list) != nb_labels:
            pip.arg_Q_temp =[None]*nb_labels
            raise Exception('Different number of labels: generated: ' +str(len(eff_list))+' true: '+str(nb_labels))



#+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def output_error_handling(pip, e, retry_count,llm_output,prompt,task):
    log = pip.log
    args = pip.args
    essay_id = pip.essay_id
    retry_count += 1  # Increment retry counter
    log.error_log(f'Error in essay {str(essay_id)}, retry {retry_count}/{args.agent.max_retries}. Error: {e}',llm_output,args.run.id.show)
    
    if retry_count < args.agent.max_retries:
        llm_output = get_llm_output(llm = pip.LLMs[task], prompt=prompt,nb_sample = pip.args.agent.nb_sample,log=log,idx_essay =0,idx_repetition = 0) #will display the prompt
        return llm_output, retry_count
    
    else: # if don't succeed after max_retries ignore this inference
        log.error_log(f"\033[31m Not able to perform the task on this argument (essay {str(essay_id)}) after \033[0m"+str(retry_count)+"\033[31m retries \033[0m",'',args.run.id.show)
        log_err  = pd.DataFrame({'name': args.name ,'essay_id': essay_id, 'error': [str(e)],'prompt': prompt, 'llm_output': llm_output,'llm': [pip.LLMs[task]]} )
        log_err.to_csv('log_err.csv',mode='a',header=not Path('log_err.csv').exists(),index=False)
        log("saved error in log_err.csv")

        return None, retry_count

def extract_llm_prediction(pip,llm_output, prompt,type_extraction, task):
    retry_count = 0
    success = False  # Flag to track if inference is successful 
    
    while retry_count < pip.args.agent.max_retries and not success:
        try:
            if pip.LLMs[task]['model_name'] == 'qwen3':
                llm_output = llm_output.split('</think>')[1]
            #1. get the relevant part from the llm output______________________________________________________________________________
            if type_extraction == 'text_alone': # P G F
                llm_output_cleaned = extract_clean_llm_output(llm_output)
                llm_output = remove_tags(llm_output,'all', back_slash_bool=True, replacement='')
                setattr(pip, f'arg_{task}_temp', llm_output_cleaned)
                
            elif type_extraction == 'text_labels': #extract the essay from the llm_output S T  Q
                llm_output_cleaned = extract_clean_llm_output(llm_output)
                # the output is the essay with labels annotation
                extract_text_labels(pip,llm_output_cleaned,task) 
                
            elif type_extraction == 'dic': 
                #extract the output as a dictionary T_Q
                llm_output_cleaned = extract_clean_llm_output(llm_output,clean_bool=False)
                # assign the output to the pipeline object
                try:
                    setattr(pip, f'arg_{task}_temp', ast.literal_eval(llm_output_cleaned) )
                except:
                    setattr(pip, f'arg_{task}_temp', [item.strip() for item in llm_output_cleaned.strip("[]").split(",")])
                # post process the labels verif labels are correct
                post_proc_labels(pip, task)
                
                #extract_dico(pip,llm_output, task)
            elif type_extraction == 'claim':
                llm_output_cleaned = extract_clean_llm_output(llm_output)
                llm_output = remove_tags(llm_output,'all', back_slash_bool=True, replacement='')
                winner, sims= compute_cos_similarity(pip.model_eval_simi,pip.arg_S_temp,llm_output)
                if sims[winner] > 0.9:
                    pip.arg_T_temp = ['Premise'] * len(pip.arg_S_temp)  # Initialize all as Premise
                    pip.arg_T_temp[winner] = 'Claim'  # Set the winning segment as 
                    # print(f"{llm_output}")
                    # print(f"{pip.arg_S_temp[winner]}")
                else: 
                    raise ValueError(f"Predicted AC contains only few of the words in the true AC (similarity score: {sims[winner]})")
                post_proc_labels(pip, task)
                
            elif type_extraction == 'link': #extract the output as a dictionary L
                type_list,rela_list = extract_link_to_type(llm_output, pip.essay)
                
            elif type_extraction == 'sq': 
                crit_quest = extract_gene_sq(pip.args,llm_output)
            elif type_extraction == 'sq_choice':  #C
                crit_quest, missing_percentage,add,miss = extract_choice_sq(pip.args,llm_output)
            else: 
                raise ValueError("Invalid type_extraction.")
            #end if type_extraction == 'essay':

            success = True
            
            
        except Exception as e:# if error in the output, retry
            llm_output, retry_count = output_error_handling(pip, e,retry_count,llm_output,prompt,task)
        #end try except
        pip.retry[task] = retry_count  # Update the retry count for the task
    #end while retry_count < args.agent.max_retries and not success:
    pip.llm_output = llm_output  # Store the final LLM output in the pipeline object