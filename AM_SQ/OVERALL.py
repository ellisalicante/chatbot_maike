
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from UTILS.AM.util_eval_AM import *
from UTILS.util_data import *
from  UTILS.util import *


def plot_overall_pos():
    import pandas as pd
    import matplotlib.pyplot as plt
    import matplotlib.colors as mcolors
    
    def get_watercolor_colors(n):
        base_colors = list(plt.get_cmap('Pastel1').colors) + list(plt.get_cmap('Pastel2').colors)
        base_colors = base_colors[:n]  # in case more models than colors
        return [(r, g, b, 0.8) for (r, g, b) in base_colors]  

    # === Step 1: Load all summary files ===
    # Replace with your actual file paths or names
    summary_files = {
        'Ll': '20250623190650_llama3.1_R2_aaec80_S_P_EG0',
        'qw': '20250623191812_qwen2.5_R2_aaec80_S_P_EG0',
        'gem': '20250623192840_gemma2_R2_aaec80_S_P_EG0',
        'ft': '20250624153057_aaec_ll_P2_R1_aaec20_SPtest',
        
    }
    data_list = []
    for model_name, file_path in summary_files.items():
        args = get_args_from_name(file_path)
        df = pd.read_csv(args.run.dir_save+args.name+'_stats.csv')
        df['model'] = model_name
        data_list.append(df)

    # === Step 2: Concatenate all ===
    df_all = pd.concat(data_list, ignore_index=True)

    # === Step 3: Restructure the data ===
    # Convert wide format to long for plotting
    long_data = []
    for col in df_all.columns:
        if col.endswith('_mean'):
            metric = col.replace('_mean', '')
            std_col = f'{metric}_std'
            for i, row in df_all.iterrows():
                long_data.append({
                    'model': row['model'],
                    'metric': metric,
                    'mean': row[col],
                    'std': row[std_col]
                })

    df_plot = pd.DataFrame(long_data)
    help_save(to_save=df_plot, name_to_save='overall_P', kind='data', paper_bool=False,spe_path='RESULT/table/')
    # === Step 3: Split into two groups ===
    text_distance_metrics = ['edit_distance', 'missing_count', 'added_count']
    main_metrics = [m for m in df_plot['metric'].unique() if m not in text_distance_metrics]

    def plot_grouped_bar(df_subset, title,save_name, y_lim=None):
        metrics = df_subset['metric'].unique()
        models = df_subset['model'].unique()
        n_metrics = len(metrics)
        n_models = len(models)
        x = np.arange(n_metrics)
        width = 0.15

        colors = get_watercolor_colors(n_models)

        fig, ax = plt.subplots(figsize=(10, 5))

        for i, model in enumerate(models):
            model_data = df_subset[df_subset['model'] == model]
            ax.bar(
                x + i * width,
                model_data['mean'],
                width,
                yerr=model_data['std'],
                capsize=5,
                label=model,
                color=colors[i]
            )

        ax.set_xticks(x + width * (n_models - 1) / 2)
        if  type(y_lim) == list:
            ax.set_ylim(y_lim)
        ax.set_xticklabels(metrics, rotation=45)
        ax.set_ylabel('Score')
        ax.set_title(title)
        ax.legend()
        ax.grid(axis='y')

        plt.tight_layout()
        plt.show(block=False)
        plt.savefig(f"RESULT/table/{save_name}.png",format="png", dpi=600, bbox_inches="tight")


    # === Step 4: Plot both figures ===
    plot_grouped_bar(df_plot[df_plot['metric'].isin(text_distance_metrics)],
                    'Text Distance Metrics (Edit Distance, Missing, Added)',save_name='dst')

    plot_grouped_bar(df_plot[df_plot['metric'].isin(main_metrics)],
                    'Main Performance Metrics (Precision, Recall, etc.)',save_name='perf',y_lim=[0,1])
    a=1


def plot_res_overall_AM():
    def init_res_AM_df(log):
                    
        # ini glbal stats____________________________________________________________________________________
        tasks =['T','Q','T_Q','S__T','S__Q','S__T_Q','S_T_Q']
        for idx_task, task in enumerate(tasks):
            df = pd.DataFrame(columns=['name','model','repet','dataset','data', 'echec','retry','time',
                                    'ACC S','ACC T','ACC Q','F1 S','F1 T','F1 Q','ACC S STD',
                                    'ACC T STD','ACC Q STD','F1 S STD','F1 T STD','F1 Q STD',
                                    'overlap_true','overlap_pred','missing_arg','added_arg','len','overlap_true STD','overlap_pred STD','missing_arg STD','added_arg STD','len STD','duration','fail'])
            
            df['model']= ['longformer','llama 0','llama 2', 'llama 3', 'llama 4','llama ft','qwen 0','qwen 2','qwen 3','qwen 4', 'qwen ft','gemma 0','gemma 2','gemma 3','gemma 4','gemma ft','gpt 0','gpt 2','gpt 3','gpt 4', 'gpt ft']
            df.to_csv('RESULT/table/'+task+'.csv',index=False)
        log('ini global stats done') 
        
        # # ini global_res____________________________________________________________________________________
        # df_def = pd.DataFrame(columns=['date','model','repet','dataset','data','task', 'echec','time',
        #                                'ACC S','ACC T','ACC Q','F1 S','F1 T','F1 Q','ACC S STD',
        #                                'ACC T STD','ACC Q STD','F1 S STD','F1 T STD','F1 Q STD'])
        # df_def.to_csv('global_res.csv',index=False)
        
        # #ini res files to keep ____________________________________________________________________________________
        # models = ['Longformer','llama3.1','gpt-4o-mini','gpt-4o','llama3.1 FT sep.','llama3.1 FT tog.','GPT FT']
        # # for res in ['res_acc_type','res_acc_eff','res_acc_together','res_acc_segm',
        # #             'res_f1_type','res_f1_eff','res_f1_together','res_f1_segm',
        # #             'res_f1_wei_type','res_f1_wei_eff','res_f1_wei_together','res_f1_wei_segm']:
        # for res in ['res_acc_type_mean','res_acc_eff_mean','res_f1_type_mean','res_f1_eff_mean',
        #             'res_acc_type_std','res_acc_eff_std','res_f1_type_std','res_f1_eff_std']:
        #     if not os.path.isfile(res+'.csv'):
        #         df = pd.DataFrame(columns=['models','0','3','6','12','20'])
        #         df['models'] = models
        #         if res == 'res_acc_type_mean':
        #             df.loc[df['models']=='Longformer','0'] = 0.82
        #         if res == 'res_acc_eff_mean':
        #             df.loc[df['models']=='Longformer','0'] = 0.69
        #         if res == 'res_f1_type_mean':
        #             df.loc[df['models']=='Longformer','0'] = 0.71
        #         if res == 'res_f1_eff_mean':
        #             df.loc[df['models']=='Longformer','0'] = 0.51
        #         df.to_csv(res+'.csv',index=False)
        #         log(res +' csv file created.')

    def save_res_segm(STAT, mean_arg_count,args):
            df_stat, name_row = get_name_model_4_plot(args)
                
            # Find rows where 'model' 
            mask = df_stat['model'].str.contains(name_row, na=False)

            df_stat.loc[mask,'overlap_true'] = np.mean([STAT['mean_std_overlap'][f"mat{idx_repetition}"].loc['mean', 'with true arg'] for idx_repetition in range(0,args.run.nb_repetition)])
            df_stat.loc[mask,'overlap_pred'] = np.mean([STAT['mean_std_overlap'][f"mat{idx_repetition}"].loc['mean', 'with pred arg'] for idx_repetition in range(0,args.run.nb_repetition)]) 
            #df_stat.loc[mask,'missing_arg'] =  np.mean([STAT['mean_std_group_1'][f"mat{idx_repetition}"].loc['mean', 'missing'] for idx_repetition in range(0,args.run.nb_repetition)])
            df_stat.loc[mask,'missing_arg'] =  np.mean(mean_arg_count)

            df_stat.loc[mask,'added_arg'] = np.mean([STAT['mean_std_group_1'][f"mat{idx_repetition}"].loc['mean', 'added'] for idx_repetition in range(0,args.run.nb_repetition)])
            df_stat.loc[mask,'len'] = np.mean([STAT['mean_std_group_3'][f"mat{idx_repetition}"].loc['mean', 'length prediction'] for idx_repetition in range(0,args.run.nb_repetition)])
            
            df_stat.loc[mask,'overlap_true STD'] = np.std([STAT['mean_std_overlap'][f"mat{idx_repetition}"].loc['mean', 'with true arg'] for idx_repetition in range(0,args.run.nb_repetition)])
            df_stat.loc[mask,'overlap_pred STD'] = np.std([STAT['mean_std_overlap'][f"mat{idx_repetition}"].loc['mean', 'with pred arg'] for idx_repetition in range(0,args.run.nb_repetition)]) 
            #df_stat.loc[mask,'missing_arg STD'] =  np.std([STAT['mean_std_group_1'][f"mat{idx_repetition}"].loc['mean', 'missing'] for idx_repetition in range(0,args.run.nb_repetition)])
            df_stat.loc[mask,'missing_arg STD'] =  np.std(mean_arg_count)
            df_stat.loc[mask,'added_arg STD'] = np.std([STAT['mean_std_group_1'][f"mat{idx_repetition}"].loc['mean', 'added'] for idx_repetition in range(0,args.run.nb_repetition)])
            df_stat.loc[mask,'len STD'] = np.std([STAT['mean_std_group_3'][f"mat{idx_repetition}"].loc['mean', 'length prediction'] for idx_repetition in range(0,args.run.nb_repetition)])

            df_stat.to_csv('RESULT/table/'+args.agent.task_id+'.csv',index=False)
            
    def get_name_model_4_plot(args): #TODO to update and add question 
        #load resdataset
        df = pd.read_csv('RESULT/table/'+args.agent.task_id+'.csv')
        
        if args.model_id == 'longformer':
            name_row = 'longformer'
        elif args.model_id == 'qwen2.5':
            name_row = 'qwen'+' '+str(args.agent.nb_shot)
        elif args.model_id == 'gemma2':
            name_row = 'gemma'+' '+str(args.agent.nb_shot)
        elif 'llama' in args.model_id:
            name_row = 'llama'+' '+str(args.agent.nb_shot)
        elif args.model_id == 'gpt-4o-mini':
            name_row = 'gpt'+' '+str(args.agent.nb_shot)
        elif 'gem_' in args.model_id:
            name_row = 'gemma ft'
        elif 'll_fb' in args.model_id:
            name_row = 'llama ft'
        elif 'qw_fb' in args.model_id: 
            name_row = 'qwen ft'
        elif 'foundation' in args.model_id:
            name_row = 'gpt ft'
        else: 
            name_row = args.model_id
        return df, name_row

    def save_res(args,log,task_name,report,report_std,retry_count):

        df, name_row = get_name_model_4_plot(args)
            
        # Find rows where 'model' 
        mask = df['model'].str.contains(name_row, na=False)

        # Modify the data in the specific row(s)
        try:
            df.loc[mask,'name'] = args.name
        except:
            log.error_log("error name of the model doesn't exist in this table",'')
        try:
            df.loc[mask,'duration'] = args.stat.tot_duration
        except:
            df.loc[mask,'duration'] = sum(args.stat.tot_duration)/len(args.stat.tot_duration)
        try:    
            df.loc[mask,'fail'] = args.stat.failure_count
        except:
            df.loc[mask,'fail'] = sum(args.stat.failure_count)/len(args.stat.failure_count)
        df.loc[mask,'repet'] = args.run.nb_repetition
        df.loc[mask,'dataset'] = args.data.name
        df.loc[mask,'data'] = args.run.nb_select_data
        if isinstance(args.stat.failure_count, list):
            df.loc[mask,'echec'] = np.sum(args.stat.failure_count)
            df.loc[mask,'time'] = np.mean(args.stat.tot_duration)
            log('failure and time are arrays')
        else:
            df.loc[mask,'echec'] = args.stat.failure_count
            df.loc[mask,'time'] = args.stat.tot_duration
        df.loc[mask,'retry'] = retry_count
        
        try: #if the report has labels
            # Add conditional entries to the dictionary based on specific conditions
            if 'segm' in task_name:
                df.loc[mask,['ACC S']] = report.loc['ACC', 'f1-score']
                df.loc[mask,['F1 S']] = report.loc['F1 macro', 'f1-score']
                df.loc[mask,['ACC S STD']] = report_std.loc['ACC', 'f1-score']
                df.loc[mask,['F1 S STD']] = report_std.loc['F1 macro', 'f1-score']

            elif 'type' in task_name:
                df.loc[mask,['ACC T']] = report.loc['ACC', 'f1-score']
                df.loc[mask,['F1 T']] = report.loc['F1 macro', 'f1-score']
                df.loc[mask,['ACC T STD']] = report_std.loc['ACC', 'f1-score']
                df.loc[mask,['F1 T STD']] = report_std.loc['F1 macro', 'f1-score']
            elif 'eff' in task_name:
                df.loc[mask,['ACC Q']] = report.loc['ACC', 'f1-score']
                df.loc[mask,['F1 Q']] = report.loc['F1 macro', 'f1-score']
                df.loc[mask,['ACC Q STD']] = report_std.loc['ACC', 'f1-score']
                df.loc[mask,['F1 Q STD']] = report_std.loc['F1 macro', 'f1-score']
        
        except Exception as e:
            if 'segm' in task_name:
                df.loc[mask,['ACC S']] = report.iloc[-3][2]
                df.loc[mask,['F1 S']] = report.iloc[-2][2]
                df.loc[mask,['ACC S STD']] = report_std.iloc[-3][2]
                df.loc[mask,['F1 S STD']] = report_std.iloc[-2][2]
            elif 'type' in task_name:
                df.loc[mask,['ACC T']] = report.iloc[-3][2]
                df.loc[mask,['F1 T']] = report.iloc[-2][2]
                df.loc[mask,['ACC T STD']] = report_std.iloc[-3][2]
                df.loc[mask,['F1 T STD']] = report_std.iloc[-2][2]
                
            elif 'eff' in task_name:
                df.loc[mask,['ACC Q']] = report.iloc[-3][2]
                df.loc[mask,['F1 Q']] = report.iloc[-2][2]
                df.loc[mask,['ACC Q STD']] =report_std.iloc[-3][2]
                df.loc[mask,['F1 Q STD']]  = report_std.iloc[-2][2]
                
        # Save the modified DataFrame back to the CSV file
        df.to_csv('RESULT/table/'+args.agent.task_id+'.csv',index=False)
        log('save res done')

    models_name = ["Baseline", "Llama 0", "Llama ft", "Qwen 3", "Qwen ft", "Gemma 3","Gemma ft", "GPT 4o \n mini 3", "GPT ft"]
    # # all
    plot_all_F1()
    plot_tasks_F1()
    plot_S_stat()

    # for paper
    select_best_shot(llama_selec_id = 0, 
                     gpt_selec_id = 3,
                     qwen_selec_id = 3, # btw 3 or 4 
                     gemma_selec_id = 3 )

    plot_paper_T_Q(models_name)# T Q
    plot_paper_S(models_name) 
    plot_paper_overlap(models_name)
    plot_paper_retry(models_name)
    plot_paper_args(models_name)
    
    plot_paper_len(models_name)
    
    a=1
        

    def plot_all_F1():
        tasks = ["Q", "S__Q", "S__T_Q", "S__T", "S_T_Q", "T_Q", "T"]
        for id in ['S','T','Q']:
            data_list = []
            std_variants = ["STD", "std", f"F1 {id} STD", f"F1_{id}_STD"]  # Possible names for standard deviation

            for task in tasks:
                df = pd.read_csv(f'RESULT/table/{task}.csv')

                # Find the correct standard deviation column
                std_col = next((col for col in std_variants if col in df.columns), None)

                if f"F1 {id}" in df.columns and std_col and "model" in df.columns:
                    df_filtered = df[["model", f"F1 {id}", std_col]].dropna(subset=[f"F1 {id}"])
                    df_filtered.rename(columns={std_col: "STD"}, inplace=True)  # Normalize std column name
                    df_filtered["dataset"] = task  # Add dataset name
                    data_list.append(df_filtered)

            if data_list:
                df_combined = pd.concat(data_list, ignore_index=True)

                # Create x-axis labels combining model and dataset
                df_combined["x_label"] = df_combined["model"] + " (" + df_combined["dataset"] + ")"

                # Assign a fixed color to each dataset (ensuring consistency)
                dataset_palette = sns.color_palette("tab10", n_colors=len(tasks))
                dataset_colors = {task: color for task, color in zip(tasks, dataset_palette)}

                # Define a fixed model order
                model_order = ["longformer", "llama", "qwen", "gemma", "gpt"]

                def custom_sort_key(model_name):
                    for i, keyword in enumerate(model_order):
                        if keyword in model_name.lower():
                            return i
                    return len(model_order)  # Place other models at the end

                # Ensure consistent sorting by dataset and model
                df_combined["dataset"] = pd.Categorical(df_combined["dataset"], categories=tasks, ordered=True)
                df_combined["model"] = df_combined["model"].apply(lambda x: x.lower())  # Normalize case
                df_combined.sort_values(by=["dataset", "model"], key=lambda x: x.map(custom_sort_key), inplace=True)

                # Create plot
                plt.figure(figsize=(10, 7))
                plt.xticks(rotation=90)

                model_markers = {
                    "llama": "^",
                    "gemma": "o",
                    "gpt": "x",
                    "qwen": "s",
                }

                for dataset_name in tasks:  # Ensure datasets are plotted in the same order
                    subset = df_combined[df_combined["dataset"] == dataset_name]

                    if not subset.empty:
                        color = dataset_colors[dataset_name]  # Use fixed color

                        for model_name in subset["model"].unique():
                            model_subset = subset[subset["model"] == model_name]
                            marker = next((m for key, m in model_markers.items() if key in model_name), "o")

                            plt.errorbar(
                                model_subset["x_label"], model_subset[f"F1 {id}"], yerr=model_subset["STD"],
                                fmt=marker, color=color, label=dataset_name if model_name == subset["model"].iloc[0] else "", 
                                alpha=0.7, capsize=3, elinewidth=1
                            )

                        # Connect models with lines if they belong to the same dataset
                        for model_keyword in ["llama", "gemma", "gpt", "qwen"]:
                            subset_model = subset[subset["model"].str.contains(model_keyword, case=False, na=False)]
                            if not subset_model.empty:
                                plt.plot(subset_model["x_label"], subset_model[f"F1 {id}"], color=color, alpha=0.7)

                # Labels and title
                plt.xlabel("Model (Dataset)")
                plt.ylabel(f"F1 {id} Score")
                plt.title(f"F1 {id} Score Across Models and Setups with Standard Deviation")
                plt.legend(title="Dataset", bbox_to_anchor=(1.05, 1), loc='upper left')
                plt.tight_layout()
            else:
                df_combined = None  # Indicate that no valid data was found
            plt.savefig(f"RESULT/table/all_{id}.png")
            plt.show(block=False)
                
    def plot_S_stat():
        # ana S ############################################################################################################
        import numpy as np
        import matplotlib.pyplot as plt
        df = pd.read_csv(f'RESULT/table/S__T_Q.csv')
        import numpy as np
        import matplotlib.pyplot as plt

        # Filter necessary columns and drop NaN values
        df_filtered = df[['model', 'overlap_true', 'overlap_pred', 'missing_arg', 'added_arg', 'len',
                        'overlap_true STD', 'overlap_pred STD', 'missing_arg STD', 'added_arg STD', 'len STD']].dropna()

        # Convert standard deviation columns to numeric values
        std_columns = ['overlap_true STD', 'overlap_pred STD', 'missing_arg STD', 'added_arg STD', 'len STD']
        df_filtered[std_columns] = df_filtered[std_columns].apply(pd.to_numeric, errors='coerce')

        # Define colors for different models
        color_mapping = {
            "llama": "orange",
            "gemma": "blue",
            "qwen": "purple",
            "gpt": "green"
        }

        # Assign colors based on model names
        df_filtered['color'] = df_filtered['model'].apply(
            lambda x: next((color for key, color in color_mapping.items() if key in str(x).lower()), "gray"))

        # Get x locations for scatter plot
        x = np.arange(len(df_filtered['model']))

        # Create subplots
        fig, axes = plt.subplots(3, 1, figsize=(8, 10), sharex=True)

        # First subplot: overlap_true, overlap_pred
        axes[0].errorbar(x, df_filtered['overlap_true'], yerr=df_filtered['overlap_true STD'], fmt='o', 
                        color='blue', alpha=0.6, label='overlap_true')
        axes[0].errorbar(x, df_filtered['overlap_pred'], yerr=df_filtered['overlap_pred STD'], fmt='o', 
                        color='red', alpha=0.6, label='overlap_pred')
        axes[0].set_ylabel("Overlap Metrics")
        axes[0].legend()

        # Second subplot: missing_arg, added_arg
        axes[1].errorbar(x, df_filtered['missing_arg'], yerr=df_filtered['missing_arg STD'], fmt='o', 
                        color='blue', alpha=0.6, label='missing_arg')
        axes[1].errorbar(x, df_filtered['added_arg'], yerr=df_filtered['added_arg STD'], fmt='o', 
                        color='red', alpha=0.6, label='added_arg')
        axes[1].set_ylabel("Argument Errors")
        axes[1].legend()

        # Third subplot: len
        axes[2].errorbar(x, df_filtered['len'], yerr=df_filtered['len STD'], fmt='o', 
                        color='black', alpha=0.6, label='len')
        axes[2].set_ylabel("Length")
        axes[2].legend()
        axes[2].axhline(y=44.34, color='black', linestyle='-', linewidth=1, label='y=8.86')
        # Set model names as x-ticks
        axes[2].set_xticks(x)
        axes[2].set_xticklabels(df_filtered['model'], rotation=90)

        # Show plot
        plt.tight_layout()
        plt.savefig("RESULT/table/ana_S.png")
        plt.show(block=False)

    def select_best_shot(llama_selec_id, gpt_selec_id, qwen_selec_id, gemma_selec_id):
        tasks = ["Q", "S__Q", "S__T_Q", "S__T", "S_T_Q", "T_Q", "T"]
        data_list = []
        for task in tasks: 
            df = pd.read_csv(f'RESULT/table/{task}.csv')
            #df["model"][1] ="llama 0"
            #df.to_csv(f'RESULT/table/{task}.csv', index=False)
            selec_list = ['longformer', f'llama {llama_selec_id}', 'llama ft',
                        f'qwen {qwen_selec_id}', 'qwen ft',
                        f'gemma {gemma_selec_id}', 'gemma ft',
                            f'gpt {gpt_selec_id}', 'gpt ft']
            
            df_filtered = df[df["model"].isin(selec_list)]
            
            #save
            df_filtered.to_csv(f'RESULT/table/{task}_selec.csv', index=False)
                        
    def plot_tasks_F1():
        tasks = ['T', 'Q', 'T_Q', 'S__T', 'S__Q', 'S__T_Q', 'S_T_Q']
        metrics = ["F1 S", "F1 T", "F1 Q", "retry", "missing_arg"]
        for idx_task, task in enumerate(tasks):
            # Load the dataset
            df = pd.read_csv(f'RESULT/table/{task}.csv')

            # Categorize models into groups
            df["model_group"] = df["model"].apply(lambda x: 
                "Gemma" if "gemma" in x.lower() else 
                "Llama" if "llama" in x.lower() else
                "Qwen" if "qwen" in x.lower() else 
                "Longformer" if "longformer" in x.lower() else 
                "GPT" if "gpt" in x.lower() else "Other")

            # Filter out "Other" models
            filtered_df = df[df["model_group"] != "Other"]

            # Skip task if no valid data
            if filtered_df.empty:
                print(f"Skipping task {task} as there is no valid data.")
                continue

            valid_metrics = [metric for metric in metrics if metric in filtered_df.columns and not filtered_df[metric].dropna().empty]

            # Skip task if no valid metrics are available
            if not valid_metrics:
                print(f"Skipping task {task} as there are no valid metrics.")
                continue

            # Set up the figure
            fig, axes = plt.subplots(nrows=len(valid_metrics), ncols=1, figsize=(8, 10), sharex=True)
            fig.suptitle(task, fontsize=16, fontweight="bold")

            if len(valid_metrics) == 1:
                axes = [axes]  # Ensure `axes` is iterable when only one subplot

            for i, metric in enumerate(valid_metrics):
                ax = axes[i]
                metric_std = f"{metric} STD"

                if filtered_df[metric].dropna().empty:
                    print(f"Skipping metric {metric} for task {task} due to missing data.")
                    continue

                y_min = filtered_df[metric].min() * 0.9 if not filtered_df[metric].dropna().empty else None

                # Plot with error bars
                lineplot = sns.lineplot(
                    data=filtered_df, 
                    x="model", 
                    y=metric, 
                    hue="model_group", 
                    marker="o", 
                    markersize=5, 
                    ax=ax,
                    err_style="bars", 
                    err_kws={'capsize': 5} if metric_std in filtered_df.columns else None
                )
                
                # Get colors used in the plot
                lines = lineplot.get_lines()
                colors = {h.get_label(): h.get_color() for h in lineplot.legend_.legendHandles}
                
                # Add error bars manually if STD column exists
                if metric_std in filtered_df.columns:
                    for model_group in filtered_df["model_group"].unique():
                        subset = filtered_df[filtered_df["model_group"] == model_group]
                        ax.errorbar(
                            subset["model"], 
                            subset[metric], 
                            yerr=subset[metric_std], 
                            fmt='none',
                            ecolor=colors[model_group],
                            elinewidth=2,
                            capsize=5
                        )
                
                # Annotate with numbers
                for index, row in filtered_df.iterrows():
                    model_name = row["model"]
                    value = row[metric]
                    match = ''.join(filter(str.isdigit, model_name))
                    if match:
                        ax.text(index, value, match, fontsize=10, ha='center', va='bottom', fontweight='bold')

                # Add a horizontal line for Longformer
                longformer_avg_values = filtered_df[filtered_df["model_group"] == "Longformer"][valid_metrics].mean()
                if metric in longformer_avg_values and not np.isnan(longformer_avg_values[metric]):
                    longformer_y = longformer_avg_values[metric]
                    ax.axhline(y=longformer_y, color='black', linestyle='-', linewidth=1, alpha=0.8)

                if y_min is not None:
                    ax.set_ylim(bottom=y_min)

                ax.set_ylabel(metric, fontsize=12)
                ax.set_xlabel("Model" if i == len(valid_metrics) - 1 else "", fontsize=12)
                ax.tick_params(axis="x", rotation=45)
                ax.grid(True, linestyle="-", alpha=0.6)
                ax.set_title(f"{metric}", fontsize=14, fontweight="bold")
                ax.get_legend().remove()

            plt.tight_layout()
            plt.show(block=False)
            plt.savefig(f'RESULT/table/{task}.png')



        
    def plot_paper_T_Q(models_name):
    
        mesure_id= 'F1'
        for id in ['T','Q']:
            fig, ax = plt.subplots(figsize=(6,4))
            for id_S in ['','S__']:
                std_variants = ["STD", "std", f"F1 {id} STD", f"F1_{id}_STD"] 
                tasks = [f'{id_S}{id}',f'{id_S}T_Q']
                data_list = []
                for task in tasks:
                    #task = f'{id_S}{id}'
                    dfA = pd.read_csv(f'RESULT/table/{id_S}{id}_selec.csv')
                    dfB = pd.read_csv(f'RESULT/table/{id_S}T_Q_selec.csv')
                dfA['Set up'] = 'individual'
                dfB['Set up'] = 'joint'
                df = pd.concat([dfA, dfB], ignore_index=True)

                # ------------------------------------------------------------------------
                # 2) Pivot the data and order the rows (x-axis) as requested
                # ------------------------------------------------------------------------
                # We want the x-axis in this specific order:
                custom_order = ["longformer", "llama 0", "llama ft", "qwen 3", "qwen ft", "gemma 3","gemma ft", "gpt 3", "gpt ft"]

                pivot_f1  = df.pivot(index='model', columns='Set up', values=f'{mesure_id} {id}')
                pivot_std = df.pivot(index='model', columns='Set up', values=f'{mesure_id} {id} STD')

                # Reindex (row order) to match the custom list
                pivot_f1  = pivot_f1.reindex(custom_order)
                pivot_std = pivot_std.reindex(custom_order)

                models   = pivot_f1.index  # in the custom order
                datasets = pivot_f1.columns  # ['individual', 'joint']

                # ------------------------------------------------------------------------
                # 3) Define color by *model family*; same x for both datasets
                # ------------------------------------------------------------------------
                def get_model_color(id_S,ds):
                    if id_S == '':  
                        if ds == 'individual': return "lightpink"#"plum"
                        if ds == 'joint': return "lightsteelblue"#"green"#"lightgreen"
                    else:
                        if ds == 'individual': return "crimson"
                        if ds == 'joint': return "midnightblue"

                # 4) We'll place each model at integer positions on the x-axis
                x_positions = np.arange(len(models))



                # We can use different markers for 'individual' vs 'joint' so they’re distinguishable
                marker_map = {
                    'individual': '^',
                    'joint': 'o'
                }

                # ------------------------------------------------------------------------
                # Plot points + error bars
                # ------------------------------------------------------------------------
                for i, model in enumerate(models):
                    for ds in datasets: 
                        y_val  = pivot_f1.loc[model, ds] *100
                        y_err  = pivot_std.loc[model, ds]
                        color  = get_model_color(id_S,ds)
                        marker = marker_map[ds]
                        
                        ax.errorbar(
                            x_positions[i],  # same x for all datasets of this model
                            y_val,
                            yerr=y_err,
                            fmt=marker,
                            color=color,
                            capsize=1,  # Reduce cap size (previously 2)
                            capthick=0.8,  # Make caps thinner
                            elinewidth=0.8, 
                            #alpha=0.4 if id_S == '' else 1,  # reduce alpha for 'S' tasks
                            #label=ds if (i==0 and id_S == 'S__') else None ,
                            label=f"{ds[0:5]} {'gold' if id_S == '' else 'inferred'}" if i == 0 else None,

                            markeredgewidth=1 # add dataset legend label once
                        )

                # ------------------------------------------------------------------------
                # 5) Draw lines connecting "qwen 3" → "qwen ft" and "gpt 3" → "gpt ft"
                #    for *each* dataset separately
                # ------------------------------------------------------------------------
                pairs_to_connect = [("llama 0","llama ft"),("gemma 3","gemma ft"),("qwen 3", "qwen ft"), ("gpt 3", "gpt ft")]

                for (m1, m2) in pairs_to_connect:
                    i1, i2 = models.get_loc(m1), models.get_loc(m2)
                    x1, x2 = x_positions[i1], x_positions[i2]

                    # Draw a line per dataset so each dataset has its own line
                    for ds in datasets:
                        y1 = pivot_f1.loc[m1, ds]*100
                        y2 = pivot_f1.loc[m2, ds]*100
                        color = get_model_color('S__',ds)  # both are "qwen..." or "gpt...", so same color
                        ax.plot([x1, x2], [y1, y2], color=color, linestyle='-', alpha=0.4, linewidth=0.9)

            # end  for id_S in ['','S__']:        
            # ------------------------------------------------------------------------
            # 6) Final labeling and show
            # ------------------------------------------------------------------------
            ax.set_xticks(x_positions)
            ax.set_xticklabels(models_name, rotation=45, ha='right')
            ax.set_ylabel(f"Macro {mesure_id} {'Type' if id == 'T' else 'Quality'}", fontsize=12, fontweight='bold')
            ax.set_xlabel("Models", fontsize=12, fontweight='bold')

            ax.set_title("")
            # Make a legend that shows dataset markers
            ax.legend(title="")#, loc='best',)#frameon=False)
            ax.legend(loc="lower right", fontsize=8, markerscale=0.8, borderpad=0.3)
            plt.tight_layout()  # Indicate that no valid data was found
            #plt.savefig(f"RESULT/table/selec_{mesure_id}_{id_S}{id}.png")
            plt.savefig(f"RESULT/table/selec_{mesure_id}_all_{id}.png")
            #plt.savefig(f"RESULT/table/selec_{mesure_id}_all_{id}.eps", format="eps", dpi=300)   
            plt.show(block=False)
        plt.show(block=False)

    def plot_paper_S(models_name):
        fig, ax = plt.subplots(figsize=(5,3))
        df = pd.read_csv(f'RESULT/table/S__T_Q_selec.csv')
        df['Set up'] = ''
        # We want the x-axis in this specific order:
        custom_order = ["longformer", "llama 0", "llama ft", "qwen 3", "qwen ft", "gemma 3","gemma ft", "gpt 3", "gpt ft"]

        pivot_f1  = df.pivot(index='model', columns='Set up', values=f'F1 S')
        pivot_std = df.pivot(index='model', columns='Set up', values=f'F1 S STD')

        # Reindex (row order) to match the custom list
        pivot_f1  = pivot_f1.reindex(custom_order)
        pivot_std = pivot_std.reindex(custom_order)

        models   = pivot_f1.index  # in the custom order
        datasets = pivot_f1.columns  # ['individual', 'joint']

        # ------------------------------------------------------------------------
        # 3) Define color by *model family*; same x for both datasets
        # ------------------------------------------------------------------------
        def get_model_color(model_name: str) -> str:
            # Adjust as needed:
            m = model_name.lower()
            if "llama"   in m: return "gray"
            if "qwen"    in m: return "gray"
            if "gemma"   in m: return "gray"
            if "gpt"     in m: return "gray"
            if "longformer" in m: return "gray"
            return "black"  # fallback

        # 4) We'll place each model at integer positions on the x-axis
        x_positions = np.arange(len(models))
        # ------------------------------------------------------------------------
        # Plot points + error bars
        # ------------------------------------------------------------------------
        for i, model in enumerate(models):
            for ds in datasets: 
                y_val  = pivot_f1.loc[model, ds]*100
                y_err  = pivot_std.loc[model, ds]
                color  = get_model_color(model)
                
                ax.errorbar(
                    x_positions[i],  # same x for all datasets of this model
                    y_val,
                    fmt = '.',
                    yerr=y_err,
                    color=color,
                    capsize=1,
                    markersize=9,
                    label=ds if (i==0) else None,markeredgewidth=1.4 # add dataset legend label once
                )

        # ------------------------------------------------------------------------
        # 5) Draw lines connecting "qwen 3" → "qwen ft" and "gpt 3" → "gpt ft"
        #    for *each* dataset separately
        # ------------------------------------------------------------------------
        pairs_to_connect = [("llama 0","llama ft"),("gemma 3","gemma ft"),("qwen 3", "qwen ft"), ("gpt 3", "gpt ft")]

        for (m1, m2) in pairs_to_connect:
            i1, i2 = models.get_loc(m1), models.get_loc(m2)
            x1, x2 = x_positions[i1], x_positions[i2]

            # Draw a line per dataset so each dataset has its own line
            for ds in datasets:
                y1 = pivot_f1.loc[m1, ds]*100
                y2 = pivot_f1.loc[m2, ds]*100
                color = get_model_color(m1)  # both are "qwen..." or "gpt...", so same color
                ax.plot([x1, x2], [y1, y2], color=color, linestyle='-', alpha=0.5, linewidth=1)

        # ------------------------------------------------------------------------
        # 6) Final labeling and show
        # ------------------------------------------------------------------------
        ax.set_xticks(x_positions)
        ax.set_yticklabels(ax.get_yticklabels(), fontsize=10)  
        ax.set_xticklabels(models_name, rotation=45, ha='right',fontsize=10,)
        ax.set_ylabel(f"Macro F1 \n Segmentation", fontsize=11, fontweight='bold')
        ax.set_title("")
        ax.set_xlabel("Models", fontsize=11, fontweight='bold')
        fig.canvas.manager.set_window_title("F1 S")
        plt.tight_layout()  # Indicate that no valid data was found
        plt.savefig(f"RESULT/table/selec_F1_S.png",format="png", dpi=600, bbox_inches="tight")
        
        #plt.savefig("RESULT/table/selec_F1_S.eps", format="eps", dpi=300)
        
        
        
    def plot_paper_overlap(models_name):
        fig, ax = plt.subplots(figsize=(5,3))
        df = pd.read_csv('RESULT/table/S__T_Q_selec.csv', index_col=1)
        df = df[~df.index.duplicated(keep='first')]

        # Define order
        custom_order = [
            "longformer", "llama 0", "llama ft", "qwen 3", "qwen ft",
            "gemma 3", "gemma ft", "gpt 3", "gpt ft"
        ]

        # Reorder DataFrame to match the order
        valid_models = [m for m in custom_order if m in df.index]
        df = df.loc[valid_models]
        models = df.index

        # Define color function
        def get_model_color(model_name: str) -> str:
            m = model_name.lower()
            return "royalblue" if "overlap_pred" in m else "forestgreen"

        # Set x positions
        x_positions = np.arange(len(models))

        marker_map = {
            'overlap_pred': '.',  # Changed from '.' to 'o' for bigger marker
            'overlap_true': '.'   # Square marker for variation
        }
        label_map = {
            'overlap_pred': 'with prediction',
            'overlap_true': 'with gold'
        }

        # Plot points + error bars
        for id_col in ['overlap_pred', 'overlap_true']:
            for i, model in enumerate(models):
                y_val = df.loc[model, id_col]
                y_err = df.loc[model, f"{id_col} STD"]
                color = get_model_color(id_col)
                marker = marker_map[id_col]

                ax.errorbar(
                    x_positions[i],
                    y_val,
                    yerr=y_err,
                    color=color,
                    marker=marker,        # Use marker explicitly instead of fmt
                    markersize=9,         # Increase marker size
                    markeredgewidth=1,  # Make marker edges thicker
                    capsize=1,            # Increase cap size to separate from marker
                    capthick=1,         # Thicker caps
                    elinewidth=1,       # Thicker error bars
                    label=label_map[id_col] if i==0 else None  # Add legend only once
                )

        # Connect pairs with lines
        pairs_to_connect = [
            ("llama 0", "llama ft"),
            ("gemma 3", "gemma ft"),
            ("qwen 3",  "qwen ft"),
            ("gpt 3",   "gpt ft")
        ]

        for (m1, m2) in pairs_to_connect:
            if m1 in models and m2 in models:
                i1, i2 = models.get_loc(m1), models.get_loc(m2)
                x1, x2 = x_positions[i1], x_positions[i2]

                for id_col in ['overlap_pred', 'overlap_true']:
                    y1 = df.loc[m1, id_col]
                    y2 = df.loc[m2, id_col]
                    color = get_model_color(id_col)
                    ax.plot([x1, x2], [y1, y2], color=color, linestyle='-', alpha=0.5, linewidth=1)

        # Labeling + show/save
        ax.set_xticks(x_positions)
        ax.set_xticklabels(models_name, rotation=45, ha='right', fontsize=10)
        ax.set_ylabel("Overlap ( % )", fontsize=11, fontweight='bold')
        ax.set_ylim(80, 100)
        ax.set_xlabel("Models", fontsize=11, fontweight='bold')
        ax.legend(loc="lower right", fontsize=8, markerscale=0.8, borderpad=0.3)
        plt.tight_layout()
        plt.savefig("RESULT/table/selec_overlap.png", format="png", dpi=600, bbox_inches="tight")
        plt.show(block=False)
        
        
        
        

    def plot_paper_retry(models_name):
        #models_name = models_name[1:]
        # Load data
        df = pd.read_csv('RESULT/table/S__T_Q_selec.csv', index_col=1)
        df = df[~df.index.duplicated(keep='first')]
        #df = df.drop(["longformer", "gpt 3", "gpt ft"], errors='ignore')
        # Define order
        custom_order = [
            "longformer", "llama 0", "llama ft", "qwen 3", "qwen ft",
            "gemma 3", "gemma ft", "gpt 3", "gpt ft"
        ]

        # Reorder DataFrame to match the order
        valid_models = [m for m in custom_order if m in df.index]
        df = df.loc[valid_models]
        models = df.index

        # Set x positions
        x_positions = np.arange(len(models))
        bar_width = 0.4  # Bar width

        # Create figure and twin axes
        fig, ax1 = plt.subplots(figsize=(5, 3))
        ax2 = ax1.twinx()  # Secondary y-axis for retries

        # Plot data as bars
        ax1.bar(
            x_positions - bar_width/2, df['fail'], width=bar_width,
            color="forestgreen", label="# of failure"
        )
        ax2.bar(
            x_positions + bar_width/2, df['retry'], width=bar_width,
            color="royalblue", label="# of repetition", alpha=0.7
        )

        # Customize axes
        ax1.set_xticks(x_positions)
        ax1.set_xticklabels(models_name, rotation=45, ha='right', fontsize=10)

        ax1.set_ylabel("Count failures", fontsize=11, fontweight='bold', color="forestgreen")
        ax2.set_ylabel("Count retries", fontsize=11, fontweight='bold', color="royalblue")

        #ax1.set_ylim(80, 100)
        ax2.set_ylim(0, df['retry'].max() * 1.2)  # Adjust retry scale dynamically

        ax1.set_xlabel("Models", fontsize=11, fontweight='bold')

        # Add legends
        # ax1.legend(loc="upper left", fontsize=8, borderpad=0.3)
        # ax2.legend(loc="upper right", fontsize=8, borderpad=0.3)

        plt.tight_layout()
        plt.savefig("RESULT/table/selec_retry.png", format="png", dpi=600, bbox_inches="tight")
        plt.show(block=False)


    def plot_paper_args(models_name):
        fig, ax = plt.subplots(figsize=(5,3))
        # ------------------------------------------------------------------------
        # 1) Read CSV and remove duplicates in the index
        # ------------------------------------------------------------------------
        df = pd.read_csv('RESULT/table/S__T_Q_selec.csv', index_col=1)
        df = df[~df.index.duplicated(keep='first')]

        # ------------------------------------------------------------------------
        # 2) Define the order you want on the x-axis
        # ------------------------------------------------------------------------
        custom_order = [
            "longformer", "llama 0", "llama ft", "qwen 3", "qwen ft",
            "gemma 3", "gemma ft", "gpt 3", "gpt ft"
        ]

        # ------------------------------------------------------------------------
        # 3) Keep only the models that exist in your DataFrame
        #    and reorder them. This will skip any missing ones.
        # ------------------------------------------------------------------------
        valid_models = [m for m in custom_order if m in df.index]
        df = df.loc[valid_models]  # keeps only these rows, in that order

        # If you want to see what's in df after filtering:
        # print(df)

        models = df.index

        # ------------------------------------------------------------------------
        # 4) Define a function for color by model family
        # ------------------------------------------------------------------------
        def get_model_color(model_name: str) -> str:
            m = model_name.lower()
            return "royalblue" if "missing_arg" in m else "forestgreen"
        # ------------------------------------------------------------------------
        # 5) Set up the figure
        # ------------------------------------------------------------------------
        x_positions = np.arange(len(models))

        marker_map = {
            'missing_arg': '.',
            'added_arg': 'o'
        }

        # ------------------------------------------------------------------------
        # 6) Plot points + error bars for each dataset
        # ------------------------------------------------------------------------
        for id_col in ['missing_arg']:#, 'overlap_true']:
            for i, model in enumerate(models):
                y_val = df.loc[model, id_col]
                y_err = df.loc[model, f"{id_col} STD"]
                color = get_model_color(id_col)
                marker = marker_map[id_col]

                ax.errorbar(
                    x_positions[i],
                    y_val,
                    yerr=y_err,
                    color=color,
                    marker=marker,        # Use marker explicitly instead of fmt
                    markersize=9,         # Increase marker size
                    markeredgewidth=1,  # Make marker edges thicker
                    capsize=1,            # Increase cap size to separate from marker
                    capthick=1,         # Thicker caps
                    elinewidth=1,       # Thicker error bars
                    #label=label_map[id_col] if i==0 else None  # Add legend only once
                )


        # ------------------------------------------------------------------------
        # 7) Draw lines connecting pairs
        # ------------------------------------------------------------------------
        pairs_to_connect = [
            ("llama 0", "llama ft"),
            ("gemma 3", "gemma ft"),
            ("qwen 3",  "qwen ft"),
            ("gpt 3",   "gpt ft")
        ]

        for (m1, m2) in pairs_to_connect:
            # Check that both m1, m2 actually exist in your filtered df
            if m1 in models and m2 in models:
                i1, i2 = models.get_loc(m1), models.get_loc(m2)
                x1, x2 = x_positions[i1], x_positions[i2]

                for id_col in ['missing_arg']:#, 'added_arg']:
                    y1 = df.loc[m1, id_col]
                    y2 = df.loc[m2, id_col]
                    color = get_model_color(id_col)
                    ax.plot([x1, x2], [y1, y2], color=color, linestyle='-', alpha=0.5, linewidth=1)
                    
            # Mean and Standard Deviation
        mean_value = 8.857
        std_dev = 3.505

        # X-axis range (match your existing plot limits)
        ax.set_xlim(-0.5, len(models) - 0.5)  # Ensures full width coverage
        x_range = np.array(ax.get_xlim())  # Get current x-axis limits

        # Plot the horizontal line
        ax.axhline(y=mean_value, color='black', linestyle='-', linewidth=1.2, alpha=0.8)

        # Add shaded region for ±1 standard deviation
        ax.fill_between(
            x_range, 
            mean_value - std_dev, mean_value + std_dev, 
            color='royalblue', alpha=0.22  # Adjust alpha for transparency
        )
        # ------------------------------------------------------------------------
        # 8) Final labeling + show/save
        # ------------------------------------------------------------------------
        ax.set_xticks(x_positions)
        ax.set_xticklabels(models_name, rotation=45, ha='right', fontsize=10)
        ax.set_ylabel("Number of arguments",fontsize=11, fontweight='bold')
        ax.set_xlabel("Models", fontsize=11, fontweight='bold')
        plt.tight_layout()
        plt.savefig("RESULT/table/selec_args.png")
        plt.show(block=False)
        
        
    def plot_paper_len(models_name):
        fig, ax = plt.subplots(figsize=(5,3))
        # ------------------------------------------------------------------------
        # 1) Read CSV and remove duplicates in the index
        # ------------------------------------------------------------------------
        df = pd.read_csv('RESULT/table/S__T_Q_selec.csv', index_col=1)
        df = df[~df.index.duplicated(keep='first')]

        # ------------------------------------------------------------------------
        # 2) Define the order you want on the x-axis
        # ------------------------------------------------------------------------
        custom_order = [
            "longformer", "llama 0", "llama ft", "qwen 3", "qwen ft",
            "gemma 3", "gemma ft", "gpt 3", "gpt ft"
        ]

        # ------------------------------------------------------------------------
        # 3) Keep only the models that exist in your DataFrame
        #    and reorder them. This will skip any missing ones.
        # ------------------------------------------------------------------------
        valid_models = [m for m in custom_order if m in df.index]
        df = df.loc[valid_models]  # keeps only these rows, in that order

        # If you want to see what's in df after filtering:
        # print(df)

        models = df.index

        # ------------------------------------------------------------------------
        # 4) Define a function for color by model family
        # ------------------------------------------------------------------------
        def get_model_color(model_name: str) -> str:
            m = model_name.lower()
            return "royalblue" if "missing_arg" in m else "forestgreen"
        # ------------------------------------------------------------------------
        # 5) Set up the figure
        # ------------------------------------------------------------------------
        x_positions = np.arange(len(models))

        marker_map = {
            'len': '.',
            'added_arg': 'o'
        }

        # ------------------------------------------------------------------------
        # 6) Plot points + error bars for each dataset
        # ------------------------------------------------------------------------
        for id_col in ['len']:#, 'overlap_true']:
            for i, model in enumerate(models):
                y_val = df.loc[model, id_col]
                y_err = df.loc[model, f"{id_col} STD"]
                color = get_model_color(id_col)
                marker = marker_map[id_col]

                ax.errorbar(
                    x_positions[i],
                    y_val,
                    yerr=y_err,
                    color=color,
                    marker=marker,        # Use marker explicitly instead of fmt
                    markersize=9,         # Increase marker size
                    markeredgewidth=1,  # Make marker edges thicker
                    capsize=1,            # Increase cap size to separate from marker
                    capthick=1,         # Thicker caps
                    elinewidth=1,       # Thicker error bars
                    #label=label_map[id_col] if i==0 else None  # Add legend only once
                )


        # ------------------------------------------------------------------------
        # 7) Draw lines connecting pairs
        # ------------------------------------------------------------------------
        pairs_to_connect = [
            ("llama 0", "llama ft"),
            ("gemma 3", "gemma ft"),
            ("qwen 3",  "qwen ft"),
            ("gpt 3",   "gpt ft")
        ]

        for (m1, m2) in pairs_to_connect:
            # Check that both m1, m2 actually exist in your filtered df
            if m1 in models and m2 in models:
                i1, i2 = models.get_loc(m1), models.get_loc(m2)
                x1, x2 = x_positions[i1], x_positions[i2]

                for id_col in ['len']:#, 'added_arg']:
                    y1 = df.loc[m1, id_col]
                    y2 = df.loc[m2, id_col]
                    color = get_model_color(id_col)
                    ax.plot([x1, x2], [y1, y2], color=color, linestyle='-', alpha=0.5, linewidth=1)
                    
            # Mean and Standard Deviation
        mean_value = 44.34222581514417
        std_dev = 46.05053687454158

        # X-axis range (match your existing plot limits)
        ax.set_xlim(-0.5, len(models) - 0.5)  # Ensures full width coverage
        x_range = np.array(ax.get_xlim())  # Get current x-axis limits

        # Plot the horizontal line
        ax.axhline(y=mean_value, color='black', linestyle='-', linewidth=1.2, alpha=0.8)

        # Add shaded region for ±1 standard deviation
        ax.fill_between(
            x_range, 
            mean_value - std_dev, mean_value + std_dev, 
            color='royalblue', alpha=0.22  # Adjust alpha for transparency
        )
        # ------------------------------------------------------------------------
        # 8) Final labeling + show/save
        # ------------------------------------------------------------------------
        ax.set_xticks(x_positions)
        ax.set_xticklabels(models_name, rotation=45, ha='right', fontsize=10)
        ax.set_ylabel("Number of tokens",fontsize=11, fontweight='bold')
        ax.set_xlabel("Models", fontsize=11, fontweight='bold')
        plt.tight_layout()
        plt.savefig("RESULT/table/selec_tokens.png")
        plt.show(block=False)


    def plot_paper_few_shots(models_name):
        tasks = ['T', 'Q', 'T_Q', 'S__T', 'S__Q', 'S__T_Q']
        metrics = [ "F1 T", "F1 Q"]
        for idx_task, task in enumerate(tasks):
            # Load the dataset
            df = pd.read_csv(f'RESULT/table/{task}.csv')

            # Categorize models into groups
            df["model_group"] = df["model"].apply(lambda x: 
                "Gemma" if "gemma" in x.lower() else 
                "Llama" if "llama" in x.lower() else
                "Qwen" if "qwen" in x.lower() else 
                "Encoder" if "longformer" in x.lower() else 
                "GPT" if "gpt" in x.lower() else "Other")

            # Filter out "Other" models
            filtered_df = df[df["model_group"] != "Other"]

            # Skip task if no valid data
            if filtered_df.empty:
                print(f"Skipping task {task} as there is no valid data.")
                continue

            valid_metrics = [metric for metric in metrics if metric in filtered_df.columns and not filtered_df[metric].dropna().empty]

            # Skip task if no valid metrics are available
            if not valid_metrics:
                print(f"Skipping task {task} as there are no valid metrics.")
                continue

            # Set up the figure
            fig, axes = plt.subplots(nrows=len(valid_metrics), ncols=1, figsize=(4, 6), sharex=True)
            fig.suptitle(task, fontsize=16, fontweight="bold")

            if len(valid_metrics) == 1:
                axes = [axes]  # Ensure `axes` is iterable when only one subplot

            for i, metric in enumerate(valid_metrics):
                ax = axes[i]
                metric_std = f"{metric} STD"

                if filtered_df[metric].dropna().empty:
                    print(f"Skipping metric {metric} for task {task} due to missing data.")
                    continue

                y_min = filtered_df[metric].min() * 0.9 if not filtered_df[metric].dropna().empty else None

                # Plot with error bars
                lineplot = sns.lineplot(
                    data=filtered_df, 
                    x="model", 
                    y=metric, 
                    hue="model_group", 
                    marker="o", 
                    markersize=5, 
                    ax=ax,
                    err_style="bars", 
                    err_kws={'capsize': 3} if metric_std in filtered_df.columns else None
                )
                
                # Get colors used in the plot
                lines = lineplot.get_lines()
                colors = {h.get_label(): h.get_color() for h in lineplot.legend_.legendHandles}
                
                # Add error bars manually if STD column exists
                if metric_std in filtered_df.columns:
                    for model_group in filtered_df["model_group"].unique():
                        subset = filtered_df[filtered_df["model_group"] == model_group]
                        ax.errorbar(
                            subset["model"], 
                            subset[metric], 
                            yerr=subset[metric_std], 
                            fmt='none',
                            ecolor=colors[model_group],
                            elinewidth=2,
                            capsize=5
                        )
                
                # # Annotate with numbers
                # for index, row in filtered_df.iterrows():
                #     model_name = row["model"]
                #     value = row[metric]
                #     match = ''.join(filter(str.isdigit, model_name))
                #     if match:
                #         ax.text(index, value, match, fontsize=10, ha='center', va='bottom', fontweight='bold')

                # Add a horizontal line for Longformer
                longformer_avg_values = filtered_df[filtered_df["model_group"] == "Encoder"][valid_metrics].mean()
                if metric in longformer_avg_values and not np.isnan(longformer_avg_values[metric]):
                    longformer_y = longformer_avg_values[metric]
                    ax.axhline(y=longformer_y, color='black', linestyle='-', linewidth=1, alpha=0.8)

                if y_min is not None:
                    ax.set_ylim(bottom=y_min)

                ax.set_ylabel(metric, fontsize=12)
                ax.set_xlabel("Models" if i == len(valid_metrics) - 1 else "", fontsize=12)
                ax.tick_params(axis="x", rotation=45)
                ax.set_title(f"{metric}", fontsize=14, fontweight="bold")
                ax.get_legend().remove()

                plt.tight_layout()
                plt.show(block=False)
                plt.savefig(f'RESULT/table/selec_shot_{task}.png')
            
def main(args):
    #plot_overall_res() 
    if args.AM_bool:
        #plot_res_overall_AM()
        name_table = 'res_'#+args.run.spe_setting_name#gene_choice 
        table = store_res_table_SQ(args,name_table)
        plot_rand_bool = True
        plot_overall_AM(table,name_table, plot_rand_bool)
    else:
        
        name_table = 'res_'#+args.spe_setting_name#gene_choice 
        table = store_res_table_SQ(args,name_table)
        plot_rand_bool = True
        plot_overall_SQ(table,name_table,plot_rand_bool)    

#################################################util fct#####################################################################
def rename_model(model_name):
    if model_name == 'qwen2.5':
        new_model_name = 'qwen'
    elif model_name == 'gemma2':
        new_model_name = 'gem'
    elif 'gemma3'in model_name:
        new_model_name = 'gem3'
    elif 'llama' in model_name:
        new_model_name = 'll'
    elif model_name == 'gpt-4o-mini':
        new_model_name = 'gptm'
    elif model_name == 'gpt-4o':
        new_model_name = 'gpt'
    elif 'gem_' in model_name:
        new_model_name = 'gem ft'
    elif 'deepseek' in model_name:
        new_model_name = 'deep'
    elif 'sq_ll' in model_name:
        new_model_name = 'llama ft'
    elif 'foundation' in model_name:
        new_model_name = 'gpt ft'
    else: 
        new_model_name = model_name
    return new_model_name 

def set_run_name(args, name_table):
    #choice which run to plot
    if name_table == 'gene_choice': #plot the run with diff generation and choice model
        model_name = args.agent.task_id + rename_model(args.agent.model.C)
        if 'C' in args.agent.task_id:
            model_name = model_name + '_'+ rename_model(args.agent.model.C)
    elif 'quest' in name_table: # with the same gene model plot run that ana diff gene and choice with and without sch and ana number of question 
        model_name = args.agent.task_id + rename_model(args.agent.model.C)+ str(args.agent.nb_questions)
    elif 'res' in name_table:
        model_name = args.agent.task_id +args.run.spe_setting_name[0]+ rename_model(args.agent.model.C) + str(args.agent.nb_questions)    


    return model_name


def sort_models(df, name_table):
    prefix_order = sorted(['G_C','H_C','E_C', 'G_H_C', 'G_E_C', ], key=lambda x: -len(x))
    if name_table == 'gene_choice':
        suffix_order = sorted([
            'll_ll', 'll_gem', 'll_gem3','gpt_gpt,'
            'gem_ll', 'gem_gem', 'gem_gem3',
            'gem3_ll', 'gem3_gem', 'gem3_gem3',
        ], key=lambda x: -len(x))
    else:
        prefix_order = ['G_C', 'H_C', 'E_C', 'G_H_C', 'G_E_C']  # Exact order as specified
        suffix_order = ['gem4','gem6', 'gem8', 'gem10','gem12','gem36', 'gem38', 'gem310', 'gpt_gpt']  # Exact order as specified
        middle_order = ['no_sch','temp', 'redund','all']
        
    def sort_key(s):
        # Find prefix position (lower index = higher priority)
        prefix_idx = len(prefix_order)
        for i, prefix in enumerate(prefix_order):
            if s.startswith(prefix):
                prefix_idx = i
                break

        # Find middle pattern position (lower index = higher priority)
        middle_idx = len(middle_order)
        for k, middle in enumerate(middle_order):
            if middle in s:
                middle_idx = k
                break

        # Find suffix position (lower index = higher priority)
        suffix_idx = len(suffix_order)
        for j, suffix in enumerate(suffix_order):
            if s.endswith(suffix):
                suffix_idx = j
                break

        return (prefix_idx, middle_idx, suffix_idx, s)


    # Sort the models using the custom key
    desired_order = sorted(df['model'], key=sort_key)
    
    # Reindex the dataframe based on the sorted order
    # df = df.set_index('model').reindex(desired_order).reset_index()
    return df
############################################################ end util fct#####################################################################

def store_res_table_SQ(args,name_table):
    # ini table of global stats
    df_stat_selected = pd.DataFrame(columns=['name','model'])
    
    for idx, name in enumerate(args.name_list):
        print('\033[35m OVERALL ANALYSIS OF: '+name + ':      '+ str(idx+1)+'/'+str(len(args.name_list))+'\033[0m')
        
        # 1. Load args of this run and set the dir_save if needed___________________________________________________________
        name = name.replace("/", "_")
        name = name.replace(':','_')
        path = search_folder(name,"RESULT")
        try:
            with open (path+"/args"+name+".pkl",'rb') as f:
                # with open ('RESULT/keep/'+name +"/args"+name+".pkl",'rb') as f:
                args = pickle.load(f) 
                if 'keep' in path:
                    args.run.dir_save = './RESULT/keep/'+  args.data.name + '/'+args.model_id.replace('/','_') +'/'+ args.name +'/' #TODO generalised
                args.run.id.show = args.run.id.show
                if args.run.nb_select_data<60: #except run with less than 79 data
                    print('\033[35m not enough data'+name+'\033[0m')
                    continue
        except:
            print('\033[35m no file '+name+'\033[0m')
            continue 
        
        #2. write in the overall table the res of this run________________________________________________________
        # load data
        try:
            if args.data.name == 'SQ':
                try:
                    df_stat =  pd.read_csv(args.run.dir_save+args.name+'_SQ_stat'+'.csv')
                except:
                    df_stat =  pd.read_csv(args.run.dir_save+args.name+'_SQ_stat_0'+'.csv')
                # end of try
                
                df_stat['Q'] = args.agent.nb_questions*len(df_stat)
                if  type(args.run.spe_setting_name) != list:
                    args.run.spe_setting_name = [args.run.spe_setting_name]
                df_stat.to_csv(args.run.dir_save+args.name+'_SQ_stat'+'.csv',index=False)
            
            else:
                df_stat =  pd.read_csv(args.run.dir_save+args.name+'_stat'+'.csv')

            df_stat = df_stat.mean(axis=0, numeric_only=True)
            df_stat['name'] = args.name
            df_stat['spe'] = args.run.spe_setting_name[0]
            df_stat['task'] = args.agent.task_id
            df_stat['model'] = set_run_name(args, name_table)
            #set the name of the model according to what we want to ana
            
            #store res in overall table
            df_stat_selected = pd.concat([df_stat_selected, df_stat.to_frame().T], ignore_index=True)
    
            df_stat_selected.to_csv(f'RESULT/table/{name_table}.csv',index=False)
        except:
            print('\033[35m no file '+name+'\033[0m')
            continue
    # end for idx, name in enumerate(args.name_list):
    
    #3. Store the overall table with the res of all the runs________________________________________________________            
    df_stat_selected.to_csv(f'RESULT/table/{name_table}.csv',index=False)

    return df_stat_selected

def plot_overall_SQ(df,name_table, plot_rand_bool):
    # Load data, order them, and define columns to plot
    #df = df[~df['name'].str.contains('no_sch', na=False)]

    #df = df.drop_duplicates(subset=['model'], keep='first')
    
    # import scipy.cluster.hierarchy as sch
    # linkage = sch.linkage(sch.distance.pdist(correlation_matrix), method='average')

    # # Step 3: Reorder the correlation matrix
    # # Get the order of variables based on the hierarchical clustering
    # dendro = sch.dendrogram(linkage, no_plot=True)
    # dendro_idx = np.arange(0, len(dendro['ivl']))

    # # Create a new DataFrame ordered by the clustering
    # corr_reordered = correlation_matrix.iloc[dendro_idx, :]
    # corr_reordered = corr_reordered.iloc[:, dendro_idx]

    # # Step 4: Visualize the reordered correlation matrix
    # plt.figure(figsize=(10, 8))
    # sns.heatmap(corr_reordered, annot=True, fmt=".2f", cmap='coolwarm')
    # plt.title('Reordered Correlation Matrix')
    # plt.show()
    df = sort_models(df, name_table)
    df.index = df['model']
    df_to_plot = df
    df_to_plot= df_to_plot.apply(pd.to_numeric, errors='coerce')
    df_to_plot = df_to_plot.drop(columns=[col for col in df_to_plot.columns if df_to_plot[col].dropna().eq(0).all()])
    df_to_plot = df_to_plot.drop(columns=[col for col in df_to_plot.columns if 'std' in col])
    correlation_matrix = df_to_plot.corr(numeric_only=True)
    correlation_matrix.to_csv(f"RESULT/table/{name_table}cor_mat.csv")
    plt.figure(figsize=(12, 10))
    sns.heatmap(correlation_matrix, annot=False, cmap='PRGn', vmin=-1, vmax=1)
    plt.xticks(ticks=np.arange(len(correlation_matrix.columns)), labels=correlation_matrix.columns, rotation=90, fontsize=8)
    plt.yticks(ticks=np.arange(len(correlation_matrix.index)), labels=correlation_matrix.index, fontsize=8)
    plt.title("Correlation Matrix", fontsize=16)
    plt.xticks( fontsize=8)
    plt.yticks(rotation=0, fontsize=8)
    plt.tight_layout()
    plt.savefig(f"RESULT/table/{name_table}cor_mat.png")
    plt.show(block=False)
        # df_to_plot = df['Useful', 'Unhelpful', 'Invalid', 'not_able_to_evaluate', 'Useful_rand', 'useful_reached_rand_mean',
        #     'useful_before_rand_mean', 'unhelpful_before_rand_mean',
        #     'invalid_before_rand_mean', 'not_able_before_rand_mean',
        #     'useful_reached_llm_mean', 'useful_before_llm_mean',
        #     'unhelpful_before_llm_mean', 'invalid_before_llm_mean',
        #     'not_able_before_llm_mean',  
        #         'Q', 'task', 'useful_reached_sch_mean',]
        #     'useful_before_sch_mean', 'unhelpful_before_sch_mean',
        #     'invalid_before_sch_mean', 'not_able_before_sch_mean', 'perc_sch_chosen', 'diff_rand','duplicated_perf_final_mean',
        #     'useful_reached_final_mean', 'useful_before_final_mean', 'nb_cluster_final_mean',
        #     'mean_simi_final_mean', 'size_average_final_mean',
        #     'duplicated_perf_rand_mean', 'nb_cluster_rand_mean',
        #     'mean_simi_rand_mean', 'size_average_rand_mean',
        #     'duplicated_perf_sch_mean', 'nb_cluster_sch_mean', 'mean_simi_sch_mean',
        #     'size_average_sch_mean', 'duplicated_perf_llm_mean',
        #     'nb_cluster_llm_mean', 'mean_simi_llm_mean', 'size_average_llm_mean']

        # ['Useful', 'Unhelpful', 'Invalid', 'not_able_to_evaluate', 'Useful_rand',
        #     'Unhelpful_rand', 'Invalid_rand', 'not_able_to_evaluate_rand',
        #     'duration', 'fail', 'useful_reached_rand_mean',
        #     'useful_before_rand_mean', 'unhelpful_before_rand_mean',
        #     'invalid_before_rand_mean', 'not_able_before_rand_mean',
        #     'useful_reached_llm_mean', 'useful_before_llm_mean',
        #     'unhelpful_before_llm_mean', 'invalid_before_llm_mean',
        #     'not_able_before_llm_mean', 'z_test', 'mcnemar_test', 'useful_1',
        #     'useful_2', 'useful_3', 'unhelpful_1', 'unhelpful_2', 'unhelpful_3',
        #     'invalid_1', 'invalid_2', 'invalid_3', 'no_able_1', 'no_able_2',
        #     'no_able_3', 'kind_sch_1', 'kind_sch_2', 'kind_sch_3',
        #     'Useful_after_llm', 'Unhelpful_after_llm', 'Invalid_after_llm',
        #     'not_able_after_llm', 'Q', 'task', 'useful_reached_sch_mean',
        #     'useful_before_sch_mean', 'unhelpful_before_sch_mean',
        #     'invalid_before_sch_mean', 'not_able_before_sch_mean',
        #     'mcnemar_test_llm_sch', 'perc_sch_chosen', 'diff_rand',
        #     'Useful_after_sch', 'Unhelpful_after_sch', 'Invalid_after_sch',
        #     'not_able_after_sch', 'duplicated_perf_final_mean',
        #     'useful_reached_final_mean', 'useful_before_final_mean',
        #     'unhelpful_before_final_mean', 'invalid_before_final_mean',
        #     'not_able_before_final_mean', 'nb_cluster_final_mean',
        #     'mean_simi_final_mean', 'size_average_final_mean',
        #     'duplicated_perf_rand_mean', 'nb_cluster_rand_mean',
        #     'mean_simi_rand_mean', 'size_average_rand_mean',
        #     'duplicated_perf_sch_mean', 'nb_cluster_sch_mean', 'mean_simi_sch_mean',
        #     'size_average_sch_mean', 'duplicated_perf_llm_mean',
        #     'nb_cluster_llm_mean', 'mean_simi_llm_mean', 'size_average_llm_mean']


    better_colors = sns.color_palette("tab10")
    if name_table == 'gene_choice':
        suffix_markers = {
            'll': 'o',
            'gem': 's',
            'gem3': '^','gpt':'v'
        }
        suffix_color_mapping = {
            'll_ll': better_colors[0],
            'll_gem': better_colors[1],
            'll_gem3': better_colors[2],
            'gem_ll': better_colors[3],
            'gem_gem': better_colors[4],
            'gem_gem3': better_colors[5],
            'gem3_ll': better_colors[6],
            'gem3_gem': better_colors[7],
            'gem3_gem3': better_colors[8]
        }
    else:
        suffix_markers = { '4': 'o',
            '12': 's',
            '6': 'o',
            '8': 's',
            '10': '^'
        }
        suffix_color_mapping = {            'gem4': better_colors[1],
            'gem6': better_colors[1],
            'gem8': better_colors[1],
            'gem12': better_colors[1],
            'gem16': better_colors[1],
            'gem10': better_colors[1],
            'gem36': better_colors[2],
            'gem38': better_colors[2],
            'gem310': better_colors[2],
        }
        middle_order = ['no_sch','temp', 'redund','all']
        suffix_color_mapping = {'no_sch': better_colors[1],
            'temp': better_colors[2],
            'redund': better_colors[3],
            'all': better_colors[4] }
    group_colors = {
    'G': '#1f77b4',      # blue
    'G_C': '#ff7f0e',    # orange
    'H_C': '#2ca02c',    # green
    'E_C': '#d62728',    # red
    'G_E_C': '#9467bd',  # purple
    'G_H_C': '#8c564b'   # brown
    }
    group_colors = {
        'G_C': '#ff7f0e',      # orange (unchanged)
        'H_C': '#8fd694',      # light green
        'G_H_C': '#1b7837',    # dark green
        'E_C': '#9ecae1',      # light blue
        'G_E_C': '#08519c'     # dark blue
    }

    def get_suffix_color(model):
        for suffix, color in suffix_color_mapping.items():
            if suffix in model:
                return color
        return 'black'


    COLUMNS_PLOT = [[['Useful', 'Unhelpful', 'Invalid', 'not_able_to_evaluate','Useful_rand', 'Unhelpful_rand', 'Invalid_rand', 'not_able_to_evaluate_rand'],
                    ['useful_before_sch', 'unhelpful_before_sch', 'invalid_before_sch', 'not_able_before_sch'],
                    ['useful_before_llm', 'unhelpful_before_llm', 'invalid_before_llm', 'not_able_before_llm']],
                    [[ 'kind_sch_1'], ['kind_sch_2'], ['kind_sch_3'],['mcnemar_test_llm_sch'],['perc_sch_chosen']],
                    [['useful_1'], ['useful_2'], ['useful_3'], ['no_able_1'], ['no_able_2'], ['no_able_3']],
                    [['unhelpful_1'], ['unhelpful_2'], ['unhelpful_3'], ['invalid_1'], ['invalid_2'], ['invalid_3']],
                    [['duration'], ['fail'],['mcnemar_test'],['diff_rand']],
                    [['useful_reached_final','useful_reached_rand'], ['useful_reached_llm', 'useful_reached_sch']],
                    [['nb_cluster_final','nb_cluster_rand','nb_cluster_sch','nb_cluster_llm'],
                     ['size_average_final','size_average_rand','size_average_sch','size_average_llm'],
                     ['mean_simi_final','mean_simi_rand','mean_simi_sch','mean_simi_llm'],
                     ['duplicated_perf_final','duplicated_perf_rand','duplicated_perf_sch','duplicated_perf_llm']]]
    
    TITLE_PLOT =    [['Performance: (%): Useful, Unhelpful, Invalid, No able to evaluate',
                        'Performance  with the schemas:',
                        'Performance  without the schemas',''],
                    ['1 quest. generated by schema', '2 quest. generated by schema', '3 quest. generated by schema',
                     'stat. test: generation \n with or without schema','choice of question \n generated by schema (%)'],
                    ['1 quest useful', '2 quest useful', '3 quest useful', '1 quest no able', '2 quest no able', '3 quest no able'],
                    ['1 quest unhelpful', '2 quest unhelpful', '3 quest unhelpful', '1 quest invalid', '2 quest invalid', '3 quest invalid'],
                    ['mean duration (min)', 'number of fail to generate','stat. test: with or without judge','difference Performance: with judge - without judge '],
                    ['useful_reached_final rand', 'useful_reached_sch llm'],['# cluster','size cluster','mean simi','duplicated perf']]
    #suplot_org = [[1, 1],[1, 1],[1, 1], [2, 3], [2, 3], [2, 3], [2, 2],[2,2]]
    suplot_org = [[1,3], [2, 3], [2, 3], [2, 3], [2, 2],[2,2],[2,2]]
    #subplot_to_plot =['Useful', 'Unhelpful', 'Invalid', 'not_able_to_evaluate']
    for idx_fig, fig_to_plot in enumerate(COLUMNS_PLOT):
        plt.style.use("seaborn-v0_8-darkgrid")
        fig, axes = plt.subplots(suplot_org[idx_fig][0], suplot_org[idx_fig][1], figsize=(18, 8),
                                gridspec_kw={'hspace': 0.4, 'wspace': 0.3},
                                constrained_layout=True)
        for idx_subplot_to_plot, subplot_to_plot in enumerate(fig_to_plot):
            
            for idx_col, col in enumerate(subplot_to_plot):
                print(col)
                try:
                    ax = axes.flatten()[idx_subplot_to_plot]
                except:
                    ax = axes
                groups, groups_rand = ({grp: [] for grp in ['G_C', 'H_C', 'E_C', 'G_H_C', 'G_E_C']} for _ in range(2))

                # Define column names for data and random
                col_mean = f"{col}_mean" if f"{col}_mean" in df.columns else col
                col_std = f"{col}_std"

                try:
                    # Extract valid data for plotting
                    valid_mask = df[col_mean].notna()
                    models_name_filtered = df.index[valid_mask].tolist()
                    x_positions = np.arange(len(models_name_filtered))
                    
                    y_val = pd.to_numeric(df.loc[valid_mask, col_mean], errors='coerce').values
                    y_err = pd.to_numeric(df.loc[valid_mask, col_std], errors='coerce').fillna(0).values if col_std in df.columns else np.zeros(len(y_val))

                    for idx, model in enumerate(models_name_filtered):
                        if np.isnan(y_val[idx]):
                            continue

                        x = x_positions[idx]
                        marker = next((m for suffix, m in suffix_markers.items() if model.endswith(suffix)), '.')
                        color = get_suffix_color(model)

                        # Plot primary data
                        ax.errorbar(
                            x, y_val[idx], yerr=y_err[idx], fmt=marker, color=color,
                            capsize=1, capthick=0.8, elinewidth=0.8, markeredgewidth=1,
                            markersize=5, label=f"{col}" if idx == 0 else None
                        )

                        # Append data for group plotting
                        for group in groups:
                            if model.startswith(group):
                                groups[group].append((x, y_val[idx]))

                    #for idx, model in enumerate(models_name_filtered):
                    
                    # Plot connecting lines between grouped points
                    for group_name, points in groups.items():
                        if 'rand' in col:
                            color = 'grey'
                        elif idx_fig == 6:
                            if 'sch' in col:
                                color = 'purple'
                            elif 'llm' in col:
                                colo = 'orange'
                            elif 'final' in col:
                                color = 'black'
                        else:
                            color = group_colors.get(group_name)
                        if points:
                            points.sort()
                            x_group, y_group = zip(*points)
                            line_style = '--' if group_name in ['G_C', 'H_C', 'E_C'] else '-'
                            ax.plot(x_group, y_group, linestyle=line_style, linewidth=1,
                                    color=color, label=group_name)


                                
                    if 'mcnemar_test' in col:
                        ax.axhline(y=0.05, color='black', linestyle='--', linewidth=1, alpha=0.8)
                        ax.set_ylim(0, 0.2)
                    ax.set_xticks(x_positions)
                    ax.set_xticklabels(models_name_filtered, rotation=45, ha='right', fontsize=8)
                    ax.set_title(TITLE_PLOT[idx_fig][idx_subplot_to_plot], fontsize=12, fontweight='bold', color='navy')
                    ax.set_ylabel(col, fontsize=12, fontweight='bold')
                    # Get all legend handles and labels from the Axes
                    handles, labels = ax.get_legend_handles_labels()

                except Exception as e:
                    print(f"Error plotting {col}: {e}")
                    continue
                # Only use the first 4 for the axis-level legend
                ax.legend(handles[:4], labels[:4], fontsize=8, loc='best')
                #ax.legend(fontsize=8, loc='best')
            #end for idx_col, col in enumerate(subplot_to_plot):
            
            if idx_fig == 5:
                ax.set_ylim([0,5])
            if idx_fig == 0:
                ax.set_ylim([0,0.7])
                
        legend_elements = [Line2D([0], [0], marker='o', color='w', label=suffix, 
                markerfacecolor=color, markersize=6) for suffix, color in suffix_color_mapping.items()]
        fig.legend(handles=[legend_elements[0],legend_elements[1],legend_elements[2],legend_elements[3]], loc='upper right', fontsize=8)
        plt.savefig(f"RESULT/table/{name_table}{idx_fig}.png")
        plt.show(block=False)
        # end for idx_subplot_to_plot, subplot_to_plot in enumerate(fig_to_plot):
    #end for idx_fig, fig_to_plot in enumerate(COLUMNS_PLOT):
    
    
def plot_overall_AM(df,name_table, plot_rand_bool):
    # Load data, order them, and define columns to plot
    #df = df[~df['name'].str.contains('no_sch', na=False)] #TODO generalize

    #df = df.drop_duplicates(subset=['model'], keep='first')
    
    # import scipy.cluster.hierarchy as sch
    # linkage = sch.linkage(sch.distance.pdist(correlation_matrix), method='average')

    # # Step 3: Reorder the correlation matrix
    # # Get the order of variables based on the hierarchical clustering
    # dendro = sch.dendrogram(linkage, no_plot=True)
    # dendro_idx = np.arange(0, len(dendro['ivl']))

    # # Create a new DataFrame ordered by the clustering
    # corr_reordered = correlation_matrix.iloc[dendro_idx, :]
    # corr_reordered = corr_reordered.iloc[:, dendro_idx]

    # # Step 4: Visualize the reordered correlation matrix
    # plt.figure(figsize=(10, 8))
    # sns.heatmap(corr_reordered, annot=True, fmt=".2f", cmap='coolwarm')
    # plt.title('Reordered Correlation Matrix')
    # plt.show()
    df = sort_models(df, name_table)
    df.index = df['model']
    df_to_plot = df
    df_to_plot= df_to_plot.apply(pd.to_numeric, errors='coerce')
    df_to_plot = df_to_plot.drop(columns=[col for col in df_to_plot.columns if df_to_plot[col].dropna().eq(0).all()])
    df_to_plot = df_to_plot.drop(columns=[col for col in df_to_plot.columns if 'std' in col])
    correlation_matrix = df_to_plot.corr(numeric_only=True)
    correlation_matrix.to_csv(f"RESULT/table/{name_table}cor_mat.csv")
    plt.figure(figsize=(12, 10))
    sns.heatmap(correlation_matrix, annot=False, cmap='PRGn', vmin=-1, vmax=1)
    plt.xticks(ticks=np.arange(len(correlation_matrix.columns)), labels=correlation_matrix.columns, rotation=90, fontsize=8)
    plt.yticks(ticks=np.arange(len(correlation_matrix.index)), labels=correlation_matrix.index, fontsize=8)
    plt.title("Correlation Matrix", fontsize=16)
    plt.xticks( fontsize=8)
    plt.yticks(rotation=0, fontsize=8)
    plt.tight_layout()
    plt.savefig(f"RESULT/table/{name_table}cor_mat.png")
    plt.show(block=False)
        # df_to_plot = df['Useful', 'Unhelpful', 'Invalid', 'not_able_to_evaluate', 'Useful_rand', 'useful_reached_rand_mean',
        #     'useful_before_rand_mean', 'unhelpful_before_rand_mean',
        #     'invalid_before_rand_mean', 'not_able_before_rand_mean',
        #     'useful_reached_llm_mean', 'useful_before_llm_mean',
        #     'unhelpful_before_llm_mean', 'invalid_before_llm_mean',
        #     'not_able_before_llm_mean',  
        #         'Q', 'task', 'useful_reached_sch_mean',]
        #     'useful_before_sch_mean', 'unhelpful_before_sch_mean',
        #     'invalid_before_sch_mean', 'not_able_before_sch_mean', 'perc_sch_chosen', 'diff_rand','duplicated_perf_final_mean',
        #     'useful_reached_final_mean', 'useful_before_final_mean', 'nb_cluster_final_mean',
        #     'mean_simi_final_mean', 'size_average_final_mean',
        #     'duplicated_perf_rand_mean', 'nb_cluster_rand_mean',
        #     'mean_simi_rand_mean', 'size_average_rand_mean',
        #     'duplicated_perf_sch_mean', 'nb_cluster_sch_mean', 'mean_simi_sch_mean',
        #     'size_average_sch_mean', 'duplicated_perf_llm_mean',
        #     'nb_cluster_llm_mean', 'mean_simi_llm_mean', 'size_average_llm_mean']

        # ['Useful', 'Unhelpful', 'Invalid', 'not_able_to_evaluate', 'Useful_rand',
        #     'Unhelpful_rand', 'Invalid_rand', 'not_able_to_evaluate_rand',
        #     'duration', 'fail', 'useful_reached_rand_mean',
        #     'useful_before_rand_mean', 'unhelpful_before_rand_mean',
        #     'invalid_before_rand_mean', 'not_able_before_rand_mean',
        #     'useful_reached_llm_mean', 'useful_before_llm_mean',
        #     'unhelpful_before_llm_mean', 'invalid_before_llm_mean',
        #     'not_able_before_llm_mean', 'z_test', 'mcnemar_test', 'useful_1',
        #     'useful_2', 'useful_3', 'unhelpful_1', 'unhelpful_2', 'unhelpful_3',
        #     'invalid_1', 'invalid_2', 'invalid_3', 'no_able_1', 'no_able_2',
        #     'no_able_3', 'kind_sch_1', 'kind_sch_2', 'kind_sch_3',
        #     'Useful_after_llm', 'Unhelpful_after_llm', 'Invalid_after_llm',
        #     'not_able_after_llm', 'Q', 'task', 'useful_reached_sch_mean',
        #     'useful_before_sch_mean', 'unhelpful_before_sch_mean',
        #     'invalid_before_sch_mean', 'not_able_before_sch_mean',
        #     'mcnemar_test_llm_sch', 'perc_sch_chosen', 'diff_rand',
        #     'Useful_after_sch', 'Unhelpful_after_sch', 'Invalid_after_sch',
        #     'not_able_after_sch', 'duplicated_perf_final_mean',
        #     'useful_reached_final_mean', 'useful_before_final_mean',
        #     'unhelpful_before_final_mean', 'invalid_before_final_mean',
        #     'not_able_before_final_mean', 'nb_cluster_final_mean',
        #     'mean_simi_final_mean', 'size_average_final_mean',
        #     'duplicated_perf_rand_mean', 'nb_cluster_rand_mean',
        #     'mean_simi_rand_mean', 'size_average_rand_mean',
        #     'duplicated_perf_sch_mean', 'nb_cluster_sch_mean', 'mean_simi_sch_mean',
        #     'size_average_sch_mean', 'duplicated_perf_llm_mean',
        #     'nb_cluster_llm_mean', 'mean_simi_llm_mean', 'size_average_llm_mean']


    better_colors = sns.color_palette("tab10")
    if name_table == 'gene_choice':
        suffix_markers = {
            'll': 'o',
            'gem': 's',
            'gem3': '^','gpt':'v'
        }
        suffix_color_mapping = {
            'll_ll': better_colors[0],
            'll_gem': better_colors[1],
            'll_gem3': better_colors[2],
            'gem_ll': better_colors[3],
            'gem_gem': better_colors[4],
            'gem_gem3': better_colors[5],
            'gem3_ll': better_colors[6],
            'gem3_gem': better_colors[7],
            'gem3_gem3': better_colors[8]
        }
    else:
        suffix_markers = { '4': 'o',
            '12': 's',
            '6': 'o',
            '8': 's',
            '10': '^'
        }
        suffix_color_mapping = {            'gem4': better_colors[1],
            'gem6': better_colors[1],
            'gem8': better_colors[1],
            'gem12': better_colors[1],
            'gem16': better_colors[1],
            'gem10': better_colors[1],
            'gem36': better_colors[2],
            'gem38': better_colors[2],
            'gem310': better_colors[2],
        }
        middle_order = ['no_sch','temp', 'redund','all']
        suffix_color_mapping = {'no_sch': better_colors[1],
            'temp': better_colors[2],
            'redund': better_colors[3],
            'all': better_colors[4] }
    group_colors = {
        'G_C': '#ff7f0e',      # orange (unchanged)
        'H_C': '#8fd694',      # light green
        'G_H_C': '#1b7837',    # dark green
        'E_C': '#9ecae1',      # light blue
        'G_E_C': '#08519c'     # dark blue
    }

    def get_suffix_color(model):
        for suffix, color in suffix_color_mapping.items():
            if suffix in model:
                return color
        return 'black'


    COLUMNS_PLOT = [[['duration'], ['fail'],['type']]]
    
    TITLE_PLOT =    [['mean duration (min)', 'number of fail to generate','type']]
    #suplot_org = [[1, 1],[1, 1],[1, 1], [2, 3], [2, 3], [2, 3], [2, 2],[2,2]]
    suplot_org = [[1,3]]
    #subplot_to_plot =['Useful', 'Unhelpful', 'Invalid', 'not_able_to_evaluate']
    for idx_fig, fig_to_plot in enumerate(COLUMNS_PLOT):
        plt.style.use("seaborn-v0_8-darkgrid")
        fig, axes = plt.subplots(suplot_org[idx_fig][0], suplot_org[idx_fig][1], figsize=(18, 8),
                                gridspec_kw={'hspace': 0.4, 'wspace': 0.3},
                                constrained_layout=True)
        for idx_subplot_to_plot, subplot_to_plot in enumerate(fig_to_plot):
            
            for idx_col, col in enumerate(subplot_to_plot):
                print(col)
                try:
                    ax = axes.flatten()[idx_subplot_to_plot]
                except:
                    ax = axes
                groups, groups_rand = ({grp: [] for grp in ['G_C', 'H_C', 'E_C', 'G_H_C', 'G_E_C']} for _ in range(2))

                # Define column names for data and random
                col_mean = f"{col}_mean" if f"{col}_mean" in df.columns else col
                col_std = f"{col}_std"

                try:
                    # Extract valid data for plotting
                    valid_mask = df[col_mean].notna()
                    models_name_filtered = df.index[valid_mask].tolist()
                    x_positions = np.arange(len(models_name_filtered))
                    
                    y_val = pd.to_numeric(df.loc[valid_mask, col_mean], errors='coerce').values
                    y_err = pd.to_numeric(df.loc[valid_mask, col_std], errors='coerce').fillna(0).values if col_std in df.columns else np.zeros(len(y_val))

                    for idx, model in enumerate(models_name_filtered):
                        if np.isnan(y_val[idx]):
                            continue

                        x = x_positions[idx]
                        marker = next((m for suffix, m in suffix_markers.items() if model.endswith(suffix)), '.')
                        color = get_suffix_color(model)
                        bars = ax.bar(
                            x_positions,
                            y_val,
                            yerr=y_err,
                            capsize=2,
                            error_kw=dict(elinewidth=0.8, capthick=0.8),
                            width=0.6,
                            label=col
                        )

                        # optional: set x‐tick labels
                        ax.set_xticks(x_positions)
                        ax.set_xticklabels(models_name_filtered, rotation=45, ha="right")

                        # add legend (if needed)
                        ax.legend()
                    
                        # Plot primary data
                        # ax.errorbar(
                        #     x, y_val[idx], yerr=y_err[idx], fmt=marker, color=color,
                        #     capsize=1, capthick=0.8, elinewidth=0.8, markeredgewidth=1,
                        #     markersize=5, label=f"{col}" if idx == 0 else None
                        # )

                        # Append data for group plotting
                        for group in groups:
                            if model.startswith(group):
                                groups[group].append((x, y_val[idx]))

                    #for idx, model in enumerate(models_name_filtered):
                    
                    # Plot connecting lines between grouped points
                    for group_name, points in groups.items():
                        if 'rand' in col:
                            color = 'grey'
                        elif idx_fig == 6:
                            if 'sch' in col:
                                color = 'purple'
                            elif 'llm' in col:
                                color = 'orange'
                            elif 'final' in col:
                                color = 'black'
                        else:
                            color = group_colors.get(group_name)
                        if points:
                            points.sort()
                            x_group, y_group = zip(*points)
                            line_style = '--' if group_name in ['G_C', 'H_C', 'E_C'] else '-'
                            ax.plot(x_group, y_group, linestyle=line_style, linewidth=1,
                                    color=color, label=group_name)


                    if 'mcnemar_test' in col:
                        ax.axhline(y=0.05, color='black', linestyle='--', linewidth=1, alpha=0.8)
                        ax.set_ylim(0, 0.2)
                    ax.set_xticks(x_positions)
                    ax.set_xticklabels([s[16:] for s in df['name']], rotation=45, ha='right', fontsize=8)
                    ax.set_title(TITLE_PLOT[idx_fig][idx_subplot_to_plot], fontsize=12, fontweight='bold', color='navy')
                    ax.set_ylabel(col, fontsize=12, fontweight='bold')
                    # Get all legend handles and labels from the Axes
                    handles, labels = ax.get_legend_handles_labels()

                except Exception as e:
                    print(f"Error plotting {col}: {e}")
                    continue
                # Only use the first 4 for the axis-level legend
                ax.legend(handles[:4], labels[:4], fontsize=8, loc='best')
                #ax.legend(fontsize=8, loc='best')
            #end for idx_col, col in enumerate(subplot_to_plot):
            
            if idx_fig == 5:
                ax.set_ylim([0,5])
            if idx_fig == 0 and idx_subplot_to_plot == 2:
                ax.set_ylim([0.66,0.9])
                
        legend_elements = [Line2D([0], [0], marker='o', color='w', label=suffix, 
                markerfacecolor=color, markersize=6) for suffix, color in suffix_color_mapping.items()]
        fig.legend(handles=[legend_elements[0],legend_elements[1],legend_elements[2],legend_elements[3]], loc='upper right', fontsize=8)
        plt.savefig(f"RESULT/table/{name_table}{idx_fig}.png")
        plt.show(block=False)
        # end for idx_subplot_to_plot, subplot_to_plot in enumerate(fig_to_plot):
    #end for idx_fig, fig_to_plot in enumerate(COLUMNS_PLOT):
                