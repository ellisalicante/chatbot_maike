from UTILS.AM.util_eval_AM import *
from UTILS.util_data import *
from  UTILS.util import *
import matplotlib.pyplot as plt
import seaborn as sns
from UTILS import *


def plot_cm_report_mean_cv(CM_MEAN,CM_STD, CM_CV,DF_MEAN,DF_STD, DF_CV,log,args,retry_mean, retry_std,
                            query_type, std_plot_bool=True,paper_bool =False):
    import matplotlib
    matplotlib.rcParams.update({'font.size': 10})
    
    #Choice colormap
    if query_type == 'type':
        cmap = plt.cm.Greens
    elif query_type == 'eff':
        cmap = plt.cm.Blues
    else:
        cmap = plt.cm.Reds

    if 1:#args.run.nb_repetition > 1:
        fig, axes = plt.subplots(2, 2, figsize=(16, 10))
        ax1, ax2, ax3, ax4 = axes.flatten()
        #CM_____________________________________________________
        sns.heatmap(CM_MEAN, annot=True, cmap=cmap, fmt=".2f", cbar_kws={'label': 'Score'}, ax=ax1,
                    xticklabels=CM_MEAN.columns, yticklabels=CM_MEAN.index, annot_kws={'size': 8})
        ax1.set_title(f"{query_type} — Confusion Matrix Mean")
        ax1.set_xlabel("Predicted")
        ax1.set_ylabel("True")
        ax1.tick_params(axis='x', rotation=0)
        ax1.tick_params(axis='y', rotation=0)
        
        sns.heatmap(CM_STD, annot=True, cmap=cmap, fmt=".2f", cbar_kws={'label': 'STD'}, ax=ax3,
                    xticklabels=CM_STD.columns, yticklabels=CM_STD.index, annot_kws={'size': 8})
        ax3.set_title(f"{query_type} — Confusion Matrix STD")
        ax3.set_xlabel("Predicted")
        ax3.set_ylabel("True")
        ax3.tick_params(axis='x', rotation=0)
        ax3.tick_params(axis='y', rotation=0)
        
        # sns.heatmap(CM_STD, annot=True, cmap=cmap, fmt=".2f", vmin=vmin, vmax=vmax, cbar_kws={'label': 'Score'}, ax=ax3,annot_kws={'size': 8},)
        # ax3.set_title(query_type + ' report mean')
        # ax3.set_xlabel("Metrics")
        # ax3.set_ylabel("Labels")
        # ax3.tick_params(axis='x', rotation=45)#,labelsize=8) 
        # ax3.tick_params(axis='y',)# labelsize=8) 

        # Mean confusion matrix
        # #disp_type = ConfusionMatrixDisplay(confusion_matrix=CM_MEAN)# display_labels=args.type_labels)
        # #disp_type.plot(cmap=cmap, ax=ax1,colorbar=False)
        # sns.heatmap(CM_MEAN, annot=True, cmap=cmap, fmt=".2f", cbar_kws={'label': 'Score'}, ax=ax1,annot_kws={'size': 8},)
        # ax1.set_title(query_type + ' CM mean')
        # ax1.tick_params(axis='x', rotation=45,)#labelsize=8) 
        # ax1.tick_params(axis='y',)# labelsize=8)  

        # REPORT_____________________________________________________
        try:
            DF_MEAN =DF_MEAN*100 # Convert to percentage
            DF_MEAN['support'] = DF_MEAN['support']/100
            # Set vmin and vmax based on the first three columns (precision, recall, f1-score)
            metrics_cols = ['precision', 'recall', 'f1-score']
            vmin = DF_MEAN[metrics_cols].min().min()
            vmax = DF_MEAN[metrics_cols].max().max()
        except: 
            vmin = 0
            vmax = 100
        # # df mean
        sns.heatmap(DF_MEAN, annot=True, cmap=cmap, fmt=".2f", vmin=vmin, vmax=vmax,
                    cbar_kws={'label': 'Score (%)'}, ax=ax2,
                    xticklabels=DF_MEAN.columns, yticklabels=DF_MEAN.index, annot_kws={'size': 8})
        ax2.set_title(f"{query_type} — Report Mean (%)")
        ax2.set_xlabel("Metrics")
        ax2.set_ylabel("Labels")
        ax2.tick_params(axis='x', rotation=0)
        ax2.tick_params(axis='y', rotation=0)
        
        # df std
        sns.heatmap(DF_STD, annot=True, cmap=cmap, fmt=".2f",
                    cbar_kws={'label': 'STD (%)'}, ax=ax4,
                    xticklabels=DF_STD.columns, yticklabels=DF_STD.index, annot_kws={'size': 8})
        ax4.set_title(f"{query_type} — Report STD (%)")
        ax4.set_xlabel("Metrics")
        ax4.set_ylabel("Labels")
        ax4.tick_params(axis='x', rotation=0)
        ax4.tick_params(axis='y', rotation=0)
        # sns.heatmap(DF_MEAN, annot=True, cmap=cmap, fmt=".2f", vmin=vmin, vmax=vmax, cbar_kws={'label': 'Score'}, ax=ax2,annot_kws={'size': 8},)
        # ax2.set_title(query_type + ' report mean')
        # ax2.set_xlabel("Metrics")
        # ax2.set_ylabel("Labels")
        # ax2.tick_params(axis='x', rotation=45)#,labelsize=8) 
        # ax2.tick_params(axis='y',)# labelsize=8) 
        
        # # df std
        # sns.heatmap(DF_STD, annot=True, cmap=cmap, fmt=".2f", vmin=vmin, vmax=vmax, cbar_kws={'label': 'Score'}, ax=ax4,annot_kws={'size': 8},)
        # ax4.set_title(query_type + ' report mean')
        # ax4.set_xlabel("Metrics")
        # ax4.set_ylabel("Labels")
        # ax4.tick_params(axis='x', rotation=45)#,labelsize=8) 
        # ax4.tick_params(axis='y',)# labelsize=8) 
        
        fig.suptitle(args.name+ '\n #failure: ' + str(args.stat.failure_count)+' / '+ str(args.run.nb_select_data)+'  retry: '+ str(retry_mean)+ '+/-' + str(retry_std) +
                    ' Duration: ' + str(args.stat.tot_duration)+ ' min')


        plt.tight_layout(rect=[0, 0, 1, 0.96])
        #plt.tight_layout()
        plt.show(block=False)
        if not args.run.id.plot:
            plt.close()
        
        help_save(log,args,fig,query_type+'_cm_report_mean_cv', kind='fig')

        log(query_type+' CM and report mean and cv plotted')
        
        
        #     log(query_type+' CM and report mean and cv plotted')
        # else: 
        #     log(query_type+' CM and report mean and cv not plotted')
            #     # Create a figure with two subplots side by side
            #     fig, axes = plt.subplots(2, 3, figsize=(14, 8))
            #     ax1, ax2, ax3, ax4, ax5, ax6 = axes.flatten()
            #     #CM_____________________________________________________
            #     # Mean confusion matrix
            #     #disp_type = ConfusionMatrixDisplay(confusion_matrix=CM_MEAN)# display_labels=args.type_labels)
            #     #disp_type.plot(cmap=cmap, ax=ax1,colorbar=False)
            #     sns.heatmap(CM_MEAN, annot=True, cmap=cmap, fmt=".2f", cbar_kws={'label': 'Score'}, ax=ax1,annot_kws={'size': 8},)
            #     ax1.set_title(query_type + ' CM mean')
            #     ax1.tick_params(axis='x', rotation=45,)#labelsize=8) 
            #     ax1.tick_params(axis='y',)# labelsize=8)  

            #     # CV confusion matrix
            #     #disp_type = ConfusionMatrixDisplay(confusion_matrix=CM_CV)# display_labels=args.type_labels)
            #     #disp_type.plot(cmap=cmap, ax=ax2,colorbar=False)
            #     sns.heatmap(CM_STD, annot=True, cmap=cmap, fmt=".2f", cbar_kws={'label': 'Score'}, ax=ax2,annot_kws={'size': 8},)
            #     ax2.set_title(query_type + ' CM STD')
            #     ax2.tick_params(axis='x', rotation=45)#,labelsize=8) 
            #     ax2.tick_params(axis='y', )#labelsize=8) 
                
            #     # CV confusion matrix
            #     #disp_type = ConfusionMatrixDisplay(confusion_matrix=CM_CV)# display_labels=args.type_labels)
            #     #disp_type.plot(cmap=cmap, ax=ax2,colorbar=False)
            #     sns.heatmap(CM_CV, annot=True, cmap=cmap, fmt=".2f", cbar_kws={'label': 'Score'}, ax=ax3,annot_kws={'size': 8},)
            #     ax3.set_title(query_type + ' CM CV')
            #     ax3.tick_params(axis='x', rotation=45)#,labelsize=8) 
            #     ax3.tick_params(axis='y', )#labelsize=8) 

            #     # REPORT_____________________________________________________
            #     # Set vmin and vmax based on the first three columns (precision, recall, f1-score)
            #     try:
            #         vmin = DF_MEAN[['precision', 'recall', 'f1-score']].min().min()
            #         vmax = DF_MEAN[['precision', 'recall', 'f1-score']].max().max()
            #     except: 
            #         vmin = 0
            #         vmax = 1
            #     # mean
            #     sns.heatmap(DF_MEAN, annot=True, cmap=cmap, fmt=".2f", vmin=vmin, vmax=vmax, cbar_kws={'label': 'Score'}, ax=ax4,annot_kws={'size': 8},)
            #     ax4.set_title(query_type + ' report mean')
            #     ax4.set_xlabel("Metrics")
            #     ax4.set_ylabel("Labels")
            #     ax4.tick_params(axis='x', rotation=45)#,labelsize=8) 
            #     ax4.tick_params(axis='y',)# labelsize=8) 

            #     # CV heatmap 
            #     try:
            #         vmin = DF_STD[['precision', 'recall', 'f1-score']].min().min()
            #         vmax = DF_STD[['precision', 'recall', 'f1-score']].max().max()
            #     except: 
            #         vmin = 0
            #         vmax = 1

            #     sns.heatmap(DF_STD, annot=True, cmap=cmap, fmt=".2f",  vmin=vmin, vmax=vmax,cbar_kws={'label': 'Score'}, ax=ax5,annot_kws={'size': 8},)
            #     ax5.set_title(query_type + ' report STD ')
            #     ax5.set_xlabel("Metrics")
            #     ax5.set_ylabel("Labels")
            #     ax5.tick_params(axis='x', rotation=45)#,labelsize=8) 
            #     ax5.tick_params(axis='y',)# labelsize=8) 
                
            #     # CV heatmap
            #     try: 
            #         vmin = DF_CV[['precision', 'recall', 'f1-score']].min().min()
            #         vmax = DF_CV[['precision', 'recall', 'f1-score']].max().max()
            #     except:
            #         vmin = 0
            #         vmax = 1
                    
            #     sns.heatmap(DF_CV, annot=True, cmap=cmap, fmt=".2f",  vmin=vmin, vmax=vmax,cbar_kws={'label': 'Score'}, ax=ax6,annot_kws={'size': 8},)
            #     ax6.set_title(query_type + ' report CV ')
            #     ax6.set_xlabel("Metrics")
            #     ax6.set_ylabel("Labels")
            #     ax6.tick_params(axis='x', rotation=45)#,labelsize=8) 
            #     ax6.tick_params(axis='y',)# labelsize=8) 

            #     #fig.colorbar(ax1.images[0], ax=ax1, orientation='vertical')
            #     #fig.colorbar(ax2.images[0], ax=ax2, orientation='vertical')   
            #     fig.suptitle(args.name + '\n #Retry: ' + nb_echec+' / '+ tot_inference+ 'args. Tot duration: ' + tot_duration)
            #     plt.tight_layout()
                
            #     plt.show(block=False)block=False)
            #     help_save(log,args,fig,query_type+'_cm_report_mean_cv', kind='fig')
            #     log(query_type+' CM and report mean and cv plotted')
            
            # # save if args save is True
            # elif paper_bool == True:
                
            #     #CM_____________________________________________________
            # if  query_type =='type ':
            #         fig, ax = plt.subplots( figsize=(5, 5))
            #         ax.tick_params(axis='x', labelsize=14, rotation=0)
            #         ax.xaxis.set_ticks_position('top')# Increase x-axis tick size and rotation
            #         for label in ax.get_xticklabels() + ax.get_yticklabels():  # Make all tick labels bold
            #             label.set_fontweight('bold')
            #         ax.tick_params(axis='y', labelsize=14,rotation=0)
            #         ax.xaxis.label.set_visible(False)
            #         ax.yaxis.label.set_visible(False)   
            #         for label in ax.get_yticklabels():  # Make all tick labels bold
            #             label.set_fontweight('bold')
            #         ax.tick_params(left=False, bottom=False, top=False, right=False)  # Hides all tick marks
            #         sns.heatmap(CM_MEAN.astype(int), cmap=cmap, ax=ax, cbar=False, annot=True,fmt="g",annot_kws={'size': 14, 'weight': 'bold'}, linewidths=0.4, linecolor='white',square=True)  
            #         plt.tight_layout()
            #         plt.show(block=False)
            #         help_save(log,args,fig,query_type+'_cm_mean', kind='fig',paper_bool=True)
                    
            #         fig, ax = plt.subplots( figsize=(5, 5))
            #         vmin = DF_MEAN[['precision', 'recall', 'f1-score']].min().min()
            #         vmax = DF_MEAN[['precision', 'recall', 'f1-score']].max().max()
            #         ax.tick_params(axis='x', labelsize=14, rotation=0.45)
            #         ax.xaxis.set_ticks_position('top')# Increase x-axis tick size and rotation
            #         for label in ax.get_xticklabels() + ax.get_yticklabels():  # Make all tick labels bold
            #             label.set_fontweight('bold')
            #         ax.tick_params(axis='y', labelsize=14,rotation=0)
            #         ax.xaxis.label.set_visible(False)
            #         ax.yaxis.label.set_visible(False)   
            #         for label in ax.get_yticklabels():  # Make all tick labels bold
            #             label.set_fontweight('bold')
            #         ax.tick_params(left=False, bottom=False, top=False, right=False)  # Hides all tick marks
            #         sns.heatmap(DF_MEAN.drop(DF_MEAN.columns[-1], axis=1), cmap=cmap, ax=ax, cbar=False, annot=True,vmin=vmin, vmax=vmax,annot_kws={'size': 14, 'weight': 'bold'}, linewidths=0.4, linecolor='white',square=False)  
            #         plt.tight_layout()
            #         plt.show(block=False)
            #         help_save(log,args,fig,query_type+'_report', kind='fig',paper_bool=True)
                    
            #      elif query_type =='eff ':
            #         fig, ax = plt.subplots( figsize=(3, 3))
            #         ax.tick_params(axis='x', labelsize=14, rotation=0)
            #         ax.xaxis.set_ticks_position('top')# Increase x-axis tick size and rotation
            #         for label in ax.get_xticklabels() + ax.get_yticklabels():  # Make all tick labels bold
            #             label.set_fontweight('bold')
            #         ax.tick_params(axis='y', labelsize=14,rotation=0)
            #         ax.xaxis.label.set_visible(False)
            #         ax.yaxis.label.set_visible(False)   
            #         for label in ax.get_yticklabels():  # Make all tick labels bold
            #             label.set_fontweight('bold')
            #         ax.tick_params(left=False, bottom=False, top=False, right=False)  # Hides all tick marks
            #         sns.heatmap(CM_MEAN.astype(int), cmap=cmap, ax=ax, cbar=False, annot=True,fmt="g",annot_kws={'size': 14, 'weight': 'bold'}, linewidths=0.4, linecolor='white',square=True)  
            #         plt.tight_layout()
            #         plt.show(block=False)
            #         help_save(log,args,fig,query_type+'_cm_mean', kind='fig',paper_bool=True)
                    
            #         fig, ax = plt.subplots( figsize=(5, 5))
            #         vmin = DF_MEAN[['precision', 'recall', 'f1-score']].min().min()
            #         vmax = DF_MEAN[['precision', 'recall', 'f1-score']].max().max()
            #         ax.tick_params(axis='x', labelsize=14, rotation=0.45)
            #         ax.xaxis.set_ticks_position('top')# Increase x-axis tick size and rotation
            #         for label in ax.get_xticklabels() + ax.get_yticklabels():  # Make all tick labels bold
            #             label.set_fontweight('bold')
            #         ax.tick_params(axis='y', labelsize=14,rotation=0)
            #         ax.xaxis.label.set_visible(False)
            #         ax.yaxis.label.set_visible(False)   
            #         for label in ax.get_yticklabels():  # Make all tick labels bold
            #             label.set_fontweight('bold')
            #         ax.tick_params(left=False, bottom=False, top=False, right=False)  # Hides all tick marks
            #         sns.heatmap(DF_MEAN.drop(DF_MEAN.columns[-1], axis=1), cmap=cmap, ax=ax, cbar=False, annot=True,vmin=vmin, vmax=vmax,annot_kws={'size': 14, 'weight': 'bold'}, linewidths=0.4, linecolor='white',square=False)  
            #         plt.tight_layout()
            #         plt.show(block=False)
            #         help_save(log,args,fig,query_type+'_report', kind='fig',paper_bool=True)
                    



        # else: 
        #         # Create a figure with two subplots side by side
        #     fig, axes = plt.subplots(1, 2, figsize=(14, 8))
        #     ax1, ax2 = axes.flatten()
        #     #CM_____________________________________________________
        #     # Mean confusion matrix
        #     #disp_type = ConfusionMatrixDisplay(confusion_matrix=CM_MEAN)# display_labels=args.type_labels)
        #     #disp_type.plot(cmap=cmap, ax=ax1,colorbar=False)
        #     sns.heatmap(CM_MEAN, annot=True, cmap=cmap, fmt=".2f", cbar_kws={'label': 'Score'}, ax=ax1,annot_kws={'size': 8},)
        #     ax1.set_title(query_type + ' CM mean')
        #     ax1.tick_params(axis='x', rotation=45,)#labelsize=8) 
        #     ax1.tick_params(axis='y',)# labelsize=8)  

        #     # REPORT_____________________________________________________
        #     DF_MEAN =DF_MEAN*100
        #     # Set vmin and vmax based on the first three columns (precision, recall, f1-score)
        #     try:
        #         vmin = DF_MEAN[['precision', 'recall', 'f1-score']].min().min()
        #         vmax = DF_MEAN[['precision', 'recall', 'f1-score']].max().max()
        #     except: 
        #         vmin = 0
        #         vmax = 100
        #     # mean
        #     sns.heatmap(DF_MEAN, annot=True, cmap=cmap, fmt=".2f", vmin=vmin, vmax=vmax, cbar_kws={'label': 'Score'}, ax=ax2,annot_kws={'size': 8},)
        #     ax2.set_title(query_type + ' report mean')
        #     ax2.set_xlabel("Metrics")
        #     ax2.set_ylabel("Labels")
        #     ax2.tick_params(axis='x', rotation=45)#,labelsize=8) 
        #     ax2.tick_params(axis='y',)# labelsize=8) 

        #     fig.suptitle(args.name + '\n #failure: ' + str(args.stat.failure_count)+' / '+ str(args.run.nb_select_data)+'  retry: '+ str(retry_count)+
        #                 ' Duration: ' + str(args.stat.tot_duration)+ ' min')
        #     plt.tight_layout()
            
        #     plt.show(block=False)
            
        #     help_save(log,args,fig,query_type+'_cm_report_mean_cv', kind='fig')
        #     # save if args save is True
        #     log(query_type+' CM and report mean and cv plotted')

 
            
            
            
                    