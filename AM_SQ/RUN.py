#from UTILS import *
from UTILS.util_data import *
#from util_model import *
from UTILS.AM.util_eval_AM import *
from UTILS.util import *
from UTILS.util_prompts_llm import *
from UTILS.util_inference import *
from UTILS.util_proc_text import *
from UTILS.util_augm_kn import *
from datetime import datetime
import logging
import pandas as pd
logging.getLogger('transformers.modeling_utils').setLevel(logging.ERROR)  # Suppress specific warnings
import time
timezone = pytz.timezone('CET')
    
def set_name_run(args):
    #set the name of the run: args.setting and args.name _____________________________________________________________________________________    
    # Set model ID name
    model_id_name = ""
    for task in args.agent.task_id.split('__'):
        model_attr = getattr(args.agent.model, task, None)
        if model_attr:
            model_id_name += clean_model_name(model_attr)


    # set setting name
    args.setting = model_id_name+'_R'+str(args.run.nb_repetition) +'_'+args.data.name+\
        str(args.run.nb_select_data) + '_'+'S'*(1-args.agent.segm_given)+args.agent.task_id +'_Q'*args.run.id.SQ+str(args.agent.nb_questions)*args.run.id.SQ # '_EG'+str(args.nb_shot)+'_'+args.eg_prompt_id 
        
    #grab the date and hour to name the run
    timezone = pytz.timezone('CET')
    now = datetime.now(timezone)
    date_hour_str = now.strftime('%Y%m%d%H%M%S')# Format as a string 'YYYY-MM-DD HH'
    args.name = date_hour_str+'_'+args.setting+args.run.spe_setting_name[0] 
        
    #create folder to sort the results of this run________________________________________________________________
    args.run.dir_save = f"{args.run.dir_save}/{args.name}/"
    os.makedirs(args.run.dir_save, exist_ok=True)
    
    return args


def set_run(args,run_type):
    import RUN
    import ANA
     
    #no a specific run, change the parameters here __________________________________________
    if run_type == 'no': 
        args = RUN.main(args)
        if args.run.id.ana:
            args = ANA.main(args)
    #_________________________________________________________________________________________
    elif run_type == 'all':
        if args.data.name == 'fb' or args.data.name == 'aaec':
            i = 0
            #to change +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
            AM_model_P = ['llama3.1','qwen2.5','gemma2','qwen3','qwen3:14b']#['gemma2','gemma3:12b']#['gemma2','gemma3:12b']
            #AM_models_T = ['llama3.1','qwen2.5','gemma2','qwen3','qwen3:14b']#['gemma2','gemma3:12b']#['gemma2','gemma3:12b']
            #AM_models_L = ['llama3.1','qwen2.5','gemma2','qwen3','qwen3:14b']#['gemma2','gemma3:12b']#['gemma2','gemma3:12b']
            nb_shot_list = [0]
            task_list = ['S_P']
            #++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
            for idx_P, model_id in enumerate(AM_model_P):
                    for task_id in task_list:
                        for nb_shot in nb_shot_list:
                                    i+=1
                                    # set common args
                                    print('\033[35m ALL RUN ' + str(i)+ '/'+str(len(nb_shot_list)*len(nb_shot_list)*len(AM_model_P)) +\
                                        ' :  '+ str(model_id) + ' '+ str(nb_shot) + ' '+ str(task_id)+ ' ' + '\033[0m')
                                    print('______________________________________________________________________________________'
                                        + '\033[0m')   

                                    args.agent.task_id = task_id
                                    args.agent.prompt_config.nb_shot = nb_shot
                                    args.agent.model.P = model_id
                                    args.run.dir_save = set_dir_save(args)
                                    args = RUN.main(args)
                                    if args.run.id.ana:
                                        args = ANA.main(args) 
                                        
        elif args.data.name == 'sq':
            i = 0
            #to change +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
            nb_questions_list = [6,8,10]#[6,8, 10]
            model_id_list_SQ_gene = ['llama3.1']
            model_id_list_SQ_choice = ['gemma2']
            nb_shot_list = [0]
            task_list = ['T']#['G_E_C']#,'E_C'] #['T','Q','T_Q','S__T','S__Q','S__T_Q']
            print(model_id_list_SQ_gene)
            print(nb_shot_list)
            print(task_list)
            print(nb_questions_list)
            #++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
            for nb_questions in nb_questions_list:
                for idx, model_id in enumerate(model_id_list_SQ_gene):
                    for idx_choice, model_id_choice in enumerate(model_id_list_SQ_choice):
                        for nb_shot in nb_shot_list:
                            for task_id in task_list:
                                i+=1
                                if not (task_id == 'G' and idx_choice > 0):
                                    # set common args
                                    print('\033[35m ALL RUN ' + str(i)+ '/'+str(len(model_id_list_SQ_gene)*len(nb_shot_list)*len(task_list)*len(nb_questions_list)*len(model_id_list_SQ_choice)) +\
                                        ' :  '+ str(model_id) + ' '+ str(nb_shot) + ' '+ str(task_id)+ ' '+ str(nb_questions)+ ' '+ str(model_id_choice) + '\033[0m')
                                    print('______________________________________________________________________________________'
                                        + '\033[0m')   
                                    args.agent.nb_questions = nb_questions 
                                    args.agent.model.C = model_id
                                    if task_id == 'G' and idx_choice == 0:
                                        args.agent.model.C = None
                                    else:
                                        args.agent.model.C = model_id_choice
                                    args.agent.task_id = task_id
                                    
                                    args.agent.prompt_config.nb_shot = nb_shot
                                    #args.run.dir_save = './RESULT/temp/' #reset the dir_save because modify each time new run 
                                    #args.run.dir_save = './RESULT/temp/'+  args.data.name + '/'+model_id.replace('/','_')
                                    args.run.dir_save ='./RESULT/temp/'+  args.data.name + '/'+args.agent.task_id+'/'+args.agent.model.G.replace('/','_')
                                    args = RUN.main(args)
                                    if args.run.id.ana:
                                        args = ANA.main(args) 
    else:
        raise ValueError('run_type not recognized')
        sys_exit()
    # end if run_type == 'no':  
    return args
 
def save_run(log, args, idx_repetition, df_list, data_list, failure_count=0, retry_counts=0,start_global_time=None,state=' FINAL'):
    if args.run.id.AM:
        # Flatten each df_dict into a DataFrame first
        dfs = [pd.DataFrame(d) for d in df_list]
        df_pred = pd.concat(dfs, ignore_index=True)
        help_save(log,args,df_pred,'df_'+str(idx_repetition),kind = 'data')  
    datas = [pd.DataFrame(d) for d in data_list]
    data_pred = pd.concat(datas, ignore_index=True)
    help_save(log,args,data_pred,'data_'+str(idx_repetition),kind = 'data')
    
    # post proc: compute nb failure and duration and save arg
    log('Number of essay that did not work: '+str(len(args.run.selected_data[idx_repetition])-len(data_pred['essay_id'].unique()))
        + ' over '+str(len(args.run.selected_data[idx_repetition]))+ ' essays selected')
    args.stat.failure_count[idx_repetition] = failure_count
    args.stat.retry_counts[idx_repetition] = retry_counts
    args.stat.tot_duration[idx_repetition] = (round((time.time() - start_global_time)/60,2)) 
            
    #if own store data in args
    if args.data.name == 'own':
        if args.run.id.AM:
            args.output.annotated_essay = data_pred['essay_ann'].to_list()[0]
            args.output.arg_type = df_pred['arg_type'].to_list()
            args.output.arg_eff = df_pred['arg_eff'].to_list()
            args.output.arg_text = df_pred['arg_text'].to_list()
            args.output.arg_id = df_pred['arg_id'].to_list()
        if args.run.id.SQ:   
            #TODO
            args.output.final_output = data_pred['quest'].to_list()[0]
            
    # save args
    help_save(log=log,args=args,kind = 'args')
    log(state+ ' SAVE')
    return args

 
def inference(log,args,idx_repetition,start_time,idx_essay,essay,essay_id,LLMs,augm_kn):
    """
    Perform Argument Mining inference on an essay: segmentation, type, quality, and critical questions.
    Returns: df_dict, data_dict, pip.retry
    """
    def extend_list_if_none(pip, attr_name, temp_attr_name):
        """Extend the list attribute if it is None, otherwise append the temp attribute."""
        if getattr(pip, attr_name) is None:
            setattr(pip, attr_name, [])
        getattr(pip, attr_name).extend(getattr(pip, temp_attr_name))

    ###get the predicted segmenntation, type and quality of each argument of the essay, and related critical questions ###
    pip = Pipeline(log,args,idx_repetition,start_time,idx_essay,essay,essay_id,LLMs,augm_kn)
    
    # I. PERFORM AM INFERENCE ==============================================================================================
        


    if args.run.id.AM == True:
        
        # 1. Get the position_______________________________________________________________________________________________________
        if 'P' in args.agent.task_id: # if 'P' in args.agent.task_id:
            pip.get_position() 
            if pip.arg_P_temp is None: # after max_retries the output is still not correct
                return None, None, None
            if pip.arg_P is None:
                pip.arg_P = pip.arg_P_temp
                
        para_list, para_ann_list = [pip.essay], [pip.essay_ann] # default values if args.run.id.lvl_para is False
        
        # 2. Get the segmentation, type and quality, loop over the paragraphs if args.agent.prompt_config.lvl_para is True, else only one turn ______________________________________________________    
        # Get the paragraphs if args.agent.prompt_config.lvl_para is True, else only one turn ______________________________________________________
        if args.agent.prompt_config.lvl_para: 
            para_list = extract_segments(pip.essay, r'<para-body>(.*?)</para-body>', rm_tags_bool=True)
            para_ann_list = extract_segments(pip.essay_ann, r'<para-body>(.*?)</para-body>', rm_tags_bool=True)

        for para, para_ann in zip(para_list, para_ann_list):
            pip.essay, pip.essay_ann = para, para_ann
            #Get segmentation if perform it alone______________________________________________________________________________________
            if  'S__' in args.agent.task_id: 
                pip.get_segmentation()
                if (pip.llm_output is None) or (pip.arg_S_temp is None): # after max_retries the output is still not correct
                    return None, None, None
                extend_list_if_none(pip, 'arg_S', 'arg_S_temp')
                
            elif args.agent.segm_given == True: # if segmentation is not given, get it
                pattern_inline = re.compile(r"(?P<segment>.*?)(?:\s*)<(?P<label>[A-Za-z]+)>", re.DOTALL)
                matches = pattern_inline.findall(pip.essay_ann)
                pip.arg_S_temp = [m[0].strip() for m in matches]
                pip.arg_S_temp = [s.lstrip('. ').strip() for s in pip.arg_S_temp]        
                
            # Get the types link and quality of the segments___________________________________________________________________________
            if 'T' in args.agent.task_id or 'Q' in args.agent.task_id:
                pip.get_type_n_quality()
                
                if (pip.llm_output == None) or ('S' not in args.agent.task_id and pip.arg_S_temp is None) or ('T' in args.agent.task_id and pip.arg_T_temp is None) or ('Q' in args.agent.task_id and pip.arg_Q_temp is None): # after max_retries the output is still not correct
                    return None, None,None

                if 'T' in args.agent.task_id: extend_list_if_none(pip, 'arg_T', 'arg_T_temp')
                if 'Q' in args.agent.task_id: extend_list_if_none(pip, 'arg_Q', 'arg_Q_temp')
                if pip.args.agent.segm_given == False: extend_list_if_none(pip, 'arg_S', 'arg_S_temp')
            # end if 'T' in args.agent.task_id or 'Q' in args.agent.task_id: 
        #end  for para, para_ann in zip(para_list, para_ann_list):
        pip.essay_ann = pip.build_annotated_essay()
    else: #if args.run.id.AM == True:
        pip.essay_ann  = args.output.annotated_essay
    #end if args.run.id.AM == True:
        
    # II GET GENERATED QUESTIONS ==============================================================================================
    if 'G' in args.agent.task_id:
            pip.get_questions()
        
            if (pip.arg_G_temp is None): # after max_retries the output is still not correct
                return None, None, None
            else: 
                pip.arg_G = pip.arg_G_temp
    # III GET FINAL OUTPUT ______________________________________________________________________________________
    for tag in ['F', 'U']:
        if tag in args.agent.task_id:
            final_output, counter = pip.get_final_output()
            break
    # III. STORE #########################################################################################################
    try:
        df_dict, data_dict =  pip.store_as_dict()     
    except Exception as e:  
        log('Error in the storage of the prediction {e}')
        return None, None, None, 
    
    return df_dict, data_dict, pip.retry

def main(args):
    # I. INITIALIZATION TASK ###############################################################################
    start_global_time = time.time()
    failure_count = 0 # count the number of essay that did not work accrose the repetition
    
    # set further arguments in args and set log__________________________________________________________
    args = set_name_run(args)
    log = Log(args.run.dir_save+args.name+".log", time_key=True)
    log('NAME OF THE RUN: '+args.name)
    log(str(args))
    
    #II. RUN PREDICTION ##########################################################################################
    for idx_repetition in range(args.run.nb_repetition):
        
        log('************************************************************************')
        log('Repetition number: '+str(idx_repetition))
        
        # 1. initialisation prediction dataframes
        df_list= []
        data_list = []
        retry_counts = 0 # count the number of retries for each repetition
        
        # 2. set the seed
        seed_everything(args.run.seed[idx_repetition])
        
        # 3. load and grab a sample
        data, df = load_data(args, idx_repetition,timezone)
            
        # 4. set the additional knowledge no spe to the essay
        augm_kn = set_augm_kn(args,data, df, augm_kn = None, essay_id= None)
        
        # 5. set the LLMs  
        LLMs = set_llm_models(args,log,idx_repetition)
        
        # 6. loop over the essay
        for idx_essay, essay_id in enumerate(data['essay_id']):#loop over essay
            
            # a. init__________________________________________________________________________________________________________
            start_time = time.time() #start the time of this essay 
            now = datetime.now(timezone)
            log( now.strftime('%Hh %M min %Ss')+ '  '+args.name + '   '+ str(idx_repetition) + '   essay #'+ str(idx_essay)+ '      ID: '+str(essay_id))
            
            if args.data.name == 'aaec':
                if args.run.id.double_labels:
                    essay = data.loc[data['essay_id'] == essay_id, 'essay_text'].values[0]
                else:
                    essay = data.loc[data['essay_id'] == essay_id, 'essay_text_extended'].values[0]
            elif args.data.name == 'own':
                essay = args.input.essay
            # b. Set the knowledge spe to the essay _____________________________________________________________________________
            augm_kn = set_augm_kn(args,data, df, augm_kn = augm_kn, essay_id= essay_id)
            
            # c. Prediction task segmentation type and generate critical question__________________________________________________ 
            df_dict, data_dict, retry_counter = inference(log,args,idx_repetition,start_time,idx_essay,essay,essay_id,LLMs,augm_kn)
         
            # d. Store the prediction in the list if it worked____________________________________________________
            if data_dict is None: #if didn't work
                log.error_log('No pred for essay '+str(essay_id) +  ' duration: '\
                    +str(round((time.time() - start_time)/60,2))+' min',show_bool =True,content='')
                failure_count += 1
            else: #if worked -> store
                retry_counts += sum(retry_counter.values())
                df_list.append(df_dict)
                data_list.append(data_dict)
                log('Duration of the prediction: '+data_dict['duration'][0]+' min')
                log('################################################################################################################################')
            #end if (df_pred_essay is None and args.run.id.AM) or ( args.run.id.AM== False and  (data_pred_essay is None or quest_pred_essay is None)): #if didn't work
            
            # # e. Intermediate save: at the fourth and the middle of the total number of essay save the prediction
            if (len(data['essay_id'])>10 and  (len(data['essay_id'])<50) and ( idx_essay == len(data['essay_id'])//2)) \
                or (len(data['essay_id'])>50 and (idx_essay == len(data['essay_id'])//4 or idx_essay == len(data['essay_id'])//2 or \
                idx_essay == 3*len(data['essay_id'])//4)):
                args = save_run(log, args, idx_repetition, df_list, data_list, failure_count, retry_counts,start_global_time,state=' INTERMEDIATE')
        #end for i, essay_id in enumerate(data['essay_id']):
        
        # 7. save of this repetition______________________________________________________________________________________
        args = save_run(log, args, idx_repetition, df_list, data_list, failure_count, retry_counts,start_global_time,state=' FINAL')
        log('End of the repetition. Failure count: '+str(failure_count))
        
    #end for idx_repetition in range(args.run.nb_repetition):

    #III. SAVE THE RESULTS ###############################################################################
    log('End of the run '+args.name +'\n Duration: '+ str(sum(args.stat.tot_duration)/args.run.nb_repetition) +
        'min.\nNumber of essay that did not work: '+str(sum(args.stat.failure_count)/args.run.nb_repetition) +
        '\nRetry count: '+ str(sum(args.stat.retry_counts)/args.run.nb_repetition))
    
    return args