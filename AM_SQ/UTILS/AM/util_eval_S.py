import re
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import difflib
import string
import textwrap
from collections import Counter
from UTILS.util import *
from UTILS.util_data import *
from UTILS.AM.util_plot_AM import *
from UTILS.util_proc_text import smart_tokenize, clean_string, compute_cos_similarity
import pandas as pd
import numpy as np
import re
from typing import List, Tuple
from collections import Counter
from sklearn.metrics import confusion_matrix, classification_report
from sentence_transformers import SentenceTransformer



def compute_overlap(tokens_true: set, tokens_pred: set) -> Tuple[float, float]:
    tokens_true = set(tokens_true)
    tokens_pred = set(tokens_pred)
    """Computes token-based overlap ratios for true and predicted sets."""
    if not tokens_true or not tokens_pred:
        return 0.0, 0.0
    overlap = len(tokens_true & tokens_pred)
    return overlap / len(tokens_true), overlap / len(tokens_pred)

def align_arguments_overlap(
    essay_true: pd.DataFrame,
    essay_pred: pd.DataFrame,
    df_err: pd.DataFrame,
    essay_id: int,
    data_all_essays: pd.DataFrame,
    log,
    show_bool: bool = False,
    overlap_threshold: float = 0.5,
    model_eval_simi: SentenceTransformer = None
) -> Tuple[List[int], List[int], pd.DataFrame, List[Tuple[float, float]], pd.DataFrame]:
    """
    Aligns predicted arguments to ground truth arguments by computing token overlap.
    """

    # Extract true and predicted texts
    true_texts = essay_true['arg_text'].tolist()
    true_extended = essay_true.get('arg_text_extended', pd.Series([''] * len(true_texts))).tolist()
    pred_texts = essay_pred['arg_text'].tolist()

    # winner, sims= compute_cos_similarity(model_eval_simi,true_extended,essay_pred)
    # if sims[winner] > 0.9:
    #     pip.arg_T_temp = ['Premise'] * len(pip.arg_S_temp)  # Initialize all as Premise
    #     pip.arg_T_temp[winner] = 'Claim'  # Set the winning segment as 
    #     # print(f"{llm_output}")
    #     # print(f"{pip.arg_S_temp[winner]}")
    # else: 
    #     raise ValueError(f"Predicted AC contains only few of the words in the true AC (similarity score: {sims[winner]})")
    # Precompute token sets
    true_tokens = [smart_tokenize(t) for t in true_texts]
    extended_tokens = [smart_tokenize(t) for t in true_extended]
    pred_tokens = [smart_tokenize(t) for t in pred_texts]

    # Init results
    num_preds = len(pred_texts)
    args_id_pred_list = [-1] * num_preds
    overlaps = [(-1, -1)] * num_preds
    missing_args = []
    essay_pred_aligned = pd.DataFrame()
    
    sims = [0.0] * len(pred_texts)
    args_id_pred_list_cos = [None]*len(true_texts)
    
    for idx_pred_arg in range(len(pred_texts)):
        winner, sim= compute_cos_similarity(model_eval_simi,true_extended,pred_texts[idx_pred_arg])
        if sim[winner] > sims[winner]:
            sims[winner] = sim[winner]
            args_id_pred_list_cos[winner]=idx_pred_arg  # Assign the winning segment's index
            
            
    for true_id, (tok_true, tok_ext) in enumerate(zip(true_tokens, extended_tokens)):
        # Compute overlaps for current true argument with all predictions
        overlaps_true = [compute_overlap(tok_true, tok_pred) for tok_pred in pred_tokens]
        overlaps_ext = [compute_overlap(tok_ext, tok_pred) for tok_pred in pred_tokens]

        # Find best match based on highest true-side overlap
        best_idx_true = int(np.argmax([ov[0] for ov in overlaps_true]))
        best_idx_ext = int(np.argmax([ov[0] for ov in overlaps_ext]))

        # Choose better of the two
        if overlaps_ext[best_idx_ext][0] > overlaps_true[best_idx_true][0]:
            best_idx = best_idx_ext
            best_ov = overlaps_ext[best_idx_ext]
        else:
            best_idx = best_idx_true
            best_ov = overlaps_true[best_idx_true]

        # Check overlap against threshold
        if best_ov[0] < overlap_threshold or best_ov[1] < overlap_threshold:
            missing_args.append(true_id)

            log.error_log(
                f"No match for true argument {true_id} in essay {essay_id}. Overlap = {best_ov}",
                content='',
                show_bool=show_bool
            )

            df_err = pd.concat([df_err, pd.DataFrame([{
                'essay_id': essay_id,
                'text': data_all_essays.loc[data_all_essays['essay_id'] == essay_id, 'essay_text'].values[0],
                'arg_text_true': true_texts[true_id],
                'arg_text_true_extended': true_extended[true_id],
                'arg_text_pred': pred_texts[best_idx],
                'arg_id_true': true_id,
                'arg_id_pred': best_idx,
                'overlap_ratio': overlaps_true[best_idx],
                'overlap_ratio_extended': overlaps_ext[best_idx],
                'cosine_similarity': sims[best_idx]
            }])], ignore_index=True)

            row = {
                **{col: np.nan for col in essay_pred.columns},
                'arg_id': true_id,
                'arg_type': 'echec',
                'arg_eff': 'echec',
                'overlap': [overlaps_true[best_idx]],
                'overlap_extended': [overlaps_ext[best_idx]],
                'essay_id': essay_id
            }
            essay_pred_aligned = pd.concat([essay_pred_aligned, pd.DataFrame([row])], ignore_index=True)
        else:
            args_id_pred_list[best_idx] = true_id
            overlaps[best_idx] = best_ov

            row = essay_pred.iloc[[best_idx]].copy()
            row['arg_id'] = true_id
            row['overlap'] = [overlaps_true[best_idx]]
            row['overlap_extended'] = [overlaps_ext[best_idx]]
            essay_pred_aligned = pd.concat([essay_pred_aligned, row], ignore_index=True)

    return args_id_pred_list, missing_args, df_err, overlaps, essay_pred_aligned

def align_with_cos_simu(
    essay_true: pd.DataFrame,
    essay_pred: pd.DataFrame,
    df_err: pd.DataFrame,
    essay_id: int,
    data_all_essays: pd.DataFrame,
    log,
    show_bool: bool = False,
    overlap_threshold: float = 0.5,
    model_eval_simi: SentenceTransformer = None
) -> Tuple[List[int], List[int], pd.DataFrame, List[Tuple[float, float]], pd.DataFrame]:
    """
    Aligns predicted arguments to ground truth arguments by computing token overlap.
    """
    # Extract true and predicted texts
    true_texts = essay_true['arg_text'].tolist()
    true_extended = essay_true.get('arg_text_extended', pd.Series([''] * len(true_texts))).tolist()
    pred_texts = essay_pred['arg_text'].tolist()
    sims = [0.0] * len(pred_texts)
    args_id_pred_list = [None]*len(true_texts)
    essay_pred_aligned = pd.DataFrame()    
    missing_args = []
    
    for idx_pred_arg in range(len(pred_texts)):
        winner, sim= compute_cos_similarity(model_eval_simi,true_extended,pred_texts[idx_pred_arg])
        if sim[winner] > sims[winner]:
            sims[winner] = sim[winner]
            args_id_pred_list[winner]=idx_pred_arg  # Assign the winning segment's index
            
    for id_sim in range(len(sims)):
        if sims[id_sim] < 0.8:
            missing_args.append(id_sim)

            log.error_log(
                f"No match for true argument {id_sim} in essay {essay_id}. Overlap = {sims[id_sim]}",
                content='',
                show_bool=show_bool)

            row = {
                **{col: np.nan for col in essay_pred.columns},
                'arg_id': id_sim,
                'arg_type': 'echec',
                'arg_eff': 'echec',
                'overlap': sims[id_sim],
                'overlap_extended': sims[id_sim],
                'essay_id': essay_id
            }
            try:
                row['arg_text']= true_texts[id_sim]
            except IndexError:
                row['arg_text'] = np.nan
            essay_pred_aligned = pd.concat([essay_pred_aligned, pd.DataFrame([row])], ignore_index=True)
        else:

            row = essay_pred.iloc[id_sim].copy()
            row['arg_id'] = id_sim
            row['overlap'] = sims[id_sim]
            row['overlap_extended'] = sims[id_sim]
            essay_pred_aligned = pd.concat([essay_pred_aligned, row], ignore_index=True)
        #end if sims[id_sim] < 0.8:
            
        #populate err
        df_err = pd.concat([df_err, pd.DataFrame([{
                'essay_id': essay_id,
                'text': data_all_essays.loc[data_all_essays['essay_id'] == essay_id, 'essay_text'].values[0],
                'arg_text_pred': pred_texts[id_sim],
                'arg_id_pred': id_sim,
                'overlap_ratio': sims[id_sim],
                'overlap_ratio_extended':  sims[id_sim],
                'cosine_similarity': sims[id_sim]
            }])], ignore_index=True)
        try:
            df_err['arg_id_true'] = args_id_pred_list[id_sim]
            df_err['arg_text_true'] = true_texts[id_sim]
            df_err['arg_text_true_extended'] = true_extended[id_sim]
        except IndexError:
            df_err['arg_text_true'] = np.nan
            df_err['arg_text_true_extended'] = np.nan
        
    return args_id_pred_list, missing_args, df_err, sims, essay_pred_aligned

def align_arguments(
    df: pd.DataFrame,
    df_pred: pd.DataFrame,
    data_all_essays: pd.DataFrame,
    log,
    args,
    data_pred: pd.DataFrame,
    idx_repetition: int
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Aligns predicted arguments with ground truth for all essays.
    Returns aligned predictions and data_pred with argument-level metrics.
    """

    # Set up CPU optimization
    torch.set_num_threads(os.cpu_count())
    # Load the model to compute sentence embeddings
    model_eval_simi = SentenceTransformer("stsb-mpnet-base-v2").to(torch.device("cpu")) 

    # Init logs and metrics
    df_err = pd.DataFrame(columns=[
        'essay_id', 'text', 'arg_text_true','arg_text_true_extended', 'arg_text_pred',
        'arg_id_true', 'arg_id_pred', 'overlap_ratio', 'overlap_ratio_extended','cosine_similarity'
    ])

    # Containers for per-essay statistics
    df_pred_aligned = pd.DataFrame()
    all_missing_args = []
    all_args_ids = []
    all_args_added = []
    all_overlaps = []
    all_repeated = []
    all_cos_simi = []

    for essay_id in df_pred['essay_id'].unique():
        # Subset data
        essay_true = df[df['essay_id'] == essay_id]
        essay_pred = df_pred[df_pred['essay_id'] == essay_id].copy()

        # Align
        args_id_pred, missing_args, df_err, overlaps, essay_aligned = align_arguments_overlap(
            essay_true, essay_pred, df_err, essay_id, data_all_essays, log,
            show_bool=args.run.id.show, overlap_threshold=0.5, model_eval_simi=model_eval_simi 
        )
        args_id_pred_1, missing_args_1, df_err_1, overlaps_1, essay_aligned_1 = align_with_cos_simu(
            essay_true, essay_pred, df_err, essay_id, data_all_essays, log,
            show_bool=args.run.id.show, overlap_threshold=0.5, model_eval_simi=model_eval_simi 
        )
        # Save aligned results
        df_pred.loc[df_pred['essay_id'] == essay_id, 'arg_id'] = args_id_pred
        df_pred_aligned = pd.concat([df_pred_aligned, essay_aligned], ignore_index=True)

        # Record stats
        args_pred_list = essay_pred['arg_text'].tolist()
        all_missing_args.append(missing_args)
        all_args_ids.append(args_id_pred)
        all_args_added.append([args_pred_list[i] for i, a_id in enumerate(args_id_pred) if a_id == -1])
        all_overlaps.append(overlaps)
        all_cos_simi.append(overlaps_1)
        all_repeated.append(sum(1 for count in Counter(args_id_pred).values() if count > 1))

    # Save mismatch errors
    help_save(log, args, df_err, f'err_{idx_repetition}', kind='data')

    # Store metrics in data_pred
    try:
        data_pred['arg_nb_added'] = [len(a) for a in all_args_added]
        data_pred['arg_nb_missing'] = [len(m) for m in all_missing_args]
        data_pred['args_id'] = all_args_ids
        data_pred['args_added'] = all_args_added
        data_pred['args_missing'] = all_missing_args
        data_pred['repeted_arg'] = all_repeated
        data_pred['overlap'] = all_overlaps
        data_pred['cosine_similarity'] = all_cos_simi
    except Exception as e:
        log.error_log(f"Failed to update data_pred: {e}", '')

    #save aligned predictions
    help_save(log, args, df_pred_aligned, f'_df_aligned_proc_{idx_repetition}', kind='data')
    
    return df_pred_aligned, data_pred

def confusion_mat_report_BIO(data,data_pred, idx_repetition,CM,DF_REPORT,log): 
    # Initialize dicts if necessary
    CM.setdefault('segm', {})
    DF_REPORT.setdefault('segm', {})
    
    y_pred, y_true = [], []
    for essay_id in data_pred['essay_id'].unique():
        modified = data_pred.loc[data_pred['essay_id']==essay_id,'BIO'].values[0]
        original = data.loc[data['essay_id']==essay_id,'BIO_extended_para'].values[0]
        aligned_original,aligned_modified,_,_ = align_text_BIO(original, modified)

        #aligned_original,aligned_modified,missing_count,added_count = align_text_BIO(original, modified)

        y_pred.extend([item[0] for item in aligned_modified])
        y_true.extend([item[0] for item in aligned_original])
        #print(len(y_true),len(y_pred))
        if len(y_true) != len(y_pred):
            raise ValueError('not same length!')
    
    # Compute the confusion matrix
    cm = confusion_matrix(y_true, y_pred)
    CM['segm'][f"mat{idx_repetition}"]  = cm
    log(f'CM segm {str(idx_repetition)} done')
    
    #Compute all the scores
    report = classification_report(y_true,y_pred , output_dict=True,zero_division=0)
    DF_REPORT['segm'][f"mat{idx_repetition}"]  = pd.DataFrame(report).transpose()
    log(f'REPORT segm {str(idx_repetition)} done')
    
    return CM, DF_REPORT


def analyse_S( args,log, df, data, df_pred, df_pred_aligned, data_pred):

    def wrap_title(title, width=50):
        return "\n".join(textwrap.wrap(title, width))

    # Ensure all items are valid tuples with at least two elements
    overlap_true = [
        item[0] * 100 for item in df_pred_aligned['overlap'] if isinstance(item, tuple) and len(item) >= 2
    ]
    overlap_pred = [
        item[1] * 100 for item in df_pred_aligned['overlap'] if isinstance(item, tuple) and len(item) >= 2
    ]

    # Calculate the padding size
    if data_pred.get('missing_perc_segm') is not None:
        missing_perc_segm =  100 - (data_pred['missing_perc_segm'] * 100)
        pad_size = len(overlap_true) - len(missing_perc_segm)

        # Pad the shorter list
        missing_perc_segm_padded = np.pad(
        missing_perc_segm, 
            (0, pad_size), 
            mode='constant', 
            constant_values=np.nan
        )
    else: 
        missing_perc_segm_padded = np.nan * np.ones(len(overlap_true))

    # Prepare overlap_df and compute stats
    overlap_df = pd.DataFrame({
        "overlap_true": [overlap_true[i] for i in range(len(overlap_true))],
        "overlap_pred": [overlap_pred[i] for i in range(len(overlap_pred))],
        "%": missing_perc_segm_padded
    })

 
    # Prepare columns for violin plots
    columns_group_1 = ["miss_segm", "add_segm"]
    columns_group_2 = [ "arg_nb_missing","arg_nb_added", "repeted_arg"]

    data_group_1 = data_pred[columns_group_1].copy()
    data_group_2 = data_pred[columns_group_2].copy()
    
    df_len_arg = df['len_arg'].reset_index(drop=True)
    df_pred_len_arg = df_pred['len_arg'].reset_index(drop=True)
    data_group_3 = pd.concat([df_len_arg, df_pred_len_arg], axis=1, ignore_index=True)
    
    #rename columns
    overlap_df.columns = ["with true arg", "with pred arg", "with true essay"]  # rename columns for clarity
    data_group_1.columns = ["missing", "added"]  # rename columns for clarity
    data_group_2.columns = ["missing", "added", "repeated"]  # rename columns for clarity
    data_group_3.columns = ["length true", "length prediction"]  # rename columns for clarity


    mean_std_overlap = overlap_df.agg(['mean', 'std'])
    title_overlap = wrap_title(" % words overlap per arg realigned\n" + " | ".join(
        f"{col}: μ={mean_std_overlap.loc['mean', col]:.2f}, σ={mean_std_overlap.loc['std', col]:.2f}"
        for col in overlap_df.columns))
    mean_std_group_1 = data_group_1.agg(['mean', 'std'])
    mean_std_group_2 = data_group_2.agg(['mean', 'std'])
    mean_std_group_3 = data_group_3.agg(['mean', 'std'])

    title_group_1 = wrap_title("# of missing and added tokens\n" + " | ".join(
        f"{col}: μ={mean_std_group_1.loc['mean', col]:.2f}, σ={mean_std_group_1.loc['std', col]:.2f}"
        for col in data_group_1.columns))

    title_group_2 = wrap_title("# of missing and added segments \n and repeted when align\n" + " | ".join(
        f"{col}: μ={mean_std_group_2.loc['mean', col]:.2f}, σ={mean_std_group_2.loc['std', col]:.2f}"
        for col in data_group_2.columns))
    title_group_3 = wrap_title("# of tokens per segment\n" + " | ".join(
    f"{col}: μ={mean_std_group_3.loc['mean', col]:.2f}, σ={mean_std_group_3.loc['std', col]:.2f}"
    for col in data_group_3.columns))

    # Plot all subplots in a single figure____________________________________________________
    fig, axes = plt.subplots(2, 2, figsize=(10, 8))
    fig.suptitle(args.setting + '\n #failure: ' + str(args.stat.failure_count)+' / '+ str(args.run.nb_select_data)+
                      ' Duration: ' + str(args.stat.tot_duration)+'min')
    # (0,0) Overlap subplot
    sns.violinplot(
        data=overlap_df,
        scale='width',
        inner=None,
        linewidth=1,
        alpha=0.7,
        ax=axes[0, 0]
    )
    sns.stripplot(
        data=overlap_df,
        color='black',
        alpha=0.4,
        size=2,
        jitter=0.15,
        ax=axes[0, 0]
    )
    axes[0, 0].set_title(title_overlap, fontsize=10)
    axes[0, 0].set_ylabel(" percentage of tokens", fontsize=9)
    axes[0, 0].tick_params(axis='x',)#  rotation=45)

    # (0,1) Group 1 (Miss Segm and Add Segm)
    sns.violinplot(
        data=data_group_1,
        scale='width',
        inner=None,
        linewidth=1,
        alpha=0.7,
        ax=axes[0, 1]
    )
    sns.stripplot(
        data=data_group_1,
        color='black',
        alpha=0.4,
        size=2,
        jitter=0.15,
        ax=axes[0, 1]
    )
    axes[0, 1].set_title(title_group_1, fontsize=10)
    axes[0, 1].set_ylabel("# of tokens", fontsize=9)
    axes[0, 1].tick_params(axis='x',)#  rotation=45)

    # (1,0) Group 2 (Arg Nb Added, Arg Nb Missing, Repeated Arg)
    sns.violinplot(
        data=data_group_2,
        scale='width',
        inner=None,
        linewidth=1,
        alpha=0.7,
        ax=axes[1, 0]
    )
    sns.stripplot(
        data=data_group_2,
        color='black',
        alpha=0.4,
        size=2,
        jitter=0.15,
        ax=axes[1, 0]
    )
    axes[1, 0].set_title(title_group_2, fontsize=10)
    axes[1, 0].set_ylabel("# of segments", fontsize=9)
    axes[1, 0].tick_params(axis='x',)#  rotation=45)


    # (1,1) Group 2 (Arg Nb Added, Arg Nb Missing, Repeated Arg)
    sns.violinplot(
        data=data_group_3,
        scale='width',
        inner=None,
        linewidth=1,
        alpha=0.7,
        ax=axes[1, 1]
    )
    sns.stripplot(
        data=data_group_3,
        color='black',
        alpha=0.4,
        size=2,
        jitter=0.15,
        ax=axes[1, 1]
    )
    axes[1, 1].set_title(title_group_3, fontsize=10)
    axes[1, 1].set_ylabel("# of tokens", fontsize=9)
    axes[1, 1].tick_params(axis='x',)#  rotation=45)

    plt.tight_layout()
    plt.show(block=False)
    #plt.close(fig)    
    help_save(log,args,fig,'stat', kind='fig')
    return mean_std_overlap, mean_std_group_1, mean_std_group_3

def align_text_BIO(original_BIO, modified_BIO):
    import ast
    original_BIO = ast.literal_eval(original_BIO) 
    #modified_BIO = ast.literal_eval(modified_BIO)
    modified = [item[1:] for item in modified_BIO]
    original = [item[1:] for item in original_BIO]
    # Create a SequenceMatcher
    matcher = difflib.SequenceMatcher(None, original, modified)

    missing_count = 0  # How many words from 'original' are missing in 'modified'
    added_count   = 0  # How many words are newly added in 'modified'

    # These lists will store an aligned version for visualization
    aligned_original = []
    aligned_modified = []

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        #print(tag)
        if tag == 'equal':
            # The words in both slices are the same
            aligned_original.extend(original_BIO[i1:i2])
            aligned_modified.extend(modified_BIO[j1:j2])
        
        elif tag == 'replace':
            # Words in original[i1:i2] are replaced by words in modified[j1:j2].
            # This can be thought of as (i2-i1) deletions + (j2-j1) insertions.
            missing_count += (i2 - i1)
            added_count   += (j2 - j1)
            
            #aligned_original.extend(original[i1:i2])
            #aligned_modified.extend(modified[j1:j2])

        elif tag == 'delete':
            # Words in original[i1:i2] are missing in 'modified'
            missing_count += (i2 - i1)

        elif tag == 'insert':
            # Words in modified[j1:j2] are newly inserted
            added_count += (j2 - j1)
            
    #end for tag, i1, i2, j1, j2 in matcher.get_opcodes():
    # print("Words missing (deleted) from 'modified':", missing_count)
    # print("Words added in 'modified':", added_count)

    # print("\nAligned Original:")
    # print(aligned_original)
    # print("\nAligned Modified:")
    # print(aligned_modified)
    
    return aligned_original,aligned_modified,missing_count,added_count






################ use for SQ ######################################################################
def count_diff_orginal_vs_predicted(original_text, predicted_text, threshold = 0.1):# TODO 3 To update
    #output the number of missing and added words and the percentage of missing words in the predicted text
    #_________________________________________________________________________

    # 1. Preprocess the texts: remove <> tags, lowercase, remove punctuation
    translator = str.maketrans('', '', string.punctuation)
    original = re.sub(r'<.*?>', '', original_text.lower().strip()) 
    original = original.translate(translator)
    modified = re.sub(r'<.*?>', '', predicted_text.lower().strip())
    modified = modified.translate(translator)

    # 2. Tokenize into words
    original_words = original.split()
    modified_words = modified.split()

    # 3. Compute missing and added words using word-level comparison
    matcher = difflib.SequenceMatcher(None, original_words, modified_words)

    missing_count = 0  # Words from 'original' missing in 'modified'
    added_count = 0    # Words newly added in 'modified'

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == 'replace':
            missing_count += (i2 - i1)
            added_count   += (j2 - j1)
        elif tag == 'delete':
            missing_count += (i2 - i1)
        elif tag == 'insert':
            added_count += (j2 - j1)

    # 4. Compute percentage of missing words
    missing_percentage = missing_count / len(original_words) if original_words else 0

    if missing_percentage > threshold:
        raise ValueError(f"Predicted text contains 'too many missing and added words: {missing_count} words missing, {added_count} words added")

    return missing_count,added_count, missing_percentage

    
def align_text(original, modified): #TODO 3 To update
    # Create a SequenceMatcher
    matcher = difflib.SequenceMatcher(None, original, modified)

    missing_count = 0  # How many words from 'original' are missing in 'modified'
    added_count   = 0  # How many words are newly added in 'modified'

    # These lists will store an aligned version for visualization
    replace_original = []
    replace_modified  = []
    del_from_original = []
    add_in_modified = []
    
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == 'replace':
            # Words in original[i1:i2] are replaced by words in modified[j1:j2].
            # This can be thought of as (i2-i1) deletions + (j2-j1) insertions.
            missing_count += (i2 - i1)
            added_count   += (j2 - j1)
            replace_original.extend(original[i1:i2])
            replace_modified.extend(modified[j1:j2])

        elif tag == 'delete':
            # Words in original[i1:i2] are missing in 'modified'
            missing_count += (i2 - i1)
            del_from_original.extend(original[i1:i2])
        elif tag == 'insert':
            # Words in modified[j1:j2] are newly inserted
            added_count += (j2 - j1)
            add_in_modified.extend(modified[j1:j2])
            
    #end for tag, i1, i2, j1, j2 in matcher.get_opcodes():
    # print("Words missing (deleted) from 'modified':", missing_count)
    # print("Words added in 'modified':", added_count)
    
    return replace_original, replace_modified, del_from_original, add_in_modified ,missing_count,added_count





# def align_arguments_overlap(essay_true, essay_pred,df_err,
#                             essay_id,data_all_essays,log,show_bool = False, overlap_threshold=0.5):
#     """
#     Aligns predicted arguments to true arguments based on token overlap.
#     A predicted argument is aligned to a true one if the overlap is above a given threshold.

#     Returns:
#         - args_id_pred_list: List of same length as predicted args, each element is the matched true arg ID (or -1).
#         - missing_args: List of true argument IDs that had no good match.
#         - df_err: Updated DataFrame with mismatch info.
#         - overlaps: Overlap scores (true/pred) for each predicted argument.
#         - essay_pred_aligned: Filtered and enriched DataFrame of aligned predicted arguments.
#     """
#     def compute_segm_overlaps(true_segm, pred_segm):
#         """Compute the 2 overlaps between two segments using token intersection."""
#         # Simple tokenization (split on non-word characters)
#         try: 
#             tokens_true = set(re.findall(r"\w+", true_segm.lower()))#TODO uniformisation of the tokenization
#             tokens_pred = set(re.findall(r"\w+", pred_segm.lower()))
            #   tokens_true = smart_tokenize(true_segm)
            #   tokens_pred = smart_tokenize(pred_segm)

#         except Exception as e:
#             raise ValueError(f"Error in tokenization{e} true: {tokens_true}, pred: {tokens_pred}")
        
#         overlap_count = len(tokens_true & tokens_pred)
#         overlap_ratio_true = overlap_count / len(tokens_true) if tokens_true else 0
#         overlap_ratio_pred = overlap_count / len(tokens_pred) if tokens_pred else 0
#         return overlap_ratio_true, overlap_ratio_pred

#     # 1. Initialize lists and DataFrame for results______________________________________________
#     args_true_list = essay_true['arg_text'].tolist()
#     args_pred_list = essay_pred['arg_text'].tolist()
#     # Handle optional extended arguments    
#     args_true_extended_list = essay_true['arg_text_extended'].tolist() if 'arg_text_extended' in essay_true.columns else []             
    
#     essay_pred_aligned = pd.DataFrame()      
#     missing_args = [] # Keep track of missing true arguments
#     args_id_pred_list = [-1] * len(args_pred_list)     # Initialize each predicted argument’s match to -1 (meaning "unmatched")
#     overlaps = [(-1,-1)] * len(args_pred_list) #TODO change name overlap_ratio true and pred???
    
#     # Iterate over each true argument, try to find a matching predicted one
#     for arg_id, arg_true_text in enumerate(args_true_list):
        
#         # Compute overlap with all predicted arguments__________________________________
#         overlaps_list = [compute_segm_overlaps(arg_true_text, arg_pred_text)  for arg_pred_text in args_pred_list]
#         # Find the best match for this true argument
#         best_idx = int(np.argmax([x[0] for x in overlaps_list]))  # index of max overlap
#         best_overlap = overlaps_list[best_idx]
        
#         # Check if extended true argument gives better overlap
#         best_idx_ext = best_idx
#         best_overlap_ext = best_overlap

#         if args_true_extended_list:
#             overlaps_ext = [compute_segm_overlaps(args_true_extended_list[arg_id], pred) for pred in args_pred_list]
#             idx_ext = int(np.argmax([x[0] for x in overlaps_ext]))
#             if overlaps_ext[idx_ext][0] > best_overlap[0]:  # If better, use extended version
#                 best_idx_ext = idx_ext
#                 best_overlap_ext = overlaps_ext[idx_ext]

#         # Final chosen prediction
#         final_idx = best_idx_ext
#         final_overlap = best_overlap_ext
        
#         # If best overlap is below threshold → mark as missing
#         # If no sufficient overlap, mark this true argument as "missing"
#         if final_overlap[0] < overlap_threshold or final_overlap[1] < overlap_threshold:
#             missing_args.append(arg_id)

#             # Log to df_err
#             df_err = pd.concat([df_err, pd.DataFrame([{
#                 'essay_id': essay_id,
#                 'text': data_all_essays.loc[data_all_essays['essay_id'] == essay_id, 'essay_text'].values[0],
#                 'arg_text_true': arg_true_text,
#                 'arg_text_pred': args_pred_list[final_idx],
#                 'arg_id_true': arg_id,
#                 'arg_id_pred': final_idx,
#                 'overlap_ratio': best_overlap,
#                 'overlap_ratio_extended': best_overlap_ext}])], ignore_index=True)

#             log.error_log(
#                 f"No predicted argument matching true argument {arg_id} (essay {essay_id}). "
#                 f"Overlap = {best_overlap}, Overlap extended = {best_overlap_ext}",
#                 content='', show_bool=show_bool)

#             # Create dummy row to indicate failed match
#             new_row = {col: (arg_id if col == "arg_id" else np.nan) for col in essay_pred.columns}
#             new_row.update({
#                 'arg_type': 'echec',
#                 'arg_eff': 'echec',
#                 'overlap': [best_overlap],
#                 'overlap_extended': [best_overlap_ext],
#                 'essay_id': essay_id})
#             essay_pred_aligned = pd.concat([essay_pred_aligned, pd.DataFrame([new_row])], ignore_index=True)

#         else:
#             # Successful match — assign predicted argument to true ID
#             args_id_pred_list[final_idx] = arg_id
#             aligned_row = essay_pred.iloc[[final_idx]].copy()
#             aligned_row['arg_id'] = arg_id
#             aligned_row['overlap'] = [best_overlap]
#             aligned_row['overlap_extended'] = [best_overlap_ext]
#             essay_pred_aligned = pd.concat([essay_pred_aligned, aligned_row], ignore_index=True)
#         # end if final_overlap[0] < overlap_threshold or final_overlap[1] < overlap_threshold:
#     # end for arg_id, arg_true_text in enumerate(args_true_list):        
#     return args_id_pred_list, missing_args, df_err, overlaps,essay_pred_aligned

# def align_arguments(df, df_pred, data_all_essays,log,args,data_pred,idx_repetition):
#     """
#     Align arguments for all essays in df_pred with ground truth in df.
#     Stores errors and overlap info in `data_pred` and `df_err`.

#     Returns:
#         - df_pred_aligned: DataFrame with aligned predicted arguments
#         - data_pred: updated DataFrame with stats
#     """
#     df_err = pd.DataFrame(columns=['essay_id','text','arg_text_true','arg_text_pred','arg_id_true','arg_id_pred','bleu_score'])

#     missing_arg_essay_lvl = []
#     arg_id_essay_lvl =[] 
#     args_added_essay_lvl = []
#     overlap_list = []
#     #overlap_extended_list = []
#     repeted_arg_list = []
#     df_pred_aligned = pd.DataFrame()
    
#     for essay_id in df_pred['essay_id'].unique():
#         #grab the difference in the number of arguments between the true and predicted data
#         #diff_nb_arg.append((df_pred['essay_id'] == essay_id).sum()- (df['essay_id'] == essay_id).sum())
            
#         #for each arg in df check if it is in df_pred
#         #essay_true = df.loc[df['essay_id'] == essay_id, 'arg_text'].tolist()             
#         args_pred_list = df_pred.loc[df_pred['essay_id'] == essay_id, 'arg_text'].tolist()
#         essay_true = df.loc[df['essay_id'] == essay_id]          
#         essay_pred = df_pred.loc[df_pred['essay_id'] == essay_id]
#         args_id_pred_list, missing_args, df_err,best_overlap,essay_pred_aligned = align_arguments_overlap(essay_true, 
#                         essay_pred, df_err, essay_id,data_all_essays,log,args.run.id.show, overlap_threshold=0.5)
#         df_pred_aligned = pd.concat([df_pred_aligned,essay_pred_aligned],axis=0)
        
#         missing_arg_essay_lvl.append(missing_args)  
#         df_pred.loc[df_pred['essay_id'] == essay_id, 'arg_id'] = args_id_pred_list
#         counts_args = Counter(args_id_pred_list)
#         repeted_arg_list.append(sum(1 for count in counts_args.values() if count > 1))
#         arg_id_essay_lvl.append(args_id_pred_list)
#         args_added_essay_lvl.append( [args_pred_list[idx] for idx, item in enumerate(args_id_pred_list) if item == -1])
#         overlap_list.append(best_overlap)
#     #end for essay_id in df_pred['essay_id'].unique():
    
#     help_save(log,args,df_err,'err_'+str(idx_repetition),kind = 'data')
        
#     #store the difference in the number of arguments between the true and predicted data 
#     # and the missing arg in the info dataframe
#     try:    
#         data_pred['arg_nb_added']= [len(item) for item in args_added_essay_lvl]
#         data_pred['arg_nb_missing']= [len(item) for item in missing_arg_essay_lvl]
#         data_pred['args_id'] = arg_id_essay_lvl
#         data_pred['args_added'] = args_added_essay_lvl
#         data_pred['args_missing'] = missing_arg_essay_lvl
#         data_pred['repeted_arg'] = repeted_arg_list
#         data_pred['overlap'] = overlap_list
#     except:
#         log.error_log("error during storage of data_pred dataframe",'')
    
#     # # set arg_id and index 
#     # df_pred_aligned['arg_id'] = df_pred_aligned['arg_id'].astype(int)
#     # df_pred_aligned['index'] = df_pred_aligned['essay_id'].astype(str) + '_' + df_pred_aligned['arg_id'].astype(str)
    
    
#     # df_pred['overlap'] = list(chain.from_iterable(overlap_list))
#     #  # reorder the pred arg level essay to match the order of the data because was choosen randomly
#     # df_pred_aligned = df_pred_aligned.set_index('index')
#     # #df_pred_aligned = df_pred_aligned.reset_index(drop=True)
#     # df_pred_aligned = df_pred_aligned.reindex(df.index)#.fillna(method="ffill") 
#     return  df_pred_aligned, data_pred 
