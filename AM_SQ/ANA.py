
import ast
import logging
import numpy as np
logging.getLogger('transformers.modeling_utils').setLevel(logging.ERROR)  # Suppress specific warnings
import pandas as pd
import torch
import torch.nn.functional as F
import json    
from sentence_transformers import SentenceTransformer
from OVERALL import *
from UTILS.AM.util_plot_AM import *
from  UTILS.util_data import *
from  UTILS.AM.util_eval_AM import *
from UTILS.AM.util_eval_S import *
from  UTILS.util import *
from  UTILS.util_prompts_llm import *
from UTILS.SQ.util_plot_SQ import * 
from UTILS.util_ana import *

def main(args):
    log = Log(args.run.dir_save+args.name+".log", time_key=True)
    log('RUN TO ANA: '+args.name)
    
    if args.run.id.AM:
        ana_AM(args,log)
    if args.run.id.SQ:
        #ana_SQ(args, log)
        plot_sq(args, log)
    return args

def ana_AM(args,log):
    # if need to aggregate diff runs
    if False:
        args = aggregate_repeted_run(log, args,name_to_agreggate=['20250202132339_qwen2.5_R1_fbC50_S__T_QA_EG0_SEP_TQ_',
                                                                '20250202143554_qwen2.5_R1_fbC50_S__T_QA_EG0_SEP_TQ_'], nb_repet=3)
    # Initialization results variables_______________________________________________________________________________________________________________________
    CM = {}
    DF_REPORT = {}
    mean_arg_count = []
    import pandas as pd
    stats = pd.DataFrame(columns =['name','type','duration','fail'])#+['Useful_rand','Unhelpful_rand','Invalid_rand','not_able_to_evaluate_rand','kind_choice_rand']+COL_TO_MEAN)
    stats[0]=0
    retry_mean = {}
    retry_std = {}
    for task in args.agent.task_id.split('__'):
        retry_mean.setdefault(task, [])
        retry_std.setdefault(task, [])
    if args.agent.segm_given == False:
        retry_mean['S'] = []
        retry_std['S'] = []
    all_results = []
    repetition_means = []
    
    #load true data_______________________________________________________________________________________________________________________
    import pandas as pd
    data_all_essays = pd.read_csv(args.data.dir_proc+f'data{args.run.dataset_kind}.csv')
    df_all_essays = pd.read_csv(args.data.dir_proc+f'df{args.run.dataset_kind}.csv')
            
        
    # I. ANA LOOP OVER THE REPEATED RUNS_______________________________________________________________________________________________________________________
    for idx_repetition in range(0,args.run.nb_repetition):
        print('REPETITION: '+str(idx_repetition))  
        # 0. post processing_______________________________________________________________________________________________________________________
        #Load prediction data, Validate and filter essays Postprocess predicted labels, save
        df, data, df_pred,df_pred_aligned, data_pred = post_process_pred(df_all_essays,data_all_essays,args,log,idx_repetition)

        #compute retry count
        for task in args.agent.task_id.split('__'):
            retry_mean[task].append(np.mean([d[task] for d in [ast.literal_eval(item) for item in data_pred['retry']]])) 
            retry_std[task].append(np.std([d[task] for d in [ast.literal_eval(item) for item in data_pred['retry']]])) 
            
        # 1. ana segmentation______________________________________________________________________________________________
        if args.agent.segm_given == False:
            if 'S' in data_pred['retry']:
                retry_mean['S'].append(np.mean([d['S'] for d in [ast.literal_eval(item) for item in data_pred['retry']]])) 
                retry_std['S'].append(np.std([d['S'] for d in [ast.literal_eval(item) for item in data_pred['retry']]])) 
            else: #TODO: takes from T or other ???
                retry_mean['S'].append(np.mean([d['T'] for d in [ast.literal_eval(item) for item in data_pred['retry']]])) 
                retry_std['S'].append(np.std([d['T'] for d in [ast.literal_eval(item) for item in data_pred['retry']]])) 
            CM, DF_REPORT = confusion_mat_report_BIO(data,data_pred, idx_repetition,CM,DF_REPORT,log)



        # 2. compute cm and report for type and eff_______________________________________________________________
        CM,DF_REPORT = compute_confusion_matrix_and_report(df, df_pred, args, idx_repetition,CM,DF_REPORT,log)
        #CM,DF_REPORT = compute_confusion_matrix_and_report(df, df_pred_aligned, args, idx_repetition,CM,DF_REPORT,log)
        
        # 3. store some stats_____________________________________________________________________________________________
        stats.at[idx_repetition,'type'] = DF_REPORT['type'][f"mat{idx_repetition}"]['f1-score'][-2]
        stats.at[idx_repetition,'name'] = [args.name]
        stats.at[idx_repetition,'duration'] = args.stat.tot_duration[idx_repetition]
        stats.at[idx_repetition,'fail'] = args.stat.failure_count[idx_repetition]
        

    # end for idx_repetition in range(0,args.run.nb_repetition):
    
    
    # II. MEAN AND CV OVER REPET OF CM AND REPORT ################################################################
    # compute mean over run and store stat of segmenation 
    # if args.agent.segm_given == False and args.run.id.overall_ana:
    #     save_res_segm(STAT,mean_arg_count, args)
        
    compute_MEAN_STD_CM_REPORT(args,retry_mean, retry_std,CM,DF_REPORT,log)

    help_save(log,args,stats,'stat', kind='data', paper_bool = False)
    

               
            # # # 3. save the data and df____________________________________________________________________________________
            # # help_save(log,args,df_pred,'_df_'+str(idx_repetition),kind = 'data')    
            # if 'T' in args.agent.task_id :
            #     print(classification_report(df['arg_type'], df_pred_aligned['arg_type']))#[ast.literal_eval('arg_labels_T')]))  
            #     print(classification_report(df_pred_aligned['arg_type'], df_pred['arg_type']))#[ast.literal_eval('arg_labels_T')]))  
            # if 'L' in args.agent.task_id:
            #     print(classification_report(df['arg_type'], df_pred_aligned['arg_link']))#[ast.literal_eval('arg_labels_L')]))   

     








    # if 'P' in args.agent.task_id:
    #     for idx_repetition in range(0,args.run.nb_repetition):

    #         print('REPETITION: '+str(idx_repetition))
    #         # 0. post processing_______________________________________________________________________________________________________________________
    #         # compute some stat and alignement of arg to true ones

    #         # 1. Load predictions dataset______________________________________________________________________________________
    #         data_pred = pd.read_csv(args.run.dir_save+args.name+'_data_'+str(idx_repetition)+'.csv')
    #         # 2. Select the id of essays to kept for the analysis____________________________________________________                #grab the ground truth data corresponding to the essay_id in df_pred and data_pred
    #         df = df_all_essays # TODO generalize
    #         data = data_all_essays#TODO generalize
    #         import editdistance
    #         from rouge_score import rouge_scorer

    #         scorer = rouge_scorer.RougeScorer(['rougeL'], use_stemmer=True)

    #         results = []

    #         def ana_P(original_text,predicted_text,idx_MC):
    #             # Token-level metrics
    #             true_tokens = set(original_text.split())
    #             pred_tokens = set(predicted_text.split())
    #             tp = len(true_tokens & pred_tokens)
    #             precision = tp / len(pred_tokens) if pred_tokens else 0
    #             recall = tp / len(true_tokens) if true_tokens else 0
    #             f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0

    #             # Edit distance
    #             edit_dist = editdistance.eval(original_text, predicted_text)
    #             norm_edit_dist = edit_dist / max(len(original_text), 1)

    #             # ROUGE-L
    #             rouge_score = scorer.score(original_text, predicted_text)['rougeL'].fmeasure

    #             # Your existing comparison (e.g. threshold difference)

    #             # 1. Preprocess the texts: remove <> tags, lowercase, remove punctuation
    #             translator = str.maketrans('', '', string.punctuation)
    #             original = re.sub(r'<.*?>', '', original_text.lower().strip()) 
    #             original = original.translate(translator)
    #             modified = re.sub(r'<.*?>', '', predicted_text.lower().strip())
    #             modified = modified.translate(translator)

    #             # 2. Tokenize into words
    #             original_words = original.split()
    #             modified_words = modified.split()

    #             # 3. Compute missing and added words using word-level comparison
    #             matcher = difflib.SequenceMatcher(None, original_words, modified_words)

    #             missing_count = 0  # Words from 'original' missing in 'modified'
    #             added_count = 0    # Words newly added in 'modified'

    #             for tag, i1, i2, j1, j2 in matcher.get_opcodes():
    #                 if tag == 'replace':
    #                     missing_count += (i2 - i1)
    #                     added_count   += (j2 - j1)
    #                 elif tag == 'delete':
    #                     missing_count += (i2 - i1)
    #                 elif tag == 'insert':
    #                     added_count += (j2 - j1)

    #             # 4. Compute percentage of missing words
    #             missing_percentage = missing_count / len(original_words) if original_words else 0
    #             if missing_percentage > 0.3:
    #                 log(f'{idx_MC} O: {original_text} P: {predicted_text}')
    #                 log(f'Missing count: {missing_count}, Added count: {added_count}, Missing percentage: {missing_percentage}')
    #                 correct = 0
    #             else:
    #                 correct = 1
    #             #from sklearn.metrics import accuracy_score
    #             # accuracy = accuracy_score(y_true, y_pred)
    #             return correct, precision, recall, f1, edit_dist, norm_edit_dist, rouge_score, missing_count, added_count, missing_percentage

    #         for essay_id in data_pred['essay_id'].unique():
    #             mask = (df['essay_id'] == essay_id) & (df['arg_type'] == 'Position') #& (df['para_tag'] == 'intro')
    #             n = len(df.loc[mask])
    #             precision = [0] * n
    #             recall = [0] * n
    #             f1 = [0] * n
    #             edit_dist = [0] * n
    #             norm_edit_dist = [0] * n
    #             rouge_score = [0] * n
    #             missing_count = [0] * n
    #             added_count = [0] * n
    #             missing_percentage = [0] * n
    #             correct_temp = [0] * n
    #             for idx_MC in range(len(df.loc[mask])): #                    augm_kn['position'] = ' '.join(df.loc[mask, 'arg_text'].values[:])
    #                 original_text = df.loc[mask, 'arg_text'].values[idx_MC].strip()
    #                 predicted_text = data_pred.loc[data_pred['essay_id'] == essay_id, 'position'].values[0].strip()
    #                 correct_temp[idx_MC], precision[idx_MC], recall[idx_MC], f1[idx_MC], edit_dist[idx_MC], norm_edit_dist[idx_MC], rouge_score[idx_MC], missing_count[idx_MC], added_count[idx_MC], missing_percentage[idx_MC] = ana_P(original_text, predicted_text,idx_MC)
    #             # Collect results
    #             match_position = 0#np.argmax(missing_percentage) #between the position present in the introduction and the one in the conclusion
    #             results.append({
    #                 'essay_id': essay_id,
    #                 'correct': correct_temp[match_position],
    #                 'precision': precision[match_position],
    #                 'recall': recall[match_position],
    #                 'f1': f1[match_position],
    #                 'edit_distance': edit_dist[match_position],
    #                 'norm_edit_distance': norm_edit_dist[match_position],
    #                 'rougeL': rouge_score[match_position],
    #                 #'accuracy': accuracy,
    #                 'missing_count': missing_count[match_position],
    #                 'added_count': added_count[match_position],
    #                 'missing_pct': missing_percentage[match_position],
    #                 'original_text': df.loc[mask, 'arg_text'].values[match_position].strip(),
    #                 'predicted_text': predicted_text,
    #                 'match_position': match_position,
    #                 'repetition': idx_repetition
    #             })

    #         # Summary log

    #         # Convert to DataFrame for further analysis
    #         df_results = pd.DataFrame(results)
    #         all_results.append(df_results)  
    #         # Compute mean across essays for each metric in this repetition
    #         rep_mean = df_results[['correct', 'precision', 'recall', 'f1', 'edit_distance',
    #                             'norm_edit_distance', 'rougeL', 'missing_count',
    #                             'added_count', 'missing_pct']].mean()
    #         rep_mean['repetition'] = idx_repetition
    #         repetition_means.append(rep_mean)
    #         log(f'Number of essays with correct position: {np.sum(df_results["correct"])}/{len(data_pred["essay_id"].unique())}')
    #         #help_save(log,args,df_results,'stat', kind='data', paper_bool = False)
        
    #         # Concatenate all repetition results
    #         df_all = pd.concat(all_results, ignore_index=True)

    #         # Define the metrics to aggregate
    #         metrics = ['correct', 'precision', 'recall', 'f1', 'edit_distance', 'norm_edit_distance',
    #                 'rougeL', 'missing_count', 'added_count', 'missing_pct','match_position']

    #         # Group by essay_id and compute mean and std
    #         summary_mean = df_all.groupby('essay_id')[metrics].mean().reset_index()
    #         summary_std = df_all.groupby('essay_id')[metrics].std().reset_index()

    #         # Merge both
    #         summary = summary_mean.merge(summary_std, on='essay_id', suffixes=('_mean', '_std'))

    #         #Include original and predicted text from first repetition
    #         first_texts = df_all[df_all['repetition'] == 0][['essay_id', 'original_text', 'predicted_text']]
    #         summary = summary.merge(first_texts, on='essay_id', how='left')

    #         # Save or log final summary
    #         help_save(log, args, summary, 'data_position', kind='data', paper_bool=False)
    #         log('Summary of results saved successfully.')
    #     #end    if 'P' in args.agent.task_id:
    #     df_repetition_means = pd.DataFrame(repetition_means)

    #     # Compute overall mean and standard deviation across repetitions
    #     overall_mean = df_repetition_means.mean(numeric_only=True)
    #     overall_std = df_repetition_means.std(numeric_only=True)
    #     summary_row = {}

    #     for metric in overall_mean.index:
    #         summary_row[f'{metric}_mean'] = overall_mean[metric]
    #         summary_row[f'{metric}_std'] = overall_std[metric]

    #     summary_df = pd.DataFrame([summary_row])  # One row only
    #     summary_df.drop(columns=['repetition_mean'], inplace=True, errors='ignore')  # Drop repetition if exists
    #     summary_df.drop(columns=['repetition_std'], inplace=True, errors='ignore')
    #     # Save or log final summary
    #     help_save(log, args, summary_df, 'stats', kind='data', paper_bool=False)

    # if 'S'  in args.agent.task_id or 'T' in args.agent.task_id or 'Q' in args.agent.task_id:
    #     for idx_repetition in range(0,args.run.nb_repetition):

    #         print('REPETITION: '+str(idx_repetition))
    #         # 0. post processing_______________________________________________________________________________________________________________________
    #         # compute some stat and alignement of arg to true ones

    #         # 1. Load predictions dataset______________________________________________________________________________________
    #         data_pred = pd.read_csv(args.run.dir_save+args.name+'_data_'+str(idx_repetition)+'.csv')
    #         df_pred = pd.read_csv(args.run.dir_save+args.name+'_df_'+str(idx_repetition)+'.csv')
    #         # 2. Select the id of essays to kept for the analysis____________________________________________________                #grab the ground truth data corresponding to the essay_id in df_pred and data_pred
    #         df = df_all_essays # TODO generalize
    #         data = data_all_essays#TODO generalize
    #         import editdistance
    #         from rouge_score import rouge_scorer

    #         scorer = rouge_scorer.RougeScorer(['rougeL'], use_stemmer=True)

    #         results = []

    #         def ana_P(original_text,predicted_text,idx_MC):
    #             # Token-level metrics
    #             true_tokens = set(original_text.split())
    #             pred_tokens = set(predicted_text.split())
    #             tp = len(true_tokens & pred_tokens)
    #             precision = tp / len(pred_tokens) if pred_tokens else 0
    #             recall = tp / len(true_tokens) if true_tokens else 0
    #             f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0

    #             # Edit distance
    #             edit_dist = editdistance.eval(original_text, predicted_text)
    #             norm_edit_dist = edit_dist / max(len(original_text), 1)

    #             # ROUGE-L
    #             rouge_score = scorer.score(original_text, predicted_text)['rougeL'].fmeasure

    #             # Your existing comparison (e.g. threshold difference)

    #             # 1. Preprocess the texts: remove <> tags, lowercase, remove punctuation
    #             translator = str.maketrans('', '', string.punctuation)
    #             original = re.sub(r'<.*?>', '', original_text.lower().strip()) 
    #             original = original.translate(translator)
    #             modified = re.sub(r'<.*?>', '', predicted_text.lower().strip())
    #             modified = modified.translate(translator)

    #             # 2. Tokenize into words
    #             original_words = original.split()
    #             modified_words = modified.split()

    #             # 3. Compute missing and added words using word-level comparison
    #             matcher = difflib.SequenceMatcher(None, original_words, modified_words)

    #             missing_count = 0  # Words from 'original' missing in 'modified'
    #             added_count = 0    # Words newly added in 'modified'

    #             for tag, i1, i2, j1, j2 in matcher.get_opcodes():
    #                 if tag == 'replace':
    #                     missing_count += (i2 - i1)
    #                     added_count   += (j2 - j1)
    #                 elif tag == 'delete':
    #                     missing_count += (i2 - i1)
    #                 elif tag == 'insert':
    #                     added_count += (j2 - j1)

    #             # 4. Compute percentage of missing words
    #             missing_percentage = missing_count / len(original_words) if original_words else 0
    #             if missing_percentage > 0.3:
    #                 log(f'{idx_MC} O: {original_text} P: {predicted_text}')
    #                 log(f'Missing count: {missing_count}, Added count: {added_count}, Missing percentage: {missing_percentage}')
    #                 correct = 0
    #             else:
    #                 correct = 1
    #             #from sklearn.metrics import accuracy_score
    #             # accuracy = accuracy_score(y_true, y_pred)
    #             return correct, precision, recall, f1, edit_dist, norm_edit_dist, rouge_score, missing_count, added_count, missing_percentage

    #         for essay_id in data_pred['essay_id'].unique():
    #             mask = (df['para_tag'] == 'body')
    #             n = len(df.loc[mask])
    #             precision = [0] * n
    #             recall = [0] * n
    #             f1 = [0] * n
    #             edit_dist = [0] * n
    #             norm_edit_dist = [0] * n
    #             rouge_score = [0] * n
    #             missing_count = [0] * n
    #             added_count = [0] * n
    #             missing_percentage = [0] * n
    #             correct_temp = [0] * n
    #             for idx_MC in range(len(df.loc[mask])): #                    augm_kn['position'] = ' '.join(df.loc[mask, 'arg_text'].values[:])
    #                 original_text = df.loc[mask, 'arg_text'].values[idx_MC].strip()
    #                 predicted_text = df_pred.loc[mask, 'arg_text'].values[idx_MC].strip()
    #                 correct_temp[idx_MC], precision[idx_MC], recall[idx_MC], f1[idx_MC], edit_dist[idx_MC], norm_edit_dist[idx_MC], rouge_score[idx_MC], missing_count[idx_MC], added_count[idx_MC], missing_percentage[idx_MC] = ana_P(original_text, predicted_text,idx_MC)
    #             # Collect results
    #             results.append({
    #                 'essay_id': essay_id,
    #                 'correct': correct_temp,
    #                 'precision': precision,
    #                 'recall': recall,
    #                 'f1': f1,
    #                 'edit_distance': edit_dist,
    #                 'norm_edit_distance': norm_edit_dist,
    #                 'rougeL': rouge_score,
    #                 #'accuracy': accuracy,
    #                 'missing_count': missing_count,
    #                 'added_count': added_count,
    #                 'missing_pct': missing_percentage,
    #                 'original_text': df.loc[mask, 'arg_text'].values.strip(),
    #                 'repetition': idx_repetition
    #             })

    #         # Summary log

    #         # Convert to DataFrame for further analysis
    #         df_results = pd.DataFrame(results)
    #         all_results.append(df_results)  
    #         # Compute mean across essays for each metric in this repetition
    #         rep_mean = df_results[['correct', 'precision', 'recall', 'f1', 'edit_distance',
    #                             'norm_edit_distance', 'rougeL', 'missing_count',
    #                             'added_count', 'missing_pct']].mean()
    #         rep_mean['repetition'] = idx_repetition
    #         repetition_means.append(rep_mean)
    #         log(f'Number of essays with correct segm: {np.sum(df_results["correct"])}/{len(data_pred["essay_id"].unique())}')
    #         #help_save(log,args,df_results,'stat', kind='data', paper_bool = False)
        
    #         # Concatenate all repetition results
    #         df_all = pd.concat(all_results, ignore_index=True)

    #         # Define the metrics to aggregate
    #         metrics = ['correct', 'precision', 'recall', 'f1', 'edit_distance', 'norm_edit_distance',
    #                 'rougeL', 'missing_count', 'added_count', 'missing_pct','match_position']

    #         # Group by essay_id and compute mean and std
    #         summary_mean = df_all.groupby('essay_id')[metrics].mean().reset_index()
    #         summary_std = df_all.groupby('essay_id')[metrics].std().reset_index()

    #         # Merge both
    #         summary = summary_mean.merge(summary_std, on='essay_id', suffixes=('_mean', '_std'))

    #         #Include original and predicted text from first repetition
    #         first_texts = df_all[df_all['repetition'] == 0][['essay_id', 'original_text', 'predicted_text']]
    #         summary = summary.merge(first_texts, on='essay_id', how='left')

    #         # Save or log final summary
    #         help_save(log, args, summary, 'data_S', kind='data', paper_bool=False)
    #         log('Summary of results saved successfully.')
    #     #end    if 'P' in args.agent.task_id:
    #     df_repetition_means = pd.DataFrame(repetition_means)

    #     # Compute overall mean and standard deviation across repetitions
    #     overall_mean = df_repetition_means.mean(numeric_only=True)
    #     overall_std = df_repetition_means.std(numeric_only=True)
    #     summary_row = {}

    #     for metric in overall_mean.index:
    #         summary_row[f'{metric}S_mean'] = overall_mean[metric]
    #         summary_row[f'{metric}S_std'] = overall_std[metric]

    #     summary_df = pd.DataFrame([summary_row])  # One row only
    #     summary_df.drop(columns=['repetition_mean'], inplace=True, errors='ignore')  # Drop repetition if exists
    #     summary_df.drop(columns=['repetition_std'], inplace=True, errors='ignore')
    #     # Save or log final summary
    #     help_save(log, args, summary_df, 'stats_S', kind='data', paper_bool=False)    
        
        
    
        
def ana_SQ(args, log):
    def get_eff_label(sentence, reference_embedding):
        winner = None
        # Single sentence encoding and similarity
        with torch.no_grad():
            sentence_embedding = model_eval_simi.encode(sentence, batch_size=32, convert_to_tensor=True)
            sentence_embedding = sentence_embedding.unsqueeze(0)
            # Compute similarities
            sims = F.cosine_similarity(sentence_embedding, reference_embedding, dim=1).cpu().numpy()
            winner = np.argmax(sims)
        if sims[winner] > 0.6: # make sure the similarity of the winning reference sentence is at least 0.6
            label = SQ_data_raw[essay_id]['cqs'][winner]['label']
        else: 
            label = 'not_able_to_evaluate'
            winner = None
        return label, winner, sentence_embedding
        
    def get_simil(sentenceA, sentenceB):
                # Single sentence encoding and similarity
        with torch.no_grad():
            sentence_A_embedding = model_eval_simi.encode(sentenceA, batch_size=32, convert_to_tensor=True)
            sentence_A_embedding = sentence_A_embedding.unsqueeze(0)
            sentence_B_embedding = model_eval_simi.encode(sentenceB, batch_size=32, convert_to_tensor=True)
            sentence_B_embedding = sentence_B_embedding.unsqueeze(0)
            # Compute similarities
            sims = F.cosine_similarity(sentence_A_embedding, sentence_B_embedding, dim=1).cpu().numpy()
        return sims 
 
    # Set up CPU optimization
    torch.set_num_threads(os.cpu_count())
    # Load the model to compute sentence embeddings
    model_eval_simi = SentenceTransformer("stsb-mpnet-base-v2").to(torch.device("cpu"))
    #load ref raw data
    with open(f'./DATA/row/sq/validation.json','r', encoding='utf-8') as file:
        SQ_data_raw = json.load(file) 

    #ini SQ_stats____________________________________________________________________________________________________________________________________
    COL_TO_MEAN = []
    IDS = ['final','rand']
    if 'G'in args.agent.task_id:
        IDS.append('llm')
    if 'H'in args.agent.task_id or 'E'in args.agent.task_id:
        IDS.append('sch')
    for id in IDS:
        COL_TO_MEAN.append(f"duplicated_perf_{id}")
        COL_TO_MEAN.append(f"duplicated_ids_{id}")
        COL_TO_MEAN.append(f"duplicated_simi_{id}")
        COL_TO_MEAN.append(f"useful_reached_{id}")
        
        COL_TO_MEAN.append(f"useful_before_{id}")
        COL_TO_MEAN.append(f"unhelpful_before_{id}")
        COL_TO_MEAN.append(f"invalid_before_{id}")
        COL_TO_MEAN.append(f"not_able_before_{id}")
        COL_TO_MEAN.append(f"nb_cluster_{id}")
        COL_TO_MEAN.append(f"mean_simi_{id}")
        COL_TO_MEAN.append(f"size_average_{id}")
        
    LABELS=['Useful', 'Unhelpful', 'Invalid','not_able_to_evaluate','kind_choice']
    SQ_stats = pd.DataFrame(columns =['name']+LABELS)#+['Useful_rand','Unhelpful_rand','Invalid_rand','not_able_to_evaluate_rand','kind_choice_rand']+COL_TO_MEAN)
    SQ_stats.loc[0] = 0 
    #ana loop over the repeated runs_______________________________________________________________________________________________________________________
    for idx_repetition in range(0,args.run.nb_repetition):
        print('REPETITION: '+str(idx_repetition)+' of '+str(args.run.nb_repetition))
        
        #1. load and initialize data_______________________________________________________________________________________________________________________
        #SQ_data = pd.read_csv(args.data.dir_proc+f'data_test{args.cor_id}.csv')
        SQ_data = pd.read_csv(args.data.dir_proc+f'data{args.run.dataset_kind}.csv')
        SQ_data_pred = pd.read_csv(args.run.dir_save+args.name+'_data_'+str(idx_repetition)+'.csv')
        SQ_df_pred = pd.read_csv(args.run.dir_save+args.name+'_SQ_df_raw_'+str(idx_repetition)+'.csv')
        
        #ini
        SQ_df_pred['match_id'] =  SQ_df_pred['match_text']= SQ_df_pred['essay_text'] = SQ_df_pred['kind_choice'] = SQ_df_pred['Q_eff_rand'] = SQ_df_pred['diff_to_rand'] = None 

        for idx, essay in SQ_data_pred.iterrows(): # for each intervention
            essay_id = essay['essay_id']
            print('Ana of the essay '+ str(idx+1) + '/'+str(len(SQ_data_pred))+' essay_id: '+ str(essay_id))

            # I. for each question/ MATCH ID, MATCH TEXT, SQ, count by question: USEFUL, UNHELPFUL, INVALID, NOT ABLE TO EVALUATE_______________________________________________________________________________________________________________________
            #set ref embedding_______________________________________________________________________________________________________________________
            reference_set = [ref['cq'] for ref in SQ_data_raw[essay_id]['cqs']]
            with torch.no_grad():
                reference_embedding = model_eval_simi.encode(reference_set, batch_size=32, convert_to_tensor=True)
            lines = []
            embedd_questions_list = []
            embedd_questions_list_llm = []
            embedd_questions_list_sch = []
            embedd_questions_list_rand = []
            
            # Get label final choice________________________________________________________________________________________________________________
            for i, line in enumerate(ast.literal_eval(essay["sq"])): 
                id = line['id']
                label, winner,sentence_embedding = get_eff_label(line['cq'], reference_embedding)
                embedd_questions_list.append(sentence_embedding)
                if not label == 'not_able_to_evaluate':
                    SQ_df_pred.loc[(SQ_df_pred['essay_id'] == essay_id) & (SQ_df_pred['Q_id'] == id), 'match_id'] = SQ_data_raw[essay_id]['cqs'][winner]['id']
                    SQ_df_pred.loc[(SQ_df_pred['essay_id'] == essay_id) & (SQ_df_pred['Q_id'] == id), 'match_text'] = SQ_data_raw[essay_id]['cqs'][winner]['cq']
                    line['id_match'] = SQ_data_raw[essay_id]['cqs'][winner]['id']
                line['label'] = label
                lines.append(line)    
                SQ_df_pred.loc[(SQ_df_pred['essay_id'] == essay_id) & (SQ_df_pred['Q_id'] == id), 'Q_eff'] = label
                try:
                    SQ_df_pred.loc[(SQ_df_pred['essay_id'] == essay_id) & (SQ_df_pred['Q_id'] == id),'kind_choice'] = line['kind']
                except:
                    SQ_df_pred.loc[(SQ_df_pred['essay_id'] == essay_id) & (SQ_df_pred['Q_id'] == id),'kind_choice'] = None

            # end for i, line in enumerate(ast.literal_eval(essay["sq"])): 
            
            # Get label random choice________________________________________________________________________________________________________________
            lines_rand = []
            for i, line in enumerate(ast.literal_eval(essay["sq_rand"])): 
                label, winner,sentence_embedding = get_eff_label(line['cq'], reference_embedding)
                SQ_df_pred.loc[(SQ_df_pred['essay_id'] == essay_id) & (SQ_df_pred['Q_id'] == i), 'Q_eff_rand'] = label
                if not label == 'not_able_to_evaluate':
                    line['id_match'] = SQ_data_raw[essay_id]['cqs'][winner]['id']
                line['label'] = label
                lines_rand.append(line)
                embedd_questions_list_rand.append(sentence_embedding)
            # end for i, line in enumerate(ast.literal_eval(essay["sq_rand"])):
                
            #Get label no sch gene________________________________________________________________________________________________________________ 
            lines_llm = []
            if 'G'in args.agent.task_id:
                for i, line in enumerate(ast.literal_eval(essay["sq_llm"])): 
                    line['label'], winner,sentence_embedding= get_eff_label(line['cq'], reference_embedding)
                    if not line['label'] == 'not_able_to_evaluate':
                        line['id_match'] = SQ_data_raw[essay_id]['cqs'][winner]['id']
                    lines_llm.append(line)    
                    embedd_questions_list_llm.append(sentence_embedding)
                    
            #Get label sch gene________________________________________________________________________________________________________________ 
            lines_sch = []
            if 'H'in args.agent.task_id or 'E'in args.agent.task_id:
                for i, line in enumerate(ast.literal_eval(essay["sq_sch"])): 
                    line['label'], winner,sentence_embedding = get_eff_label(line['cq'], reference_embedding)
                    if not line['label'] == 'not_able_to_evaluate':
                        line['id_match'] = SQ_data_raw[essay_id]['cqs'][winner]['id']
                        
                        # data_ft.loc[len(data_ft)] = {
                        #             'essay_id': essay_id,
                        #             'Q_eff': line['label'],
                        #             'id_match': SQ_data_raw[essay_id]['cqs'][winner]['id'],
                        #             'cq': line['cq'],}

                    lines_sch.append(line)  
                    embedd_questions_list_sch.append(sentence_embedding)    

                #end for i, line in enumerate(ast.literal_eval(essay["sq_rand"])): 
            #if same similarity, remove to dataset
            
            
            SQ_data_pred.loc[(SQ_data_pred['essay_id'] == essay_id), 'kind_choice'] = len(SQ_df_pred.loc[(SQ_df_pred['essay_id'] == essay_id) & (SQ_df_pred['kind_choice'] == 'sch')])
            SQ_data_pred.loc[(SQ_data_pred['essay_id'] == essay_id), 'essay_text'] = SQ_data.loc[(SQ_data['essay_id'] == essay_id), 'essay_text'].values[0]
            SQ_data_pred.loc[(SQ_data_pred['essay_id'] == essay_id), 'sq'] = str(lines)
            SQ_data_pred.loc[(SQ_data_pred['essay_id'] == essay_id), 'sq_llm'] = str(lines_llm)
            SQ_data_pred.loc[(SQ_data_pred['essay_id'] == essay_id), 'sq_sch'] = str(lines_sch)
            

            def rm_duplicate(lines):
                seen_ids = set()
                lines_no_duplicate = []
                duplicated_ids = []
                duplicated_perf = []
                simi = []
                for d in lines:
                    if 'id_match' in d and  d['id_match'] not in seen_ids:
                        lines_no_duplicate.append(d)
                        seen_ids.add(d['id_match'])
                    elif 'id_match' in d : # if no that mean this question is not able to evaluate
                            #print(f"Duplicate id: {d['id_match']}")
                            duplicated_ids.append(d['id_match'])
                            duplicated_perf.append(d['label']=='Useful')
                            for d2 in lines:
                                if 'id_match' in d2 and d2['id_match'] == d['id_match']:
                                    #print(f"Duplicate question: {d['cq']} \n {d2['cq']}")
                                    simi.append(get_simil(d['cq'], d2['cq'])[0])
                return lines_no_duplicate, duplicated_ids, simi, duplicated_perf

            # compute similarity
            # grab all the questions with their respective types
                
            for id, line in zip(['final','rand', 'llm', 'sch'], [lines, lines_rand, lines_llm, lines_sch]):
                if len(line) > 0:
                    line_no_duplicate, duplicated_ids, simi,duplicated_perf = rm_duplicate(line)
                    SQ_data_pred.loc[SQ_data_pred['essay_id'] == essay_id, f"duplicated_ids_{id}"] = str(duplicated_ids)
                    SQ_data_pred.loc[SQ_data_pred['essay_id'] == essay_id, f"duplicated_perf_{id}"] = str(sum(duplicated_perf))
                    SQ_data_pred.loc[SQ_data_pred['essay_id'] == essay_id, f"duplicated_simi_{id}"] = str(simi)
                    nb_useful_gene_no_dup = len([line_no_duplicate[i] for i in range(len(line_no_duplicate)) if line_no_duplicate[i]['label'] == 'Useful'])
                    nb_useful_gene = len([line[i] for i in range(len(line)) if line[i]['label'] == 'Useful'])
                    nb_unhelpful_gene = len([line[i] for i in range(len(line)) if line[i]['label'] == 'Unhelpful'])
                    nb_invalid_gene = len([line[i] for i in range(len(line)) if line[i]['label'] == 'Invalid'])
                    nb_not_able_to_evaluate_gene = len([line[i] for i in range(len(line)) if line[i]['label'] == 'not_able_to_evaluate'])
                    
                    #tot_useful = SQ_data.loc[SQ_data['essay_id'] == essay_id, 'nb_useful'].values[0]
                    # if tot_useful > args.agent.nb_questions:  # redefine upper bound if exceeds nb of questions generated
                    #     tot_useful = args.agent.nb_questions
                    SQ_data_pred.loc[SQ_data_pred['essay_id'] == essay_id, f"useful_reached_{id}"] = nb_useful_gene_no_dup# / tot_useful
                    SQ_data_pred.loc[SQ_data_pred['essay_id'] == essay_id, f"useful_before_{id}"] = nb_useful_gene / len(line)
                    SQ_data_pred.loc[SQ_data_pred['essay_id'] == essay_id, f"unhelpful_before_{id}"] = nb_unhelpful_gene / len(line)
                    SQ_data_pred.loc[SQ_data_pred['essay_id'] == essay_id, f"invalid_before_{id}"] = nb_invalid_gene / len(line)
                    SQ_data_pred.loc[SQ_data_pred['essay_id'] == essay_id, f"not_able_before_{id}"] = nb_not_able_to_evaluate_gene / len(line)
                
            #useful 
            SQ_data_pred.loc[SQ_data_pred['essay_id'] == essay_id,'useful'] = len(SQ_df_pred.loc[(SQ_df_pred['essay_id'] == essay_id) & (SQ_df_pred['Q_eff'] == 'Useful')])#/len(ast.literal_eval(essay["sq"]))
            SQ_data_pred.loc[SQ_data_pred['essay_id'] == essay_id,'useful_llm'] =\
            len(SQ_df_pred.loc[(SQ_df_pred['essay_id'] == essay_id) & (SQ_df_pred['Q_eff'] == 'Useful') & (SQ_df_pred['kind_choice']=='llm')])/len(ast.literal_eval(essay["sq"]))

            #unhelpful
            SQ_data_pred.loc[SQ_data_pred['essay_id'] == essay_id,'unhelpful'] = len(SQ_df_pred.loc[(SQ_df_pred['essay_id'] == essay_id) & (SQ_df_pred['Q_eff'] == 'Unhelpful')])#/len(ast.literal_eval(essay["sq"]))
            SQ_data_pred.loc[SQ_data_pred['essay_id'] == essay_id,'unhelpful_llm'] = \
            len(SQ_df_pred.loc[(SQ_df_pred['essay_id'] == essay_id) & (SQ_df_pred['Q_eff'] == 'Unhelpful') & (SQ_df_pred['kind_choice']=='llm')])/len(ast.literal_eval(essay["sq"]))

            #invalid
            SQ_data_pred.loc[SQ_data_pred['essay_id'] == essay_id,'invalid'] = len(SQ_df_pred.loc[(SQ_df_pred['essay_id'] == essay_id) & (SQ_df_pred['Q_eff'] == 'Invalid')])#/len(ast.literal_eval(essay["sq"]))            
            SQ_data_pred.loc[SQ_data_pred['essay_id'] == essay_id,'invalid_llm'] = \
            len(SQ_df_pred.loc[(SQ_df_pred['essay_id'] == essay_id) & (SQ_df_pred['Q_eff'] == 'Invalid') & (SQ_df_pred['kind_choice']=='llm')])/len(ast.literal_eval(essay["sq"]))

            #not able to evaluate
            SQ_data_pred.loc[SQ_data_pred['essay_id'] == essay_id,'no_able'] = len(SQ_df_pred.loc[(SQ_df_pred['essay_id'] == essay_id) & (SQ_df_pred['Q_eff'] == 'not_able_to_evaluate')])#/len(ast.literal_eval(essay["sq"]))
            
            #II COMPUTE SAME MATCH_______________________________________________________________________________________________________________________
            value_counts = SQ_df_pred['match_id'].value_counts()
            repeated_elements = value_counts[value_counts > 1].index                # Get elements that appear more than once
            repeated_count = SQ_df_pred['match_id'].isin(repeated_elements).sum() # Count how many elements belong to repeated groups
            percentage_repeated = (repeated_count / len(SQ_df_pred['match_id'])) 
            SQ_data_pred.loc[SQ_df_pred['essay_id'] == essay_id,'same_match'] = percentage_repeated
            
            #III SIM mean similarity at the level of the intervention_______________________________________________________________________________________________________________________
            #SQ_data_pred.loc[(SQ_data_pred['essay_id'] == essay_id), 'simi'] = np.mean(SQ_df_pred.loc[SQ_df_pred['essay_id'] == essay_id, 'simi'])
            
            # # IV Compute the similarity between questions, number and size of cluster_______________________________________________________________________________________________________________________
            
            # 1. Convert embedd_questions_list to a single tensor for comparison
            embedd_questions_list = []
            for i, line in enumerate(ast.literal_eval(essay["sq_sch"])): 
                with torch.no_grad():
                    sentence_embedding = model_eval_simi.encode(line['cq'], batch_size=32, convert_to_tensor=True)
                    sentence_embedding = sentence_embedding.unsqueeze(0)
                    embedd_questions_list.append(sentence_embedding)
            for i, line in enumerate(ast.literal_eval(essay["sq_llm"])): 
                with torch.no_grad():
                    sentence_embedding = model_eval_simi.encode(line['cq'], batch_size=32, convert_to_tensor=True)
                    sentence_embedding = sentence_embedding.unsqueeze(0)
                    embedd_questions_list.append(sentence_embedding)


            def compute_similarity_matrix_and_clusters(embedd_questions_list, plot_bool =False,similarity_threshold=0.6, min_cluster_size=3):
                from scipy.cluster import hierarchy
                from scipy.spatial.distance import squareform
                embedd_questions_tensor = torch.cat(embedd_questions_list, dim=0)
                n_questions = len(embedd_questions_list)

                # Compute cosine similarity matrix
                similarity_matrix = np.zeros((n_questions, n_questions))
                for i in range(n_questions):
                    for j in range(n_questions):
                        sim = F.cosine_similarity(
                            embedd_questions_tensor[i:i+1],
                            embedd_questions_tensor[j:j+1],
                            dim=1).item()
                        similarity_matrix[i][j] = sim

                # Convert to distance matrix
                distance_matrix = 1 - similarity_matrix
                np.fill_diagonal(distance_matrix, 0)

                # Hierarchical clustering
                condensed_distance = squareform(distance_matrix, checks=False)
                linkage_matrix = hierarchy.linkage(condensed_distance, method='average')

                # Extract clusters using distance threshold (1 - similarity threshold)
                if not np.all(linkage_matrix)>0:
                    return None 
                cluster_ids = hierarchy.fcluster(linkage_matrix, t=(1 - similarity_threshold), criterion='distance')

                # Group question indices by cluster ID
                clusters = {}
                for idx, cluster_id in enumerate(cluster_ids):
                    clusters.setdefault(cluster_id, []).append(idx)

                # Filter clusters with at least min_cluster_size
                filtered_clusters = {cid: idxs for cid, idxs in clusters.items() if len(idxs) >= min_cluster_size}

                # Compute stats for valid clusters
                cluster_stats = []
                for cluster_id, indices in filtered_clusters.items():
                    sims = []
                    for i in range(len(indices)):
                        for j in range(i + 1, len(indices)):
                            sims.append(similarity_matrix[indices[i]][indices[j]])
                    mean_sim = np.mean(sims)
                    cluster_stats.append({
                        'cluster_id': cluster_id,
                        'size': len(indices),
                        'mean_similarity': round(mean_sim, 3),
                        'sentence_ids': indices
                    })
                if plot_bool:
                    # # Create figure with dendrogram and heatmap
                    fig = plt.figure(figsize=(10, 8))

                    # # Add heatmap
                    # ax_heatmap = fig.add_axes([0.3, 0.1, 0.5, 0.7])
                    sns.heatmap(
                        similarity_matrix,
                        annot=True,
                        cmap='YlOrRd',
                        vmin=-1, vmax=1,
                        fmt='.3f',
                        square=True,)
                    #     xticklabels=clustered_labels,
                    #     yticklabels=clustered_labels,
                    # )

                    # Add titles
                    fig.suptitle('Clustered Question Similarity Matrix', y=0.98)
                # plt.show()
                return cluster_stats
            #end def compute_similarity_matrix_and_clusters

            # 1 cluster final __________________________________________________________________________________________________________________________
            try:
                cluster_stats = compute_similarity_matrix_and_clusters(embedd_questions_list)
                # Compute statistics from cluster_stats
                nb_clusters = len(cluster_stats)
                avg_cluster_size = np.mean([c['size'] for c in cluster_stats]) if cluster_stats else 0
                avg_mean_similarity = np.mean([c['mean_similarity'] for c in cluster_stats]) if cluster_stats else 0

                # Store results in the dataframe
                SQ_data_pred.loc[SQ_df_pred['essay_id'] == essay_id, 'nb_cluster_final'] = nb_clusters
                SQ_data_pred.loc[SQ_df_pred['essay_id'] == essay_id, 'size_average_final'] = avg_cluster_size
                SQ_data_pred.loc[SQ_df_pred['essay_id'] == essay_id, 'mean_simi_final'] = avg_mean_similarity
            except:
                SQ_data_pred.loc[SQ_df_pred['essay_id'] == essay_id, 'nb_cluster_final'] = 0
                SQ_data_pred.loc[SQ_df_pred['essay_id'] == essay_id, 'size_average_final'] = 0
                SQ_data_pred.loc[SQ_df_pred['essay_id'] == essay_id, 'mean_simi_final'] = 0
            
            # 2 cluster rand __________________________________________________________________________________________________________________________
            try:
                cluster_stats = compute_similarity_matrix_and_clusters(embedd_questions_list_rand)

                # Compute statistics from cluster_stats
                nb_clusters = len(cluster_stats)
                avg_cluster_size = np.mean([c['size'] for c in cluster_stats]) if cluster_stats else 0
                avg_mean_similarity = np.mean([c['mean_similarity'] for c in cluster_stats]) if cluster_stats else 0

                # Store results in the dataframe
                SQ_data_pred.loc[SQ_df_pred['essay_id'] == essay_id, 'nb_cluster_rand'] = nb_clusters
                SQ_data_pred.loc[SQ_df_pred['essay_id'] == essay_id, 'size_average_rand'] = avg_cluster_size
                SQ_data_pred.loc[SQ_df_pred['essay_id'] == essay_id, 'mean_simi_rand'] = avg_mean_similarity
            except:
                SQ_data_pred.loc[SQ_df_pred['essay_id'] == essay_id, 'nb_cluster_rand'] = 0
                SQ_data_pred.loc[SQ_df_pred['essay_id'] == essay_id, 'size_average_rand'] = 0
                SQ_data_pred.loc[SQ_df_pred['essay_id'] == essay_id, 'mean_simi_rand'] = 0

            # 3 cluster llm __________________________________________________________________________________________________________________________
            if 'llm' in IDS:
                try:
                    cluster_stats = compute_similarity_matrix_and_clusters(embedd_questions_list_llm)

                    # Compute statistics from cluster_stats
                    nb_clusters = len(cluster_stats)
                    avg_cluster_size = np.mean([c['size'] for c in cluster_stats]) if cluster_stats else 0
                    avg_mean_similarity = np.mean([c['mean_similarity'] for c in cluster_stats]) if cluster_stats else 0

                    # Store results in the dataframe
                    SQ_data_pred.loc[SQ_df_pred['essay_id'] == essay_id, 'nb_cluster_llm'] = nb_clusters
                    SQ_data_pred.loc[SQ_df_pred['essay_id'] == essay_id, 'size_average_llm'] = avg_cluster_size
                    SQ_data_pred.loc[SQ_df_pred['essay_id'] == essay_id, 'mean_simi_llm'] = avg_mean_similarity
                except:
                    SQ_data_pred.loc[SQ_df_pred['essay_id'] == essay_id, 'nb_cluster_llm'] = 0
                    SQ_data_pred.loc[SQ_df_pred['essay_id'] == essay_id, 'size_average_llm'] = 0
                    SQ_data_pred.loc[SQ_df_pred['essay_id'] == essay_id, 'mean_simi_llm'] = 0
            # 4 cluster sch __________________________________________________________________________________________________________________________
            if 'sch' in IDS:
                cluster_stats = compute_similarity_matrix_and_clusters(embedd_questions_list_sch)
                try:
                    # Compute statistics from cluster_stats
                    nb_clusters = len(cluster_stats)
                    avg_cluster_size = np.mean([c['size'] for c in cluster_stats]) if cluster_stats else 0
                    avg_mean_similarity = np.mean([c['mean_similarity'] for c in cluster_stats]) if cluster_stats else 0

                    # Store results in the dataframe
                    SQ_data_pred.loc[SQ_df_pred['essay_id'] == essay_id, 'nb_cluster_sch'] = nb_clusters
                    SQ_data_pred.loc[SQ_df_pred['essay_id'] == essay_id, 'size_average_sch'] = avg_cluster_size
                    SQ_data_pred.loc[SQ_df_pred['essay_id'] == essay_id, 'mean_simi_sch'] = avg_mean_similarity
                except:
                    SQ_data_pred.loc[SQ_df_pred['essay_id'] == essay_id, 'nb_cluster_sch'] = 0
                    SQ_data_pred.loc[SQ_df_pred['essay_id'] == essay_id, 'size_average_sch'] = 0
                    SQ_data_pred.loc[SQ_df_pred['essay_id'] == essay_id, 'mean_simi_sch'] = 0
                    
                
    
        #end for idx, essay in new.iterrows():
        # useful_count = []
        # no_useful_count = []
        # for idx_essay, essay_id in enumerate(data_ft['essay_id'].unique()):
        #         useful_count.append(np.sum((data_ft['essay_id'] == essay_id) & (data_ft['Q_eff'] == 'Useful'))) 
        #         no_useful_count.append(np.sum((data_ft['essay_id'] == essay_id) & (data_ft['Q_eff'] == 'Unhelpful'))+
        #                                            np.sum((data_ft['essay_id'] == essay_id) & (data_ft['Q_eff'] == 'Invalid')))

        #V COMPUTE STATS OF THE RUN #########################################################################################################################
        SQ_stats.at[idx_repetition,'name'] = [args.name]
        SQ_stats.at[idx_repetition,'duration'] = args.stat.tot_duration[idx_repetition]
        SQ_stats.at[idx_repetition,'fail'] = args.stat.failure_count[idx_repetition]

        #1. % useful, unhelpful, invalid, not able to evaluate per run_______________________________________________________________________________________________________________________
        counts = SQ_df_pred['Q_eff'].value_counts()
        counts = counts.reindex(LABELS, fill_value=0)
        counts_rand = SQ_df_pred['Q_eff_rand'].value_counts()
        counts_rand = counts_rand.reindex(LABELS, fill_value=0)
        
        for idx_col, col in enumerate(LABELS):
            SQ_stats.at[idx_repetition,f'{col}']= counts[col]/len(SQ_df_pred['Q_eff'])
            SQ_stats.at[idx_repetition,f'{col}_rand'] = counts_rand[col]/len( SQ_df_pred['Q_eff_rand'])
        
        # 2. col to average_______________________________________________________________________________________________________________________
        for col in COL_TO_MEAN:
            try:
                SQ_stats.at[idx_repetition,f'{col}_mean'] = pd.to_numeric(SQ_data_pred[f'{col}'], errors='coerce').mean()
                SQ_stats.at[idx_repetition,f'{col}_std'] = pd.to_numeric(SQ_data_pred[f'{col}'], errors='coerce').std()
            except:
                SQ_stats.at[idx_repetition,f'{col}_mean'] = 0
                SQ_stats.at[idx_repetition,f'{col}_std'] = 0
                
        # 3. stat test_______________________________________________________________________________________________________________________
        # perform McNemar's test
        from statsmodels.stats.contingency_tables import mcnemar
        contingency_table = pd.crosstab(SQ_df_pred['Q_eff'], SQ_df_pred['Q_eff_rand'], 
                                rownames=['Q_eff'], colnames=['Q_eff_rand'])
        print("Contingency Table:")
        print(contingency_table)
        # McNemar's test requires the contingency table format
        result = mcnemar(contingency_table, exact=False)
        print(f"McNemar Statistic: {result.statistic:.4f}")
        print(f"P-value: {result.pvalue:.4f}")
        if result.pvalue < 0.05:
            print("Significant difference in performance (p < 0.05)")
        else:
            print("No significant difference in performance (p >= 0.05)")
        SQ_stats.at[idx_repetition,f'mcnemar_test'] = result.pvalue
                        
        #VI. SAVE THE RESULTS_______________________________________________________________________________________________________________________
        help_save(log,args,SQ_df_pred,'SQ_df_ana_'+str(idx_repetition), kind='data', paper_bool = False)
        help_save(log,args,SQ_data_pred,'SQ_data_ana_'+str(idx_repetition), kind='data', paper_bool = False)
        help_save(log,args,SQ_stats,'SQ_stat', kind='data', paper_bool = False)
    #for idx_repetition in range(0,args.run.nb_repetition):

 ##################################################################################################################################################################################

