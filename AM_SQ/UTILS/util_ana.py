
import logging
logging.getLogger('transformers.modeling_utils').setLevel(logging.ERROR)  # Suppress specific warnings
from  UTILS.util import *
import numpy as np
import pandas as pd
from UTILS.AM.util_plot_AM import *
from  UTILS.util_data import *
from  UTILS.AM.util_eval_AM import *
from UTILS.AM.util_eval_S import *
from  UTILS.util import *
from  UTILS.util_prompts_llm import *
from UTILS.SQ.util_plot_SQ import * 


def post_run_process(args,new_nb_data =None, new_nb_repet=None, new_spe_name = None):
    
    def update_name_files(log, path,old_name, new_name):
        # Rename folder
        if os.path.exists(f"{path}/{old_name}"):
            os.rename(f"{path}/{old_name}", f"{path}/{new_name}")
            if hasattr(log, 'path') and old_name in log.path:
                old_log_path = log.path
                log.path = old_log_path.replace(old_name, new_name)
                print(f"Updated log path from {old_log_path} to {log.path}")
            log(f"Renamed folder {path}/{old_name} to {path}/{new_name}")
        else:
            raise(f"Folder {path}/{old_name} does not exist, skipping rename.")
        # Rename files inside the folder
        for filename in os.listdir(f'{path}/{new_name}'):
            print(filename)
            if old_name in filename:
                old_path = os.path.join(f"{path}/{new_name}", filename)
                new_filename = filename.replace(f"{old_name}", f"{new_name}")
                new_path = os.path.join(f"{path}/{new_name}", new_filename)
                os.rename(old_path, new_path)
                log(f"Renamed {old_path} to {new_path}")
                
    # store old  
    old_name = args.name
    
    #get log
    log = Log(args.run.dir_save+args.name+".log", time_key=True)
    #update nb data
    if new_nb_data is not None:
        log(f"Rebuild args with new nb_data {new_nb_data} instead of {args.run.nb_select_data}")
        args.run.nb_data = new_nb_data
    #update nb repet
    if new_nb_repet is not None:
        log(f"Rebuild args with new nb_repet {new_nb_repet} instead of {args.run.nb_repetition}")
        args.run.nb_repetition = new_nb_repet
    #update spe name
    if new_spe_name is not None:
        log(f"Rebuild args with new spe_setting_name {new_spe_name} instead of {args.run.spe_setting_name}")
        args.run.spe_setting_name = new_spe_name
        
    #set again the dir_save
    model_id_name = ""
    for idx, task in enumerate(args.agent.task_id.split('__')):
        model_attr = getattr(args.agent.model, task, None)
        if model_attr and idx<3:
            model_id_name += clean_model_name(model_attr)
    args.run.dir_save = f"./RESULT/temp/{args.data.name}/{args.agent.task_id}/{model_id_name}"    
    path = args.run.dir_save
    
    # set setting name and new name of the run
    args.setting = model_id_name+'_R'+str(args.run.nb_repetition) +'_'+args.data.name+\
        str(args.run.nb_select_data) + '_'+'S'*(1-args.agent.segm_given)+args.agent.task_id +'_Q'*args.run.id.SQ+str(args.agent.nb_questions)*args.run.id.SQ # '_EG'+str(args.nb_shot)+'_'+args.eg_prompt_id 
    timezone = pytz.timezone('CET')
    now = datetime.now(timezone)
    date_hour_str = now.strftime('%Y%m%d%H%M%S')# Format as a string 'YYYY-MM-DD HH'
        
    args.name = date_hour_str+'_'+args.setting+args.run.spe_setting_name[0]  
    args.run.dir_save = f"{args.run.dir_save}/{args.name}/"    
    
    #update name files
    update_name_files(log, path, old_name, args.name)
       
    # Save the args    
    help_save(args=args,kind = 'args')
    log(f"finished rebuild run with name {args.name} and dir {args.run.dir_save}")
    return args
    
def post_process_pred(df_all_essays, data_all_essays, args, log, idx_repetition):
    def load_prediction_data(args, idx_repetition):
        path_data_pred = os.path.join(args.run.dir_save, f"{args.name}_data_{idx_repetition}.csv")
        path_df_pred = os.path.join(args.run.dir_save, f"{args.name}_df_{idx_repetition}.csv")

        data_pred = pd.read_csv(path_data_pred)
        df_pred = pd.read_csv(path_df_pred)
        df_pred['essay_id'] = df_pred['essay_id'].astype(int)

        return data_pred, df_pred


    def validate_and_filter_essays(data_pred, df_pred, df_all_essays, data_all_essays, args, log, idx_repetition):
        if set(df_pred['essay_id'].unique()) != set(data_pred['essay_id'].unique()):
            raise ValueError("The essay IDs in df_pred and data_pred do not match!")

        df_pred = df_pred[df_pred['essay_id'].isin(set(args.run.selected_data[idx_repetition]))]
        selected_essay = df_pred['essay_id'].unique().tolist()

        expected_selected = args.run.nb_select_data - args.stat.failure_count[idx_repetition]
        if len(selected_essay) != expected_selected:
            raise ValueError("The number of selected essays does not match the expected count.")

        log(f"Number of essays selected: {len(selected_essay)}")
        log(f"df_pred shape: {df_pred.shape}")

        df = df_all_essays[df_all_essays['essay_id'].isin(selected_essay)].copy()
        data = data_all_essays[data_all_essays['essay_id'].isin(selected_essay)].copy()

        if args.agent.prompt_config.lvl_para:
            df = df[~df['para_tag'].isin(['intro', 'conclusion'])].reset_index(drop=True)
        #df.to_csv('df_check.csv', index=False)
        return df_pred, df, data


    def postprocess_predicted_labels(df_pred, args, log):
        id_tasks = get_id_tasks(args.agent.task_id)

        for id_task in id_tasks:
            if id_task == 'S':
                break  # Stop processing if sentinel value is found

            col_name = f'arg_{id_task}'

            # Normalize predicted labels
            df_pred[col_name] = (
                df_pred[col_name]
                .astype(str)
                .str.lower()
                .str.title()
            )

            valid_types = set(args.agent.labels_dict[id_task])
            mask_bad = df_pred[col_name].notna() & ~df_pred[col_name].isin(valid_types)

            for idx in df_pred.index[mask_bad]:
                invalid_val = df_pred.at[idx, col_name]
                log(
                    f"{Fore.RED}ERROR: '{invalid_val}' is not in the list of type labels{Style.RESET_ALL}",
                    show_bool=args.run.id.show
                )
                df_pred.at[idx, col_name] = np.nan

        return df_pred

    # Step 1: Load prediction data
    data_pred, df_pred = load_prediction_data(args, idx_repetition)

    # Step 2: Validate and filter essays, grab only the ground truth essays needed
    df_pred, df, data = validate_and_filter_essays(
        data_pred, df_pred, df_all_essays, data_all_essays, args, log, idx_repetition)

    # Step 3: Postprocess predicted labels
    df_pred = postprocess_predicted_labels(df_pred, args, log)
    
    
    # Step 4: alignement of the prediction with the true df, detection of missing arguments, save______________________________________________________
    #df_pred_aligned, data_pred  = align_arguments(df, df_pred, data_all_essays,log,args,data_pred,idx_repetition)
    df_pred_aligned =0
    # Step 5: Build BIO format for data_pred
    data_pred= build_BIO(data_pred,df_pred) 

    # Save processed data
    help_save(log, args, data_pred, f'_data_proc_{idx_repetition}', kind='data')
    #help_save(log, args, df_pred_aligned, f'_df_aligned_proc_{idx_repetition}', kind='data')
    help_save(log, args, df_pred, f'_df_proc_{idx_repetition}', kind='data')
    
    
    return df, data, df_pred, df_pred_aligned, data_pred
 
    
