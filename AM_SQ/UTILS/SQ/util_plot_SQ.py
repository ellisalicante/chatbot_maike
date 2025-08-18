import ast
import logging
logging.getLogger('transformers.modeling_utils').setLevel(logging.ERROR)  # Suppress specific warnings
import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
plt.style.use("seaborn-v0_8-darkgrid")

#from UTILS.util_overall_res import *
from UTILS.AM.util_plot_AM import *
from  UTILS.util_data import *
#from util_model import *
from  UTILS.util import *
from  UTILS.util_prompts_llm import *
from UTILS.util import help_save


def get_oracle(SQ_data_pred):
        perf_oracle = []   
        oracle_unhelpful = []
        oracle_invalid = []
        oracle_no = []
        for idx, essay in SQ_data_pred.iterrows(): # for each intervention
            essay_id = essay['essay_id']    
            count_useful = 0
            count_unhelpful = 0
            count_invalid = 0
            count_no = 0
            for kind_llm in ['llm','sch']:
                for i, line in enumerate(ast.literal_eval(essay[f"sq_{kind_llm}"])):
                    if line['label'] == 'Useful':
                        count_useful += 1
                    elif line['label'] == 'Unhelpful':
                        count_unhelpful += 1
                    elif line['label'] == 'Invalid':
                        count_invalid += 1
                    elif line['label'] == 'not_able_to_evaluate':
                        count_no += 1
            #print(count_useful,count_unhelpful,count_invalid,count_no)
            perf_oracle_temp = count_useful if count_useful < 3 else 3
            
            oracle_unhelpful_temp = np.min([count_unhelpful,3-perf_oracle_temp])
            oracle_invalid_temp = np.min([count_invalid,3-(perf_oracle_temp+oracle_unhelpful_temp)])
            oracle_no_temp = np.min([count_no,3-(perf_oracle_temp+oracle_unhelpful_temp+oracle_invalid_temp)])
            #print(count_useful,count_unhelpful,count_invalid,count_no)
            #print(perf_oracle_temp,oracle_unhelpful_temp,oracle_invalid_temp,oracle_no_temp)
            
            perf_oracle.append(perf_oracle_temp)
            oracle_unhelpful.append(oracle_unhelpful_temp )
            oracle_invalid.append(oracle_invalid_temp)
            oracle_no.append(oracle_no_temp)
            
    
        return np.sum(perf_oracle)/(len(perf_oracle)*3),np.sum(oracle_unhelpful)/(len(oracle_unhelpful)*3),np.sum(oracle_invalid)/(len(oracle_invalid)*3),np.sum(oracle_no)/(len(oracle_no)*3) 
        
def plot_sq(args, log):
    oracle_use_list, oracle_unhel_list,oracle_inval_list,oracle_no_list = [],[],[], [] 
    
    for idx_repetition in range(0,args.run.nb_repetition):
        
        SQ_data_pred = pd.read_csv(args.run.dir_save + args.name + '_SQ_data_ana_'+str(idx_repetition)+'.csv')
        SQ_df_pred = pd.read_csv(args.run.dir_save + args.name + '_SQ_df_ana_'+str(idx_repetition)+'.csv')
        try:
            SQ_stats = pd.read_csv(args.run.dir_save + args.name + '_SQ_stat.csv')
        except:
            SQ_stats = pd.read_csv(args.run.dir_save + args.name + '_SQ_stat_0.csv')
        #compute oracle
        oracle_use, oracle_unhel,oracle_inval,oracle_no = get_oracle(SQ_data_pred)
        oracle_use_list.append(oracle_use)
        oracle_unhel_list.append(oracle_unhel)
        oracle_inval_list.append(oracle_inval)
        oracle_no_list.append(oracle_no)
        
        ana_sq(SQ_data_pred,idx_repetition=idx_repetition,title=args.name,log =log, args=args,spe_path=False,name_fig='ana_1'+str(idx_repetition),df_stat=SQ_stats)

        ana_2(SQ_data_pred,SQ_df_pred,SQ_stats,idx_repetition,log =log, args=args)
        ana_3(SQ_data_pred,SQ_df_pred,SQ_stats,idx_repetition,log =log, args=args)
        ana_4(SQ_data_pred,SQ_df_pred,SQ_stats,idx_repetition,log =log, args=args)
        #ana_5(SQ_data_pred,SQ_df_pred,SQ_stats,idx_repetition,log =log, args=args)
    print(np.mean(oracle_use_list),np.mean(oracle_unhel_list),np.mean(oracle_inval_list),np.mean(oracle_no_list))
    print(np.std(oracle_use_list),np.std(oracle_unhel_list),np.std(oracle_inval_list),np.std(oracle_no_list))
    
def ana_2(SQ_data_pred,SQ_df_pred,SQ_stats,idx_repetition,log, args):
    # First subplot
    temp = SQ_data_pred.sort_values(by=['useful', 'no_able', 'unhelpful', 'invalid'], ascending=[False, False, False, False])
    temp = temp[['useful', 'unhelpful', 'invalid', 'no_able']].astype('int')

    # Create combination labels and calculate percentages while preserving order
    combination_labels_extended = temp.astype(str).agg('-'.join, axis=1)
    # Use value_counts() but preserve the order of first appearance
    combination_counts = combination_labels_extended.value_counts(sort=False)
    combination_percentages_extended = (combination_counts / combination_counts.sum()) * 100


    # Second subplot (LLM annotation and differences stacked)
    temp_llm = SQ_data_pred[['useful_llm', 'unhelpful_llm', 'invalid_llm']].astype('int')
    combination_labels_extended_llm = temp_llm.astype(str).agg('-'.join, axis=1)
    llm_counts = combination_labels_extended_llm.value_counts(sort=False)

    # Calculate the difference
    temp_sch = pd.DataFrame()
    for label in ['useful', 'unhelpful', 'invalid']:
        temp_sch[label] = temp[label] - temp_llm[label + '_llm']

    combination_labels_diff = temp_sch.astype(str).agg('-'.join, axis=1)
    diff_counts = combination_labels_diff.value_counts(sort=False)

    # Create a DataFrame for stacking with preserved order
    stacked_df = pd.DataFrame({
        'LLM': llm_counts,
        'Sch': diff_counts }).fillna(0)
    temp2 = SQ_data_pred.sort_values(by=['useful', 'unhelpful', 'invalid'], ascending=[False, False, False])
    temp2 = temp2[['useful', 'unhelpful', 'invalid']].astype('int')

    # Create combination labels and calculate percentages while preserving order
    combination_labels_extended2 = temp2.astype(str).agg('-'.join, axis=1)
    desired_order = combination_labels_extended2.drop_duplicates().tolist()
    # Reindex stacked_df to match this order, filling missing combinations with 0
    stacked_df = stacked_df.reindex(desired_order, fill_value=0)
    mask_2= stacked_df.index != '0-0-0'
    filtered_stacked_df = stacked_df[mask_2]
    
    #plot +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
    fig = plt.figure(figsize=(14, 8))
    gs = gridspec.GridSpec(2, 4, figure=fig)
    fig.suptitle(args.name+ '\n #failure: ' + str(args.stat.failure_count)+' / '+ str(args.nb_select_data)+
                    ' nb quest: '+ str(args.agent.nb_questions)+
                    ' Duration: ' + str(args.stat.tot_duration)+ ' min',fontsize=18, fontweight='bold', color='darkblue') # np.sum(SQ_df_pred['match_id'])

    # Plot 1 - Spans first 3 columns of the first row
    ax1 = fig.add_subplot(gs[0, 0:3])
    combination_percentages_extended.plot(kind='bar', color='lightgreen', ax=ax1)
    ax1.set_xlabel('All (useful-unhelpful-invalid-no_able) [%]')
    ax1.set_ylabel('Frequency (%)')
    ax1.grid(axis='y', linestyle='--')
    ax1.set_xticks(range(len(combination_percentages_extended.index)))
    ax1.set_ylim(0, 30)
    ax1.set_xticklabels(combination_percentages_extended.index, rotation=60, ha='right')

    # Plot 2 - Spans last 3 columns of the second row_______________________________________________________________
    ax2 = fig.add_subplot(gs[1, 0:3])
    filtered_stacked_df.plot(kind='bar', stacked=True, ax=ax2, color=['lightcoral', 'skyblue'], alpha=0.8)
    ax2.set_xlabel('useful-unhelpful-invalid')
    ax2.set_ylabel('Frequency (Count)')
    ax2.grid(axis='y', linestyle='--')
    ax2.set_xticks(range(len(filtered_stacked_df.index)))
    ax2.set_xticklabels(filtered_stacked_df.index, rotation=60, ha='right')

    # Plot 3 - Remaining subplot in first row (last column)_________________________________________________________
    ax3 = fig.add_subplot(gs[0, 3])
    # Get counts of each label
    counts = SQ_df_pred['Q_eff'].value_counts()
    # Reorder to ensure the stack follows Useful > Unhelpful > Invalid
    counts = counts.reindex(['Useful', 'Unhelpful', 'Invalid','not_able_to_evaluate'], fill_value=0)
    counts_rand = SQ_df_pred['Q_eff_rand'].value_counts()
    # Reorder to ensure the stack follows Useful > Unhelpful > Invalid
    counts_rand = counts_rand.reindex(['Useful', 'Unhelpful', 'Invalid','not_able_to_evaluate'], fill_value=0)

    # Create a single stacked bar
    x_labels = ['all', 'rand']
    title = f"{counts['Useful']/len(SQ_df_pred['Q_eff']):.2f} {counts['Unhelpful']/len(SQ_df_pred['Q_eff']):.2f} {counts['Invalid']/len(SQ_df_pred['Q_eff']):.2f} {counts['not_able_to_evaluate']/len(SQ_df_pred['Q_eff']):.2f}"
    ax3.set_ylabel('Frequency', fontsize=12)
    ax3.grid(True, alpha=0.3)
    #ax3.set_title(f"{counts['Useful']/len( SQ_df_pred['Q_eff'])} {counts['Unhelpful']/len( SQ_df_pred['Q_eff'])} {counts['Invalid']/len( SQ_df_pred['Q_eff'])} {counts['not_able_to_evaluate']/len( SQ_df_pred['Q_eff'])}" )
    ax3.bar(x_labels[0], counts['Useful'], color='green', label='Useful', alpha=0.8)
    ax3.bar(x_labels[0], counts['Unhelpful'], bottom=counts['Useful'], color='orange', label='Unhelpful', alpha=0.8)
    ax3.bar(x_labels[0], counts['Invalid'], bottom=counts['Useful'] + counts['Unhelpful'], color='red', label='Invalid', alpha=0.8)
    ax3.bar(x_labels[0], counts['not_able_to_evaluate'], bottom=counts['Useful'] + counts['Unhelpful']+ counts['Invalid'], color='grey', label='not_able_to_evaluate', alpha=0.8)


    ax3.bar(x_labels[1], counts_rand['Useful'], color='green', label='Useful', alpha=0.8)
    ax3.bar(x_labels[1], counts_rand['Unhelpful'], bottom=counts_rand['Useful'], color='orange', label='Unhelpful', alpha=0.8)
    ax3.bar(x_labels[1], counts_rand['Invalid'], bottom=counts_rand['Useful'] + counts_rand['Unhelpful'], color='red', label='Invalid', alpha=0.8)
    ax3.bar(x_labels[1], counts_rand['not_able_to_evaluate'], bottom=counts_rand['Useful'] + counts_rand['Unhelpful']+ counts_rand['Invalid'], color='grey', label='not_able_to_evaluate', alpha=0.8)

    # Filter the data
    sch_data = SQ_df_pred[SQ_df_pred['kind_choice'] == 'sch']['Q_eff']
    llm_data = SQ_df_pred[SQ_df_pred['kind_choice'] == 'llm']['Q_eff']

    # Compute value counts and ensure the same order
    sch_counts = sch_data.value_counts().reindex(['Useful', 'Unhelpful', 'Invalid', 'not_able_to_evaluate'], fill_value=0)
    llm_counts = llm_data.value_counts().reindex(['Useful', 'Unhelpful', 'Invalid', 'not_able_to_evaluate'], fill_value=0)

    len_sch = len(SQ_df_pred[SQ_df_pred['kind_choice'] == 'sch']['Q_eff'])
    len_llm = len(SQ_df_pred[SQ_df_pred['kind_choice'] == 'llm']['Q_eff'])
    
    if len_sch == 0:
        title_sch = ''
        len_sch = ''
    else:
        x_labels.append('Schema')
        title_sch = f"{sch_counts['Useful']/len_sch:.2f} {sch_counts['Unhelpful']/len_sch:.2f} {sch_counts['Invalid']/len_sch:.2f} {sch_counts['not_able_to_evaluate']/len_sch:.2f}"
        ax3.bar(x_labels[-1], sch_counts['Useful'], color='green', label='Useful', alpha=0.8)
        ax3.bar(x_labels[-1], sch_counts['Unhelpful'], bottom=sch_counts['Useful'], color='orange', alpha=0.8)
        ax3.bar(x_labels[-1], sch_counts['Invalid'], bottom=sch_counts['Useful'] + sch_counts['Unhelpful'], color='red', alpha=0.8)
        ax3.bar(x_labels[-1], sch_counts['not_able_to_evaluate'], bottom=sch_counts['Useful'] + sch_counts['Unhelpful'] + sch_counts['Invalid'], color='grey', alpha=0.8)
        
        #save this analysis 
        SQ_stats.at[idx_repetition,'Useful_after_sch'] = sch_counts['Useful']/len_sch
        SQ_stats.at[idx_repetition,'Unhelpful_after_sch'] = sch_counts['Unhelpful']/len_sch
        SQ_stats.at[idx_repetition,'Invalid_after_sch'] = sch_counts['Invalid']/len_sch
        SQ_stats.at[idx_repetition,'not_able_after_sch'] = sch_counts['not_able_to_evaluate']/len_sch
    if len_llm == 0:
        title_llm = ''
        len_llm = ''
    else:
        x_labels.append('LLM')
        title_llm = f"{llm_counts['Useful']/len_llm:.2f} {llm_counts['Unhelpful']/len_llm:.2f} {llm_counts['Invalid']/len_llm:.2f} {llm_counts['not_able_to_evaluate']/len_llm:.2f}"
        ax3.bar(x_labels[-1], llm_counts['Useful'], color='green', alpha=0.8)
        ax3.bar(x_labels[-1], llm_counts['Unhelpful'], bottom=llm_counts['Useful'], color='orange', alpha=0.8)
        ax3.bar(x_labels[-1], llm_counts['Invalid'], bottom=llm_counts['Useful'] + llm_counts['Unhelpful'], color='red', alpha=0.8)
        ax3.bar(x_labels[-1], llm_counts['not_able_to_evaluate'], bottom=llm_counts['Useful'] + llm_counts['Unhelpful'] + llm_counts['Invalid'], color='grey', alpha=0.8)
        
        SQ_stats.at[idx_repetition,'Useful_after_llm'] = llm_counts['Useful']/len_llm
        SQ_stats.at[idx_repetition,'Unhelpful_after_llm'] = llm_counts['Unhelpful']/len_llm
        SQ_stats.at[idx_repetition,'Invalid_after_llm'] = llm_counts['Invalid']/len_llm
        SQ_stats.at[idx_repetition,'not_able_after_llm'] = llm_counts['not_able_to_evaluate']/len_llm
    ax3.set_title(title + '\n sch '+ str(len_sch)+ f"  {title_sch} \n" + 'llm '+ str(len_llm)+ f"  {title_llm}")
    
    help_save(log,args,SQ_stats,'SQ_stat', kind='data', paper_bool = False)

    # Plot 4 - Remaining subplot in second row (first column)_________________________________________________________
    # Add new subplot below the current one
    ax4 = fig.add_subplot(gs[1, 3])  # Assuming grid spec allows for this; adjust as needed
    # Plot stacked bars
    x_labels = []
    
    len_sch = len(SQ_df_pred[SQ_df_pred['kind_choice'] == 'sch']['Q_eff'])
    len_llm = len(SQ_df_pred[SQ_df_pred['kind_choice'] == 'llm']['Q_eff'])
    if len_sch == 0:
        title_sch = ''
        len_sch = '' 
    else: 
        len_sch = args.agent.nb_questions
        x_labels.append('Schema')
        title_sch = f"{SQ_stats.at[idx_repetition,'useful_before_sch_mean']:.2f} {SQ_stats.at[idx_repetition,'unhelpful_before_sch_mean']:.2f} {SQ_stats.at[idx_repetition,'invalid_before_sch_mean']:.2f} {SQ_stats.at[idx_repetition,'not_able_before_sch_mean']:.2f}"
    

        ax4.bar(x_labels[-1], SQ_stats.at[idx_repetition,'useful_before_sch_mean'], color='green', label='Useful', alpha=0.8)
        ax4.bar(x_labels[-1], SQ_stats.at[idx_repetition,'unhelpful_before_sch_mean'], bottom=SQ_stats.at[idx_repetition,'useful_before_sch_mean'], color='orange', alpha=0.8)
        ax4.bar(x_labels[-1], SQ_stats.at[idx_repetition,'invalid_before_sch_mean'], bottom=SQ_stats.at[idx_repetition,'useful_before_sch_mean']+ SQ_stats.at[idx_repetition,'unhelpful_before_sch_mean'], color='red', alpha=0.8)
        ax4.bar(x_labels[-1], SQ_stats.at[idx_repetition,'not_able_before_sch_mean'], bottom=SQ_stats.at[idx_repetition,'useful_before_sch_mean']+ SQ_stats.at[idx_repetition,'unhelpful_before_sch_mean'] + SQ_stats.at[idx_repetition,'invalid_before_sch_mean'], color='grey', alpha=0.8)

    if len_llm == 0:
        title_llm = ''
        len_llm = ''
    else:
        len_llm = args.agent.nb_questions
        x_labels.append('LLM')
        title_llm = f"{SQ_stats.at[idx_repetition,'useful_before_llm_mean']:.2f} {SQ_stats.at[idx_repetition,'unhelpful_before_llm_mean']:.2f} {SQ_stats.at[idx_repetition,'invalid_before_llm_mean']:.2f} {SQ_stats.at[idx_repetition,'not_able_before_llm_mean']:.2f}"
        ax4.bar(x_labels[-1], SQ_stats.at[idx_repetition,'useful_before_llm_mean'], color='green', label='Useful', alpha=0.8)
        ax4.bar(x_labels[-1], SQ_stats.at[idx_repetition,'unhelpful_before_llm_mean'], bottom=SQ_stats.at[idx_repetition,'useful_before_llm_mean'], color='orange', alpha=0.8)
        ax4.bar(x_labels[-1], SQ_stats.at[idx_repetition,'invalid_before_llm_mean'], bottom=SQ_stats.at[idx_repetition,'useful_before_llm_mean']+ SQ_stats.at[idx_repetition,'unhelpful_before_llm_mean'], color='red', alpha=0.8)
        ax4.bar(x_labels[-1], SQ_stats.at[idx_repetition,'not_able_before_llm_mean'], bottom=SQ_stats.at[idx_repetition,'useful_before_llm_mean']+ SQ_stats.at[idx_repetition,'unhelpful_before_llm_mean'] + SQ_stats.at[idx_repetition,'invalid_before_llm_mean'], color='grey', alpha=0.8)

    ax4.set_title('sch '+ str(len_sch)+ f"  {title_sch} \n" + 'llm '+ str(len_llm)+ f"  {title_llm}")
    


    # Add labels and title
    ax4.set_ylabel('Frequency', fontsize=12)
    ax4.set_xlabel('Question Source', fontsize=12)

    # Optional: Add legend only once
    #ax4.legend(loc='upper right', fontsize=10)

    plt.tight_layout()
    plt.show(block = False)
    plt.close()
    help_save(log,args,fig,'ana_2'+str(idx_repetition), kind='fig')

def ana_3(SQ_data_pred,SQ_df_pred,SQ_stats,idx_repetition,log, args):
    IDS = ['final','rand']
    if 'G'in args.agent.task_id:
        IDS.append('llm')
    if 'H'in args.agent.task_id or 'E'in args.agent.task_id:
        IDS.append('sch')
    to_plot1 = pd.DataFrame()
    to_plot2 = pd.DataFrame()
    to_plot3 = pd.DataFrame()
    to_plot3 = pd.DataFrame()
    to_plot4 = pd.DataFrame()
    for id in IDS: #SQ_data_pred[f"duplicated_ids_{id}"]                   SQ_data_pred.loc[SQ_data_pred['essay_id'] == essay_id, f"duplicated_perf_{id}"] = str(duplicated_perf)
        to_plot1_temp = SQ_data_pred[f"duplicated_ids_{id}"].apply(ast.literal_eval)
        to_plot1 = pd.concat([to_plot1, to_plot1_temp.apply(len)], axis=1)
        to_plot2_temp = SQ_data_pred[f"useful_reached_{id}"]
        to_plot2 = pd.concat([to_plot2, to_plot2_temp], axis=1)
        to_plot3_temp = SQ_data_pred[f"duplicated_simi_{id}"].apply(ast.literal_eval)
        to_plot3_temp = pd.DataFrame([str([num for sublist in to_plot3_temp if sublist for num in sublist])], columns=[f"duplicated_simi_{id}"])
        to_plot3 = pd.concat([to_plot3, to_plot3_temp], axis=1)
        # to_plot4_temp = SQ_data_pred[f"duplicated_perf_{id}"].apply(ast.literal_eval)
        # to_plot4 = pd.concat([to_plot4, sum(to_plot4_temp.apply(sum))/sum(to_plot1_temp.apply(len))], axis=1)
    to_plot =[ to_plot1 , to_plot2, to_plot3]#,to_plot4]

    # # Create a figure with subplots
    fig, axes = plt.subplots(2, 3, figsize=(18, 10), gridspec_kw={'hspace': 0.4, 'wspace': 0.3})

    palette = sns.color_palette("tab10", len(IDS))  # Clean and very distinct

    
    # Add a main title with args.name as a subtitle
    fig.suptitle(
        f"{args.name}\n"
        f"Percentage of 'sch': {round(np.sum(SQ_df_pred['kind_choice'] == 'sch') / len(SQ_df_pred), 2)}    "
        f"McNemar Test: {round(SQ_stats.at[idx_repetition,'mcnemar_test'], 4)}    "
        f"Δ Useful vs Rand: {round(np.mean(SQ_df_pred['Q_eff'] == 'Useful') - np.mean(SQ_df_pred['Q_eff_rand'] == 'Useful'), 3)}",
        fontsize=16, fontweight='bold', color='darkblue')
    SQ_stats.at[idx_repetition,'diff_rand'] =np.mean(SQ_df_pred['Q_eff'] == 'Useful') - np.mean(SQ_df_pred['Q_eff_rand'] == 'Useful')
    titles = ['# of Duplicated IDs', 'Useful Reached (%)', 'Duplicated Similarity','Duplicated Performance']
    for idx_plot in range(len(to_plot)):
        ax = axes.flatten()[idx_plot]
        df = to_plot[idx_plot]   
        for idx_col in range(len(df.columns)):
            col = df.columns[idx_col]
            if idx_plot == 2:
                data = df[col].apply(ast.literal_eval)[0]
            else: 
                data = df[col].dropna()
            mean = np.mean(data)
            sns.kdeplot(data, ax=ax, label=f"{IDS[idx_col]}(μ={mean:.2f})", color=palette[idx_col], linewidth=2, alpha=0.7)

            #sns.histplot(data, bins=15, ax=ax, label=f"{IDS[idx_col]} (μ={mean:.2f})", color=palette[idx_col], alpha=0.7, edgecolor=None,multiple="dodge")
            ax.axvline(mean, color=palette[idx_col], linestyle='--', linewidth=1.5)

        ax.set_title(titles[idx_plot], fontsize=14, fontweight='bold')
        ax.set_xlabel('Value', fontsize=12)
        ax.set_ylabel('Frequency', fontsize=12)
        ax.legend( )
    # end     for idx_plot in range(len(to_plot)):
    # Adjust layout for clarity
    plt.tight_layout(rect=[0, 0, 1, 0.96])

    # Show the figure
    plt.show(block=False)
    plt.close()
    help_save(log,args,fig,'ana_3'+str(idx_repetition), kind='fig')


def ana_4(SQ_data_pred,SQ_df_pred,SQ_stats,idx_repetition,log, args):
    # # Generate a word cloud based on the 'sq' column if text is available
    # if 'sq' in SQ_data_pred.columns and SQ_data_pred['sq'].notna().sum() > 0:
    #     all_words = " ".join(SQ_data_pred['sq'].dropna().astype(str))
    #     wordcloud = WordCloud(width=800, height=400, background_color='white', colormap="viridis").generate(re.sub(r'\b(id|cq)\b', '', all_words, flags=re.IGNORECASE))

    #     # Add the word cloud as the last subplot
    #     ax_wc = axes[-1]
    #     ax_wc.imshow(wordcloud, interpolation="bilinear")
    #     ax_wc.axis("off")
    #     ax_wc.set_title("Most Frequent Words", fontsize=14, fontweight='bold', color='darkblue')

    # else:
    #     fig.delaxes(axes[-1, -1])  # Remove last subplot if no text data
    #subplot contengency matrix
    # # Create a figure with subplots
    fig, axes = plt.subplots(2, 2, figsize=(18, 10), gridspec_kw={'hspace': 0.4, 'wspace': 0.3})

    # Subplot 1: Bar plot comparing Q_eff and Q_eff_rand
    contingency_table = pd.crosstab(SQ_df_pred['Q_eff'], SQ_df_pred['Q_eff_rand'], 
                                rownames=['Q_eff'], colnames=['Q_eff_rand'])
    counts = contingency_table.unstack().reset_index(name='count')
    ax = axes.flatten()[0]
    sns.barplot(data=counts, x='Q_eff', hue='Q_eff_rand', y='count', palette='muted', ax=ax)
    ax.set_title('Efficiency Comparison: final vs random', fontsize=14, fontweight='bold')
    ax.set_xlabel('Efficiency final model', fontsize=12)
    ax.set_ylabel('Count', fontsize=12)
    ax.legend(title='Random', loc='upper left', fontsize=10)

    # Compute confusion matrix (Q_eff as predictions, Q_eff_rand as true labels)
    # Subplot 2: Confusion matrix heatmap
    ax = axes.flatten()[1]
    sns.heatmap(contingency_table, annot=True, fmt='d', cmap='Blues', ax=ax,
                xticklabels=['Invalid', 'Unhelp.','Useful','No able'], yticklabels=['Invalid', 'Unhelp.','Useful','No able'])
    ax.set_xlabel('Final model ')
    ax.set_ylabel('Random choice')

    if 'G' in args.agent.task_id and ('H' in args.agent.task_id or 'E' in args.agent.task_id):
        df_llm = []
        df_sch = []
        for idx_essay in range(len(SQ_data_pred)):
            list_questions_llm =ast.literal_eval(SQ_data_pred['sq_llm'][idx_essay])
            list_questions_sch =ast.literal_eval(SQ_data_pred['sq_sch'][idx_essay])
            # df_sch.extend([quest[label] for quest in list_questions_sch for label in quest if quest[label] == 'Useful'])
            # df_llm.extend([quest[label] for quest in list_questions_llm for label in quest if quest[label] == 'Useful'])
            df_sch.extend([quest['label'] for quest in list_questions_sch])
            df_llm.extend([quest['label'] for quest in list_questions_llm])
        df_sch = pd.DataFrame(df_sch, columns=['Q_eff_sch'])
        df_llm = pd.DataFrame(df_llm, columns=['Q_eff_llm'])
        contingency_table = pd.crosstab(df_llm['Q_eff_llm'], df_sch['Q_eff_sch'], 
                                rownames=['Q_eff_llm'], colnames=['Q_eff_sch'])
        counts = contingency_table.unstack().reset_index(name='count')

        ax = axes.flatten()[2]
        sns.barplot(data=counts, x='Q_eff_llm', hue='Q_eff_sch', y='count', palette='muted', ax=ax)
        ax.set_title('Efficiency Comparison: no sch vs sch', fontsize=14, fontweight='bold')
        ax.set_xlabel('Efficiency no sch model', fontsize=12)
        ax.set_ylabel('Count', fontsize=12)
        ax.legend(title='sch', loc='upper left', fontsize=10)

        # Compute confusion matrix
        # Subplot 2: Confusion matrix heatmap
        ax = axes.flatten()[3]
        sns.heatmap(contingency_table, annot=True, fmt='d', cmap='Blues', ax=ax,
                    xticklabels=['Invalid', 'Unhelp.','Useful','No able'], yticklabels=['Invalid', 'Unhelp.','Useful','No able'])
        ax.set_xlabel('no sch')
        ax.set_ylabel('sch')
        
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    # Show the figure
    plt.show(block=False)
    plt.close()

    # compute stat no sch vs sch  at geneneration phase____________________________
    if 'G' in args.agent.task_id and ('H' in args.agent.task_id or 'E' in args.agent.task_id):
        # McNemar's test requires the contingency table format
        from statsmodels.stats.contingency_tables import mcnemar
        result = mcnemar(contingency_table, exact=False)
        print(f"McNemar Statistic: {result.statistic:.4f}")
        log(f"P-value: {result.pvalue:.4f}")
        if result.pvalue < 0.05:
            print("Significant difference in performance (p < 0.05)")
        else:
            print("No significant difference in performance (p >= 0.05)")
            
        SQ_stats.at[idx_repetition,f'mcnemar_test_llm_sch'] = result.pvalue
        SQ_stats.at[idx_repetition,f'perc_sch_chosen'] = np.sum(SQ_df_pred['kind_choice'] == 'sch') / len(SQ_df_pred)    
        # save
        help_save(log,args,SQ_stats,'SQ_stat', kind='data', paper_bool = False)
        
        #title
        #set title fig    
        fig.suptitle(
        f"{args.name}\n"
        f"Percentage of 'sch': {round(np.sum(SQ_df_pred['kind_choice'] == 'sch') / len(SQ_df_pred), 2)}    "
        f"McNemar Test no sch vs sch gene: {round(SQ_stats.at[idx_repetition,'mcnemar_test_llm_sch'], 4)}    ",
        fontsize=16, fontweight='bold', color='darkblue')
    else:    
        #set title fig    
        fig.suptitle(
        f"{args.name}",
        fontsize=16, fontweight='bold', color='darkblue')
        
    help_save(log,args,fig,'ana_4'+str(idx_repetition), kind='fig')
        

def ana_5(SQ_data_pred,SQ_df_pred,SQ_stats,idx_repetition,log, args):
    def get_len_prompt(prompt):
        # Tokenize the string
        tokens = smart_tokenize.tokenize(prompt)
        # Count the number of tokens
        return len(tokens)
    #compute corelation between the len of prompt of llm and the performance
    import ast
    from transformers import AutoTokenizer
    tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")
    #load data ground truth
    SQ_data = pd.read_csv('DATA/proc/sq/data.csv')
    #  before choice,  no sch__________________________________________________
    df_for_correlation_1 = pd.DataFrame([SQ_data_pred.at[idx_repetition,'Q_eff']=='Useful'], columns=['Perf']) 
    prompt_len_temp = []
    for idx_sq, sq in enumerate(SQ_data_pred['sq']):
        prompt_len_temp.append(get_len_prompt(ast.literal_eval(sq)[0]['prompt']))
    df_for_correlation_1 = pd.concat([df_for_correlation_1, pd.DataFrame(prompt_len_temp, columns=['prompt len'])], axis=1)
    
    #  before choice,  sch__________________________________________________

    # Create boolean list for performance column
    perf_list = (SQ_df_pred['Q_eff'] == 'Useful').tolist()

    # Generate prompt lengths
    prompt_len_temp = []
    for idx_essay, essay_id in enumerate(SQ_data_pred['essay_id']):
        essay = SQ_data_pred.loc[SQ_data_pred['essay_id'] == essay_id, 'essay_text'].values[0]
        schemes = ast.literal_eval(SQ_data.loc[SQ_data['essay_id'] == essay_id, 'schemes'].values[0])
        
        prompt = prompt_question_sch(
            essay,
            args.agent.nb_questions,
            sch_list=schemes,
            nb_shot=0,
            eg_list=[],
            topic=None,
            log=log,
            idx_essay=idx_essay,
            idx_repetition=idx_repetition,
            task='H'
        )
        prompt_len_temp.extend([get_len_prompt(prompt)]*3)

    # Build the final dataframe
    df_for_correlation_2 = pd.DataFrame({
        'Perf': perf_list,
        'prompt len': prompt_len_temp
    })


    
    # #  rand choice, __________________________________________________
    # df_for_correlation_3 = pd.Dataframe([SQ_stats.at[idx_repetition,'useful_before_sch_mean']], columns=['useful_rand']) 
    # prompt_len_temp = []
    # for idx_essay, essay_id in enumerate(SQ_data_pred['essay_id']):
    #     essay = SQ_data_pred.loc[SQ_data_pred['essay_id'] == essay_id, 'essay_text'].values[0]
    #     prompt = prompt_question_sch(essay,args.agent.nb_questions,sch_list =ast.literal_eval(SQ_data.loc[SQ_data['essay_id'] == essay_id, 'schemes'].values[0]), nb_shot=0, eg_list=[],topic = None,log=log,idx_essay=idx_essay, idx_repetition=idx_repetition,task ='H')
    #     prompt_len_temp.append(get_len_prompt(prompt))
    # df_for_correlation_3 = pd.concat([df_for_correlation_3, pd.DataFrame(prompt_len_temp, columns=['prompt len'])], axis=1)

    
    # #  rand choice, __________________________________________________
    # df_for_correlation_4 = pd.Dataframe([SQ_stats.at[idx_repetition,'useful_before_sch_mean']], columns=['useful']) 
    # prompt_len_temp = []
    # for idx_essay, essay_id in enumerate(SQ_data_pred['essay_id']):
    #     essay = SQ_data_pred.loc[SQ_data_pred['essay_id'] == essay_id, 'essay_text'].values[0]
    #     prompt = prompt_question_sch(essay,args.agent.nb_questions,sch_list =ast.literal_eval(SQ_data.loc[SQ_data['essay_id'] == essay_id, 'schemes'].values[0]), nb_shot=0, eg_list=[],topic = None,log=log,idx_essay=idx_essay, idx_repetition=idx_repetition,task ='H')
    #     prompt_len_temp.append(get_len_prompt(prompt))
    # df_for_correlation_4 = pd.concat([df_for_correlation_4, pd.DataFrame(prompt_len_temp, columns=['prompt len'])], axis=1)
    
    
    # #################################################
    # Set up the figure with 4 subplots
    fig, axes = plt.subplots(2, 3, figsize=(14, 12), dpi=100)
    fig.suptitle('Corr len prompt and perf'+args.name, fontsize=20, fontweight='bold', y=1.02)

    # Customize seaborn style for aesthetics
    sns.set_style("white")
    cmap = sns.diverging_palette(220, 20, as_cmap=True)

    # Plot 1:
    sns.heatmap(df_for_correlation_1, ax=axes[0, 0], annot=True, cmap=cmap, vmin=-1, vmax=1, 
                square=True, linewidths=0.5, linecolor='gray', 
                annot_kws={"size": 12, "weight": "bold"}, cbar_kws={'shrink': .5})
    axes[0, 0].set_title('no sch', fontsize=14, pad=10)

    # Plot 2: 
    sns.heatmap(df_for_correlation_2, ax=axes[0, 1])
    axes[0, 1].set_title('sch', fontsize=14, pad=10)

    # Plot 3: 
    sns.heatmap(df_for_correlation_3, 
                ax=axes[1, 0], annot=True, cmap=cmap, vmin=-1, vmax=1, 
                square=True, linewidths=0.5, linecolor='gray', 
                annot_kws={"size": 12, "weight": "bold"}, cbar_kws={'shrink': .5})
    axes[1, 0].set_title('rand', fontsize=14, pad=10)

    # Plot 4: Series 2 Self-Correlation (diagonal-like)
    sns.heatmap(df_for_correlation_4, 
                ax=axes[1, 1], annot=True, cmap=cmap, vmin=-1, vmax=1, 
                square=True, linewidths=0.5, linecolor='gray', 
                annot_kws={"size": 12, "weight": "bold"}, cbar_kws={'shrink': .5})
    axes[1, 1].set_title('final', fontsize=14, pad=10)

    # Adjust layout for readability
    plt.tight_layout()

    # Enhance aesthetics
    for ax in axes.flat:
        ax.tick_params(axis='both', which='major', labelsize=10, rotation=45)
        ax.set_xlabel('')
        ax.set_ylabel('')

    # Display the plot
    plt.show()