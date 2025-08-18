import re
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, classification_report
from UTILS.util import *
from UTILS.util_data import *
from UTILS.AM.util_plot_AM import *
from UTILS.AM.util_eval_S import *


def compute_MEAN_STD_CM_REPORT(args,retry_mean,retry_std,CM,DF_REPORT,log):
    from UTILS.AM.util_plot_AM import plot_cm_report_mean_cv
    # Function to pad the confusion matrix or report DataFrame to a target size
    def pad_array(arr, target_size=(4, 4)):
        padded = np.zeros(target_size, dtype=arr.dtype)
        padded[:arr.shape[0], :arr.shape[1]] = arr
        return padded
    
    # Function to add a row of zeros at the 4th position (index 3)
    def add_row_at_position(arr, row_position=3):
        if isinstance(arr, pd.DataFrame):  # Convert DataFrame to NumPy array if needed
            arr = arr.values
        if len(arr) != row_position+3:
            new_row = np.zeros((1, arr.shape[1]), dtype=arr.dtype)  # Create a row of zeros
            updated_arr = np.insert(arr, row_position, new_row, axis=0)  # Insert at the specified position
        else:
            updated_arr = arr
        return pd.DataFrame(updated_arr) 
    
    # def pad_array(arr, target_size=(4, 4)):
    #     arr = np.asarray(arr)
    #     padded = np.zeros(target_size, dtype=arr.dtype)
    #     min_rows = min(arr.shape[0], target_size[0])
    #     min_cols = min(arr.shape[1], target_size[1])
    #     padded[:min_rows, :min_cols] = arr[:min_rows, :min_cols]
    #     return padded

    # def add_row_at_position(arr, row_position=3):
    #     if isinstance(arr, pd.DataFrame):
    #         arr = arr.values
    #     new_row = np.zeros((1, arr.shape[1]), dtype=arr.dtype)
    #     updated_arr = np.insert(arr, row_position, new_row, axis=0)
    #     return pd.DataFrame(updated_arr)
    #______________________________

    tasks = []
    if args.agent.segm_given == False:
        tasks.append('segm')
    if 'T' in args.agent.task_id:
        tasks.append('type')

    if 'Q' in args.agent.task_id:
        tasks.append('eff')
    for task_name in tasks:
        log(f'Compute MEAN STD CM REPORT for {task_name}')
        # 1.  Make sure correct size_______________________
        try:
            # Convert the DataFrames into a 3D numpy array for easy computation
            CM_array = np.array([CM[f'{task_name}'][f"mat{idx_repetition}"]for idx_repetition in range(args.run.nb_repetition)])
        except Exception as e:
            #If 3D numpy array cannot be created, it means that the matrices are not of the same size
            log(f"Warning: {e} \n The confusion matrices for {task_name} are not of the same size. Padding the matrices to ensure they are compatible for mean and std computation.")
            # Pad
            target_shape = (3, 3) if task_name == "segm" else (4, 4)
            if task_name == "type":
                target_shape = (4, 4) if args.data.name == "aaec" else (8, 8)

            for key in CM[task_name]:
                CM[task_name][key] = pad_array(CM[task_name][key], target_size=target_shape)

            for key in DF_REPORT[task_name]:
                DF_REPORT[task_name][key] = add_row_at_position(DF_REPORT[task_name][key], row_position=target_shape[0])
   
            CM_array = np.array([CM[f'{task_name}'][f"mat{idx_repetition}"]for idx_repetition in range(args.run.nb_repetition)])# Convert the DataFrames into a 3D numpy array for easy computation
        #2. CM ____________________________________________________
        labels_short = get_labels_short(args.data.name,args.agent.segm_given,task_name)
        CM_MEAN, CM_STD,CM_CV = compute_mean_cv(CM_array, labels_short,labels_short)
        
        # 3. DF_REPORT ____________________________________________________                                          
        DF_REPORT_array = np.array([df.values for df in DF_REPORT[f'{task_name}'].values()])
        extended_labels = labels_short+['ACC', 'F1 macro', 'F1 wei.']
        DF_REPORT_MEAN, DF_REPORT_STD,DF_REPORT_CV = compute_mean_cv(DF_REPORT_array,extended_labels,list(DF_REPORT[f'{task_name}'].values())[0].columns)

        #4. Plot ____________________________________________________
        # retry_task_mean =  np.mean(retry_mean[look_up_tasks_name(task_name)])
        # retry_task_std =  np.mean(retry_std[look_up_tasks_name(task_name)])
        retry_task_mean =  retry_mean[look_up_tasks_name(task_name)]
        retry_task_std =  retry_std[look_up_tasks_name(task_name)]
    
        plot_cm_report_mean_cv(CM_MEAN, CM_STD,CM_CV,DF_REPORT_MEAN, DF_REPORT_STD, DF_REPORT_CV,log,args, retry_task_mean, retry_task_std,
                            f'{task_name}',std_plot_bool=True)
        
    
def compute_confusion_matrix_and_report(df, df_pred, args,idx_repetition,CM,DF_REPORT,log):
    id_tasks = get_id_tasks(args.agent.task_id)
    
    for task_name in id_tasks:
        arg_task_name = f'arg_{task_name}'
        
        # Initialize dicts if necessary
        CM.setdefault(task_name, {})
        DF_REPORT.setdefault(task_name, {})

        # Clean the NaN values from the DataFrames
        if df[arg_task_name].isna().any() or df_pred[arg_task_name].isna().any():
            log(f"NaNs found in column {arg_task_name}. Filtering out invalid rows.")

        valid_idx = df[arg_task_name].notna() & df_pred[arg_task_name].notna()
        y_true = df.loc[valid_idx, arg_task_name]
        y_pred = df_pred.loc[valid_idx, arg_task_name]

        # Compute confusion matrix and classification report
        cm = confusion_matrix(y_true, y_pred)
        report = classification_report(y_true, y_pred, output_dict=True, zero_division=0)

        CM[task_name][f"mat{idx_repetition}"] = cm
        DF_REPORT[task_name][f"mat{idx_repetition}"] = pd.DataFrame(report).transpose()

        log(f"CM and REPORT for {task_name} (rep {idx_repetition}) done")

    #end for task_name in tasks:
    
    return CM, DF_REPORT
            
def compute_mean_cv(all_values,index_names,column_names):

    # Compute the element-wise mean and standard deviation across all matrices
    mean_matrix = np.mean(all_values, axis=0)
    std_matrix = np.std(all_values, axis=0)
    with np.errstate(divide='ignore', invalid='ignore'):
        cv_matrix = np.where(mean_matrix != 0, std_matrix / mean_matrix * 100, 0)

    # Convert the results back to DataFrames for clearer presentation
    try:
        DF_MEAN = pd.DataFrame(mean_matrix, index=index_names, columns=column_names)
        DF_STD = pd.DataFrame(std_matrix, index=index_names, columns=column_names)
        DF_CV = pd.DataFrame(cv_matrix, index=index_names, columns=column_names)
    except:
        DF_MEAN = pd.DataFrame(mean_matrix)
        DF_STD = pd.DataFrame(std_matrix)
        DF_CV = pd.DataFrame(cv_matrix)
    # # if 'ech' in index_names:
    # #     index_names = index_names[:-1]
    # # if 'ech' in column_names:
    # #     column_names = column_names[:-1]

    # # Set the same index and column names for the mean and std DataFrames
    # try:
    #     DF_MEAN.index = index_names
    #     DF_MEAN.columns = column_names
    #     DF_CV.index = index_names
    #     DF_CV.columns = column_names
    #     DF_STD.index = index_names
    #     DF_STD.columns = column_names
    # except:
    #     print("Warning: missing index and/or column names ")

    return DF_MEAN, DF_STD, DF_CV



    
def write_df_res(log,args,report,report_std,task_name, model,nb_shot, echec, time):
    if task_name == 'type':
        task_id = 'T'
    if task_name == 'eff':
        task_id = 'Q'
    if task_name == 'segm':
        task_id = 'S'
    #load resdataset
    df_def = pd.read_csv('global_res.csv')
    match = re.search(r"(.*?)_", args.name)
    date = match.group(1)
    if not (df_def['date'].values==date).any():
        new_row = {
        'date': date,
        'model': args.model_AM,
        'repet': args.nb_repetition,
        'dataset': args.data.name,
        'data': args.run.nb_select_data,
        'task': args.task_id,
        'echec': echec,
        'time': time,
        'ACC S':None,'ACC T':None,'ACC Q':None,'F1 S':None,'F1 T':None,
        'F1 Q':None,'ACC S STD':None,'ACC T STD':None,
        'ACC Q STD':None,'F1 S STD':None,'F1 T STD':None,'F1 Q STD':None}
        df_def = pd.concat([df_def, pd.DataFrame([new_row])], ignore_index=True)

    try: #if the report has labels
        # Add conditional entries to the dictionary based on specific conditions
        if args.agent.segm_given == False:
            df_def.loc[df_def['date']==date,['ACC S']] = report.loc['ACC', 'f1-score']
            df_def.loc[df_def['date']==date,['F1 S']] = report.loc['F1 macro', 'f1-score']
            df_def.loc[df_def['date']==date,['ACC S STD']] = report_std.loc['ACC', 'f1-score']
            df_def.loc[df_def['date']==date,['F1 S STD']] = report_std.loc['F1 macro', 'f1-score']

        if 'T' in task_id:
            df_def.loc[df_def['date']==date,['ACC T']] = report.loc['ACC', 'f1-score']
            df_def.loc[df_def['date']==date,['F1 T']] = report.loc['F1 macro', 'f1-score']
            df_def.loc[df_def['date']==date,['ACC T STD']] = report_std.loc['ACC', 'f1-score']
            df_def.loc[df_def['date']==date,['F1 T STD']] = report_std.loc['F1 macro', 'f1-score']
        if 'Q' in task_id:
            df_def.loc[df_def['date']==date,['ACC Q']] = report.loc['ACC', 'f1-score']
            df_def.loc[df_def['date']==date,['F1 Q']] = report.loc['F1 macro', 'f1-score']
            df_def.loc[df_def['date']==date,['ACC Q STD']] = report_std.loc['ACC', 'f1-score']
            df_def.loc[df_def['date']==date,['F1 Q STD']] = report_std.loc['F1 macro', 'f1-score']
    
    except Exception as e:
        if args.agent.segm_given == False:
            df_def.loc[df_def['date']==date,['ACC S']] = report.iloc[-3][2]
            df_def.loc[df_def['date']==date,['F1 S']] = report.iloc[-2][2]
            df_def.loc[df_def['date']==date,['ACC S STD']] = report.iloc[-3][2]
            df_def.loc[df_def['date']==date,['F1 S STD']] = report.iloc[-2][2]
        if 'T' in task_id:
            df_def.loc[df_def['date']==date,['ACC T']] = report.iloc[-3][2]
            df_def.loc[df_def['date']==date,['F1 T']] = report.iloc[-2][2]
            df_def.loc[df_def['date']==date,['ACC T STD']] = report.iloc[-3][2]
            df_def.loc[df_def['date']==date,['F1 T STD']] = report.iloc[-2][2]
            
        if 'Q' in task_id:
            df_def.loc[df_def['date']==date,['ACC Q']] = report.iloc[-3][2]
            df_def.loc[df_def['date']==date,['F1 Q']] = report.iloc[-2][2]
            df_def.loc[df_def['date']==date,['ACC Q STD']] =report.iloc[-3][2]
            df_def.loc[df_def['date']==date,['F1 Q STD']]  = report.iloc[-2][2]
    #print(df_def['date'])
    
    #save
    df_def.to_csv('global_res.csv', index=False)
    log('global_res.csv updated and saved')        
            

def aggregate_repeted_run(log, args,name_to_agreggate, nb_repet):
    import os
    import shutil
    
    failure_count = 0
    total_duration = 0 
    if not nb_repet == len(name_to_agreggate)+1:
        raise ValueError('The number of repetition and the number of name to aggregate should be the same')
    
    else: 
        args.run.nb_repetition = nb_repet
        
        
    for idx, name_run in  enumerate(name_to_agreggate):
        # Walk through all subfolders and files in the base directory
        for root, _, files in os.walk('./RESULT/temp/'):
            for filename in files:
                if name_run in filename and filename.endswith(".csv"):

                    if "df" in filename:
                        # Construct full file path
                        source_path = os.path.join(root, filename)
                        
                        # Construct the destination path
                        destination_path = os.path.join(args.run.dir_save, f"{args.name}_df_{idx+1}.csv")
                        # Move and rename the file
                        shutil.move(source_path, destination_path)
                        log(f"Change name: {name_run} to {args.name}_df_{idx+1}.csv. \n Moved : {source_path} -> {destination_path}")

                    if "data" in filename:
                        # Construct full file path
                        source_path = os.path.join(root, filename)
                        
                        # Construct the destination path
                        destination_path = os.path.join(args.run.dir_save, f"{args.name}_data_{idx+1}.csv")
                        # Move and rename the file
                        shutil.copy2(source_path, destination_path)
                        log(f"Change name: {name_run} to {args.name}_data_{idx+1}.csv. \n Moved : {source_path} -> {destination_path}")
                
                if name_run in filename and filename.endswith(".pkl"):
                # Construct the full file path
                    file_path = os.path.join('./RESULT/temp/'+name_run, filename)
                    
                    # Open the .pkl file and process it
                    with open(file_path, mode="rb") as pkl_file:
                        arg_temp = pickle.load(pkl_file)
                    if isinstance(arg_temp.failure_count, list):
                        arg_temp.failure_count = 0
                    failure_count += arg_temp.failure_count
                        #total_duration += arg_temp.total_duration
                                
    #for idx, name_run in  enumerate(name_to_agreggate):
    args.stat.failure_count = failure_count/args.run.nb_repetition
    #args.stat.tot_duration = args.stat.tot_duration#sum(total_duration)/args.nb_repetition
    #save args
    help_save(log=log,args=args,kind = 'args')
        
    log('DONE: Aggregation of:')
    log(str(name_to_agreggate))
    log('mean failure count: '+str(args.stat.failure_count))
    #log('mean total duration: '+str(args.stat.tot_duration))
    
    return args