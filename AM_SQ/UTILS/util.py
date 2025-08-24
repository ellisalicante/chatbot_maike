import argparse
import pickle
import numpy as np
import torch
import pytz
import os
os.environ['PYTORCH_ENABLE_MPS_FALLBACK'] = '1'
import time
from datetime import datetime
import warnings
from colorama import Fore, Style
import random
import ollama
import json
import argparse
from tabulate import tabulate
from pprint import pprint
# Suppress the specific FutureWarning
warnings.simplefilter(action='ignore', category=FutureWarning)
def message_and_exit(message, color_code='\033[33m'):
    # Remove the condition from the function - it should always execute when called
    reset = '\033[0m'
    print(f"{color_code}{message}{reset}")
    os._exit(0)  # This will immediately terminate the program
    
def parse_args(essay='', chat_history='{}', essay_versions='{}', memory='{}', question_essay='',perf_AM=True):
    def str2bool(v):
        if isinstance(v, bool):
            return v
        if v.lower() in ('yes', 'true', 't', '1'):
            return True
        elif v.lower() in ('no', 'false', 'f', '0'):
            return False
        else:
            raise argparse.ArgumentTypeError('Boolean value expected.')
        
    def parse_json_safe(value, default=None):
        if not value or not value.strip():
            return default
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return default
        
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--perf_AM",
        type=str2bool,
        default=perf_AM,
        help="Enable argument mining and critical question generation. bool"
    )

    parser.add_argument(
        "--essay",
        type=str,
        default=essay,
        help="The essay to process. str"
    )

    parser.add_argument(
        "--chat_history",
        type=str,
        default=chat_history,
        help="Chat history in JSON string format."
    )

    parser.add_argument(
        "--essay_versions",
        type=str,
        default=essay_versions,
        help="Essay versions in JSON string format."
    )

    parser.add_argument(
        "--memory",
        type=str,
        default=memory,
        help="Memory content (arg) from previous pass on launch_mains in JSON string format."
    )

    parser.add_argument(
        "--question_essay",
        type=str,
        default=question_essay,
        help="  The question to answer in the essay str."
    )

    args_from_parser = parser.parse_args()

    # Parse JSON safely
    args_from_parser.chat_history = parse_json_safe(args_from_parser.chat_history, default={})
    args_from_parser.essay_versions = parse_json_safe(args_from_parser.essay_versions, default={})
    args_from_parser.memory = parse_json_safe(args_from_parser.memory, default={})
    print("Parsed arguments:", args_from_parser)
    return args_from_parser


        

#Initialization of the args class__________________________________________________________
from dataclasses import dataclass, field

@dataclass
class Data:
    name: str = field(metadata={"choice": "fb, sq, own, aaec"})
    dir_proc: str = field(default_factory=str,metadata={"description": " './DATA/proc/'+  data.name + '/'"})
    
    def __post_init__(self):
        # Ensure the directory ends with a slash
        if not self.dir_proc.endswith('/'):
            self.dir_proc += '/'
        # Ensure the name is lowercase
        self.name = self.name.lower()
        if self.name not in ['fb', 'sq', 'own', 'aaec']:
            raise ValueError("name must be one of: 'fb', 'sq', 'own', 'aaec'")
        self.dir_proc = './DATA/proc/' + self.name + '/'
        
@dataclass
class Model:
    S: str = field(default='llama3.1', metadata={"description": "model for segmentation"})
    P: str = field(default='llama3.1', metadata={"description": "model for position"})
    T: str = field(default='llama3.1', metadata={"description": "model for T"})
    Q: str = field(default='llama3.1', metadata={"description": "model for Q"})
    T_Q: str = field(default='llama3.1', metadata={"description": "model for T and Q"})
    L: str = field(default='llama3.1', metadata={"description": "model for L"})
    G: str = field(default='llama3.1', metadata={"description": "model for SQ generation"})
    C: str = field(default='gemma2', metadata={"description": "model for SQ choice"})
    F: str = field(default='gemma2', metadata={"description": "model for F"})  
        
    def __post_init__(self):
        models = ollama.list()
        valid_models = {model['model'] for model in models['models']}
        model_attributes = [self.S, self.T, self.L, self.G, self.C, self.F]
        for model_name in model_attributes:
            if model_name and 'gpt' not in model_name:  # Only check if model_name exists
                is_substring = any(model_name in valid_model
                    for valid_model in valid_models)
                if not is_substring:
                    print(f"Invalid model: {model_name}")
                    models = ollama.list()
                    headers = ["Model Name", "Size", "Modified"]
                    table = [[model['model'], model['size'], model['modified_at']] for model in models['models']]
                    print(tabulate(table, headers, tablefmt="grid"))
                    message_and_exit(f"'{model_name}' is not a valid model.")


@dataclass
class Prompt_config:
    lvl_para: bool = field( metadata={"description": "level of prediction: essay or paragraph"})
    stance: bool = field(default=False, metadata={"description": "whether to use stance in the prompt"})
    topic: bool = field(default=False, metadata={"description": "whether to use topic in the prompt"})
    nb_shot: int = field(default=0, metadata={"description": "number of examples to use for the prompt"})   


    
@dataclass
class Agent:
    #label_dict: dict
    model: Model
    prompt_config: Prompt_config
    output_format: dict = field( metadata={"description": "output format for each task"})
    segm_given: bool = field(metadata={"description": "whether the segmentation is given or not"})
    task_id: str = field(metadata={"description": "P S T Q L G H E F U"})
    eg_prompt_id: str = field(default='', metadata={"description": "eg prompt id, default is ''"})
    #inference_lvl_compo: str = field(default='essay', metadata={"description": "essay or segment"})
    cor_text_bool: bool = field(default=False, metadata={"description": "whether to correct the text"})
    max_retries: int = field(default=4, metadata={"description": "number of retries when the llm does not return correct format"})
    nb_sample: int = field(default=1, metadata={"description": "number of samples to generate for each task"})
    nb_questions: int = field(default=3, metadata={"description": "number of questions to generate for SQ task"})
    
    
@dataclass
class Id:
    preproc_data: bool
    set_FT : bool
    show: bool
    run : bool
    ana: bool
    overall_ana: bool
    double_labels : bool = field( metadata={"description": "whether to use AC and \AC to segement the text or just AC"})
    ana_data: bool = field(default=False, metadata={"description": "whether to analyse the data"})
    save: bool = field(default=True, metadata={"description": "whether to save the results of the run"})
    plot: bool = field(default=True, metadata={"description": "plot the confusion matrix and the dataframe of the run"})
    def __post_init__(self):
        if any([self.preproc_data, self.ana_data, self.set_FT, self.run, self.ana, self.overall_ana]) is False:
            raise ValueError("At least one of preproc_data, ana_data, set_FT, show, run, ana or overall_ana must be True")
    
@dataclass
class Run:
    id: Id
    dataset_kind: str = field(default='_test', metadata={"description": "_test, _val, _train "})
    nb_repetition: int = field(default=1, metadata={"description": "number of repetitions of the run"})
    nb_select_data: int = field(default=1, metadata={"description": "number of essay to select for the run"})
    type_list: list = field(default_factory=lambda: ['no'], metadata={"description": "list of type of run: no, all"})
    selected_data: list = field(default_factory=list, metadata={"description": "list of list selected data for each repetition"})
    name_list: list = field(default_factory=list, metadata={"description": "list of names of the runs to analyse or temp to run them all"})
    spe_setting_name: list = field(default_factory=lambda: [''], metadata={"description": "specific name to give to the run "})  
    
    def __post_init__(self):
        self.selected_data = [[] for _ in range(self.nb_repetition)]
        self.seed = [i for i in range(self.nb_repetition)]
        if self.type_list not in [['no'], ['all']]:
            raise ValueError("type_list must be 'no' or 'all'")
        if self.nb_repetition < 1 or self.nb_repetition > 5:
            raise ValueError("nb_repetition must be between 1 and 5")
        
        if self.id.run: 
            self.name_list = ['']
        elif self.id.ana or self.id.overall_ana:
            if not self.name_list:
                raise ValueError("name_list must be provided for analysis or overall analysis")
            if not isinstance(self.name_list, list):
                raise ValueError("name_list must be a list")
            
            if self.name_list == 'temp' or self.name_list == 'keep':
                # Define the starting directory
                base_dir = "RESULT/"+ self.name_list

                # List to store matching folders
                matching_folders = []
                try:
                    #pattern = re.compile(r'^\d{14}.*redund$')
                    # Walk through the directory and its subfolders
                    for root, dirs, files in os.walk(base_dir):
                        for dir_name in dirs:
                            # Check if the folder name starts with a 14-digit number
                            #if pattern.match(dir_name):
                            if dir_name[:14].isdigit() and len(dir_name) >= 14 and any(keyword in dir_name for keyword in self.spe_setting_name):
                                full_path = os.path.join(root, dir_name)
                                matching_folders.append(dir_name)

                    # Print or process the matching folders
                    for folder in matching_folders:
                        print(folder)
                    self.name_list = matching_folders 
                except Exception as e:
                    print(f'Error when load file to analyse: {e}')
            # end if self.name_list == 'temp' or self.name_list == 'keep':
        # end if self.id.run:
    # end def __post_init__(self):    
        
    
@dataclass
class Input:
    chat_history: dict = field(default_factory=dict, metadata={"description": "chat history in JSON string format"})
    essay_versions: dict = field(default_factory=dict, metadata={"description": "essay versions in JSON string format"})
    question_essay: str = field(default_factory=str, metadata={"description": "the question to answer in the essay"})
    essay: str = field(default_factory=str, metadata={"description": "the essay to process"})
    perf_AM: bool = field(default=True, metadata={"description": "Enable argument mining and critical question generation. bool"})
    
@dataclass
class Output:
    annotated_essay: str = field(default_factory=str, metadata={"description": "annotated essay"})
    arg_id: list = field(default_factory=list, metadata={"description": "list of argument ids: 1 2 3 ..."})
    arg_eff: list = field(default_factory=list, metadata={"description": "list of efficiency labels"})
    arg_type: list = field(default_factory=list, metadata={"description": "list of type labels"})
    arg_text: list = field(default_factory=list, metadata={"description": "list of segmentation labels"})
    final_output: str = field(default_factory=str, metadata={"description": "final output of the agent"})
    
@dataclass
class Stat:
    failure_count: list = field(default_factory=list, metadata={"description": "list of all failure count for each repetition"})
    tot_duration: list = field(default_factory=list, metadata={"description": "list of total duration for each repetition"})
    retry_counts: list = field(default_factory=list, metadata={"description": "list of all retry count for each repetition (sum over all tasks)"})
    
    
@dataclass
class Args:
    data: Data = field(default_factory=Data)
    agent: Agent = field(default_factory=Agent)
    run: Run = field(default_factory=Run)
    input: Input = field(default_factory=Input)
    output: Output = field(default_factory=Output)
    stat: Stat = field(default_factory=Stat)
    
def set_args(args):
    data = Data(name = args.name_dataset)
    agent = Agent( output_format = args.output_format,
                  prompt_config = Prompt_config(lvl_para = args.lvl_para_bool, stance = args.stance_bool, topic = args.topic_bool),
                  segm_given = args.segm_given, nb_sample = args.nb_sample,task_id = args.task_id,model = Model(
            S = args.model_S,
            P = args.model_P,
            T = args.model_T,
            Q = args.model_Q,
            T_Q = args.model_T_Q,
            L = args.model_L,
            G = args.model_G,
            C = args.model_C,
            F = args.model_F),)
    
    
    run = Run(id = Id(preproc_data = args.preproc_data_bool, show= args.show_bool,
            set_FT = args.set_df_FT_bool, double_labels = args.double_labels_bool,
            run = args.run_bool,
            ana = args.analysis_bool,
            overall_ana = args.overall_analysis_bool), nb_repetition = args.nb_repetition, nb_select_data = args.nb_select_data,
              type_list = args.run_type_list, spe_setting_name= args.spe_setting_name,name_list = args.name_list)
    
    input = Input(chat_history = args.chat_history, question_essay= args.question_essay,essay= args.essay,perf_AM=args.perf_AM,)
    output= Output()
    stat = Stat()
    args= Args(data=data,agent=agent,run= run,input=input,output=output,stat=stat)   
    return post_proc_dataclass(args)


def clean_model_name(model_name):
        return model_name.replace('/', '_').replace(':', '_') if model_name else '_'   
    
def set_dir_save(args):
    # Set the directory save based on the run id
    model_id_name = ""
    for idx, task in enumerate(args.agent.task_id.split('__')):
        model_attr = getattr(args.agent.model, task, None)
        if model_attr and idx<3:
            model_id_name += clean_model_name(model_attr)
    return f"./RESULT/temp/{args.data.name}/{args.agent.task_id}/{model_id_name}"
         
def post_proc_dataclass(args):
    # Set AM and SQ flags based on task_id______________________________________________________
    if 'S'in args.agent.task_id or 'Q' in args.agent.task_id or 'T' in args.agent.task_id or 'L' in args.agent.task_id or 'P' in args.agent.task_id:
        args.run.id.AM = True 
    else: 
        args.run.id.AM = False
    if 'G' in args.agent.task_id or 'H' in args.agent.task_id or 'E' in args.agent.task_id:
        args.run.id.SQ = True
    else:
        args.run.id.SQ = False
                
    if args.data.name == 'own':
        args.run.id.preproc_data = False
    
    #directories_____________________________________________________________________
    args.run.dir_save = set_dir_save(args)

    #classification labels _______________________________________________________
    if args.data.name == 'fb' :
        # Define labels in a dictionary
        args.agent.labels_dict = {
            "type": ['Lead', 'Position', 'Claim', 'Counterclaim', 'Rebuttal', 'Evidence', 'Concluding Statement'],
            "quality": ['Ineffective', 'Adequate', 'Effective'],
            "segm":['B','I']
        }

    elif args.data.name  == 'aaec' or args.data.name  == 'own':
        # Define labels in a dictionary
        args.agent.labels_dict = {
            "type": ['Position', 'Claim','Premise', "echec"],
            "link": ['Support', 'Attack','No relation'],
            "quality": ['Weak', 'Strong'],
            "segm":['B','I','O']
        }

    elif args.data.name   == 'sq':
        pass
    else:
        raise ValueError('name_dataset not recognized')
    #end if data.name  == 'fb':
    
    #Initalisation of statistics_______________________________________________
    args.stat.failure_count = [0] * args.run.nb_repetition
    args.stat.tot_duration = [0] * args.run.nb_repetition
    args.stat.retry_counts = [0] * args.run.nb_repetition
    
    return args
    


def convert_into_dataclass(data_dict):
    # Copy so we can pop keys safely
    agent_dict = data_dict["agent"].copy()

    # Get nested configs (they come as dicts in JSON)
    model_cfg = agent_dict.pop("model")
    prompt_cfg = agent_dict.pop("prompt_config")

    args = Args(
        data=Data(**data_dict["data"]),
        agent=Agent(
            # Convert dicts -> dataclasses (this fixes the 'dict has no attribute nb_shot' error)
            model=Model(**model_cfg),
            prompt_config=Prompt_config(**prompt_cfg),
            # The rest of Agent fields
            **agent_dict
        ),
        # 'run.id' is also a nested dataclass
        run=Run(
            id=Id(**data_dict["run"]["id"]),
            **{k: v for k, v in data_dict["run"].items() if k != "id"}
        ),
        input=Input(**data_dict["input"]),
        output=Output(**data_dict["output"]),
        stat=Stat(**data_dict["stat"]),
    )

    # Apply post-processing
    return post_proc_dataclass(args)



  
        
def get_labels_short(name_dataset,segm_given_bool,task_name):
    # shorten the labels for plotting and display
    if  name_dataset  == 'fb' :
         labels_short = {
            "type": ['Lead','Pos','Clai','C Clai','Reb','Evid','Ccl',],
            "eff": ['Ineff','Adeq', 'Eff',],
            "segm":['B','I']
        }
    elif  name_dataset  == 'aaec' or  name_dataset  == 'own':
        if segm_given_bool:
            labels_short = {
            "type": ['Claim','Prem'],
            "link": ['Supp', 'Att','N'],
            "eff": ['0', '1'],
            "segm":['B','I']}
        else: 
            labels_short = {
            "type": ['Claim','Prem','Echec'],
            "link": ['Supp', 'Att','N'],
            "eff": ['0', '1'],
            "segm":['B','I']}
         
    return labels_short[f'{task_name}'] if task_name in labels_short else None
    
    
        




def get_id_tasks(task_id):
    if 'T_Q' in task_id or 'T__Q' in task_id:
         id_tasks = ['type','quality']
    elif 'T' in task_id:
         id_tasks = ['type']
    elif 'Q' in task_id:
         id_tasks = ['eff']
    
    else:
         id_tasks = ['']        
    #end if 'T_Q' in  task_id:
    
    return id_tasks
def get_target_names(task_id):
    if 'T_Q' in task_id or 'T__Q' in task_id:
         target_name = 'TYPE AND QUALITY'
         id_tasks = ['type','quality']
    elif 'T' in task_id:
         target_name = 'component_types' #TYPE
    elif 'Q' in task_id:
         target_name = 'QUALITY'
    else:
         target_name = ''
    #end if 'T_Q' in  task_id:
    return target_name
    
def get_target_labels(task_id, labels_dict):
    if 'T_Q' in task_id or 'T__Q' in task_id:
         target_labels = [  labels_dict["type"],   labels_dict["quality"]]

    elif 'T' in task_id:
         target_labels =   labels_dict["type"]
    elif 'Q' in task_id:
         target_labels =   labels_dict["quality"]
    else:
         target_labels = []

    return target_labels
    
def look_up_tasks_name(task_name):
    if task_name =='segm':
        return 'S'
    elif task_name == 'type':
        return 'T'
    elif task_name == 'eff':
        return 'Q'
    elif task_name == 'link':
        return 'L'
        
    
def seed_everything(seed):
    np.random.seed(seed)
    random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    

def help_save(log=None,args=None,to_save=None,name_to_save='test', kind='data',spe_path =False, paper_bool = False):# kind='prediction', result figure
    if args is not None and args.run.id.save or args is None:
        if kind == 'data':
            if spe_path:
                to_save.to_csv(spe_path+'/'+name_to_save+'.csv', index=False)
            else:
                to_save.to_csv(args.run.dir_save+args.name+'_'+name_to_save+'.csv', index=False)
            if log is not None:
                log('saved '+ name_to_save) 
            
        elif kind == 'fig':
            import matplotlib.pyplot as plt
            if spe_path:
                to_save.savefig(spe_path+'/'+name_to_save+'.png')
            else:
                to_save.savefig(args.run.dir_save + args.name + '_'+name_to_save+'.png')
            if paper_bool:
                to_save.savefig(args.run.dir_save + args.name + '_'+name_to_save+'.pdf',format='pdf')
            if args is not None  and args.run.id.show == False:
                plt.close(to_save) 
            if log is not None:
                log('saved '+ name_to_save) 
                
        elif kind =="args":
            with open(args.run.dir_save+'args'+args.name+'.pkl', 'wb') as f:
                pickle.dump(args, f)            
        else:
            if log is not None:
                log('not saved '+ name_to_save)
        #end if kind == 'data':
        
    else:
        if log is not None:
            log('not saved '+ name_to_save)
    #if args is not None and args.save_bool or args is None:

class Log:
    def __init__(self,log_path,time_key=True):
        self.path = log_path
        #if time_key:
            #self.path = self.path.replace('.','{}.'.format(time.strftime('_%Y%m%d%H%M%S',time.localtime(time.time()))))
        if len(self.path) > 255:  # Ensure it's valid and within length limit
            self.path = self.path[:255]
        print(time.strftime('%Y%m%d%H%M%S',time.localtime(time.time())),file=open(self.path,'a+'))
        print('log path:', self.path)
        print('************************************************************************',file=open(self.path,'a+'))
    
    def __call__(self,content,show_bool=True):
        t1 = time.strftime('%H:%M:%S',time.localtime(time.time()))
        if show_bool:
            print(Fore.BLUE,content,Style.RESET_ALL)
        #clean the content
        #remove /n
        content = content.replace('\n','')
        print(t1 + content,file=open(self.path,'a+'))
        
    def error_log(self,type,content,show_bool= True, bool_print=True):
        t1 = time.strftime('%H:%M:%S',time.localtime(time.time()))
        if show_bool:
            print(Fore.RED,type,Style.RESET_ALL)
            if bool_print:
                print('\n\n'+content+'\n')
        #clean the content
        #remove /n
        content = content.replace('\n','')
        print("_______________________________________________________________________",file=open(self.path,'a+')) 
        print(t1 + type,file=open(self.path,'a+'))
        if bool_print:      
            print(content,file=open(self.path,'a+'))
        print("_______________________________________________________________________",file=open(self.path,'a+')) 
        
    def clean(self):
        print(time.strftime('%Y-%m-%d %H:%M:%S',time.localtime(time.time())),file=open(self.path,'w'))
        print('************************************************************************',file=open(self.path,'a+'))


def transfer_temp_2_keep(name_keep): 
    with open ('./RESULT/temp/'+name_keep +"/args"+name_keep+".pkl",'rb') as f:
        args = pickle.load(f)          
    log = Log(args.run.dir_save+args.name+".log", time_key=True)
    log(f"{name_keep} moved to ./RESULT/keep/") 
    
    import shutil
    shutil.move(args.run.dir_save+name_keep, './RESULT/keep/')
    
    args.run.dir_save = './RESULT/keep/' + name_keep + '/'
    with open ('./RESULT/keep/'+name_keep +"/args"+name_keep+".pkl",'wb') as f:
        pickle.dump(args,f)
 

def search_folder(target_folder, search_root):
    """Search for a folder named target_folder inside search_root and its subdirectories."""
    for root, dirs, files in os.walk(search_root):
        if target_folder in dirs:
            folder_path = os.path.join(root, target_folder)
            print(f"Found: {folder_path}")
            return folder_path#[0]  # Returns the first match
    print("Folder not found.")
    return None

def get_args_from_name(name):
    # Load args of this run and set the dir_save if needed
    name = name.replace("/", "_")
    name = name.replace(':','_')
    path = search_folder(name,"RESULT")
    try:
        with open (path+"/args"+name+".pkl",'rb') as f:
            args = pickle.load(f) 
            if 'keep' in path:
                args.run.dir_save = path +'/'
    except:
        print('\033[35m no file '+name+'\033[0m')
    return args

