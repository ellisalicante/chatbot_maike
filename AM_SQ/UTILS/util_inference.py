
import random
from collections import Counter
from UTILS.AM.util_eval_AM import *
from UTILS.util_llms import *  
from UTILS.util_proc_text import *

#from UTILS.model_loader import predict

##############################################UTIL RUN AND INFERENCE####################################################################################

def load_data(args,idx_repetition, timezone):
    """
    Load and optionally sample data based on the configuration in args.

    Returns:
        data (pd.DataFrame): Essay-level data
        df (pd.DataFrame or None): Segment-level data (if applicable)
    """
    if args.data.name == 'own':
        # Handle custom user input essay
        essay = args.input.essay
        now = datetime.now(timezone)
        data = pd.DataFrame({
            'essay_id': now.strftime('%m%d%H%M%S'),
            'essay_text': [essay]})
        df = None

    elif args.data.name == 'sq':
        # Load and randomly sample essay-level data (e.g., Socratic Questioning)
        data_path = f"{args.data.dir_proc}data{args.run.dataset_kind}.csv"#f'data_compet.csv') #load data at the level of the essay
        data = pd.read_csv(data_path)
        data = data.sample(args.run.nb_select_data)
        df = None

    else:
        # Load essay-level data and corresponding segment-level data
        data_path = f"{args.data.dir_proc}data{args.run.dataset_kind}.csv"
        df_path = f"{args.data.dir_proc}df{args.run.dataset_kind}.csv"

        data = pd.read_csv(data_path)
        if idx_repetition == 0:
            data = data.head(args.run.nb_select_data)
        else:
            data = data.sample(args.run.nb_select_data)

        selected_ids = data['essay_id'].unique().tolist()
        args.run.selected_data[idx_repetition]=selected_ids

        df = pd.read_csv(df_path, index_col=0)
        df = df[df['essay_id'].isin(selected_ids)]

    return data, df

###################################################PIPELINE ####################################################################
class Pipeline:
    def __init__(self, log,args,idx_repetition,start_time,idx_essay,essay,essay_id,LLMs,augm_kn):
        
        self.log = log
        self.args = args
        self.idx_repetition = idx_repetition
        self.start_time = start_time
        self.idx_essay = idx_essay
        
        self.essay_id = essay_id
        self.LLMs = LLMs
        self.augm_kn = augm_kn
        
        
        #initialisation
        self.retry = Counter()
        self.miss_per = {}
        if args.agent.segm_given:
            segments = ''.join(extract_segments(essay, r'<para-body>(.*?)</para-body>', rm_tags_bool=True)) if args.agent.prompt_config.lvl_para else essay

            if args.run.id.double_labels:
                pattern_tagged = re.compile(r"<(?P<label>[A-Za-z]+)>(.*?)</\s*(?P=label)\s*>", re.DOTALL)
                matches = pattern_tagged.findall(segments)
                self.arg_S = [m[1].strip() for m in matches]
            else:
                pattern_inline = re.compile(r"(?P<segment>.*?)(?:\s*)<(?P<label>[A-Za-z]+)>", re.DOTALL)
                matches = pattern_inline.findall(segments)
                self.arg_S = [m[0].strip() for m in matches]
                self.arg_S = [s.lstrip('. ').strip() for s in self.arg_S]
        else:
            self.arg_S = None
        if not 'P' in args.agent.task_id:
            self.arg_P = augm_kn['position'] if 'position' in augm_kn else None
        else:
            self.arg_P = None
        self.arg_T = None
        self.arg_Q = None
        self.arg_L = None
        self.arg_C = None
        self.arg_F = None
        
        #clean the essay
        essay = clean_string(essay, allow_unicode_accents=True, to_lower=False, normalize_ellipsis=True)
        self.essay_ann = essay
        self.essay =  clean_string(remove_tags(essay, ['AC'], back_slash_bool=True, replacement=''))
        
        #set prompts instance
        self.prompt = PromptCompo(self)
        
        if args.agent.output_format['T'] == 'claim':
            # Set up CPU optimization
            torch.set_num_threads(os.cpu_count())
            # Load the model to compute sentence embeddings
            self.model_eval_simi = SentenceTransformer("stsb-mpnet-base-v2").to(torch.device("cpu"))

    def build_annotated_essay(self):
        annotated_essay = ""
        segm_list = self.arg_S if self.arg_S else None#self.arg_S_temp

        # Safely get type and quality lists
        type_list = self.arg_T if self.arg_T else None#getattr(self, "arg_T_temp", None)
        quality_list = self.arg_Q if self.arg_Q else None#getattr(self, "arg_Q_temp", None)

        for i, segment in enumerate(segm_list):
            type_ = type_list[i] if type_list and i < len(type_list) else None
            quality = quality_list[i] if quality_list and i < len(quality_list) else None

            if type_ and quality:
                annotated_essay += f"{segment} <{type_}, {quality}> "
            elif type_:
                annotated_essay += f"{segment} <{type_}> "
            elif quality:
                annotated_essay += f"{segment} <{quality}> "
            else:
                annotated_essay += f"{segment} "

        return annotated_essay.strip()

        
    ########## GETTERS FOR EACH TASK ##########################################################
    def get_position(self):
        #1. prompt composition____________________________________________________
        prompt = self.prompt.compo(task='P')

        #2. run ________________________              
        llm_output = get_llm_output(self.LLMs['P'],prompt,self.args.agent.nb_sample,self.log,self.idx_essay,self.idx_repetition)

        #3. Extract ____________________
        extract_llm_prediction(self,llm_output,prompt,type_extraction=self.args.agent.output_format['P'], task='P')
        
        #4. build the annotated essay with the segmentation________________________
        #self.essay_ann = self.build_annotated_essay() 
        
    def get_segmentation(self):
        #the gold segmentation is not given and will be computed as a separate task: S__
        #1. prompt composition____________________________________________________
        prompt = self.prompt.compo(task='S')

        #2. run the segmentation________________________
        llm_output = get_llm_output(self.LLMs['S'],prompt,self.args.agent.nb_sample,self.log,self.idx_essay,self.idx_repetition)
            
        #3. Extract the segmentation from the result_________________________________________    
        extract_llm_prediction(self,llm_output,prompt,type_extraction=self.args.agent.output_format['S'], task='S')

        #4. build the annotated essay with the segmentation________________________
        #self.essay_ann = self.build_annotated_essay() 

    def get_link(self): 
            #1. prompt composition____________________________________________________
            prompt = self.prompt.compo(task='L')

            #2. run ________________________              
            llm_output = get_llm_output(self.LLMs['L'],prompt,self.args.agent.nb_sample,self.log,self.idx_essay,self.idx_repetition)

            #3. Extract ____________________
            extract_llm_prediction(self,llm_output,prompt,type_extraction=self.args.agent.output_format['L'], task='L')
            
            #4. build the annotated essay with the segmentation________________________
            #self.essay_ann = self.build_annotated_essay() 




    def get_type_n_quality(self):
        # I. INFERENCE AT THE LEVEL OF THE ESSAY==================================================

        if 'T_Q' in self.args.agent.task_id:
            #1. prompt composition____________________________________________________
            prompt = self.prompt.compo(task= 'T_Q')

            #2. run ________________________              
            llm_output = get_llm_output(self.LLMs['T_Q'],prompt,self.args.agent.nb_sample,self.log,self.idx_essay,self.idx_repetition)

            #3. Extract ____________________
            extract_llm_prediction(self,llm_output,prompt,type_extraction=self.args.agent.output_format['T_Q'], task='T_Q')
            
            #4. build the annotated essay with the segmentation________________________
            #self.essay_ann = self.build_annotated_essay() 

            
        elif 'T' in self.args.agent.task_id: # type and quality are performed separately
            #1. prompt composition____________________________________________________
            prompt = self.prompt.compo(task= 'T')

            #2. run ________________________              
            llm_output = get_llm_output(self.LLMs['T'],prompt,self.args.agent.nb_sample,self.log,self.idx_essay,self.idx_repetition)

            #3. Extract ____________________
            extract_llm_prediction(self,llm_output,prompt,type_extraction=self.args.agent.output_format['T'], task='T')
            
            #4. build the annotated essay with the segmentation________________________
            #self.essay_ann = self.build_annotated_essay() 

                    
        if ('Q' in self.args.agent.task_id) and ('T_Q' not in self.args.agent.task_id): # quality is performed separately
            #1. prompt composition____________________________________________________
            prompt = self.prompt.compo(task= 'Q')

            #2. run ________________________              
            llm_output = get_llm_output(self.LLMs['Q'],prompt,self.args.agent.nb_sample,self.log,self.idx_essay,self.idx_repetition)

            #3. Extract ____________________
            extract_llm_prediction(self,llm_output,prompt,type_extraction='text_labels', task='Q')
            
            #4. build the annotated essay with the segmentation________________________
            #self.essay_ann = self.build_annotated_essay() 


    def  get_questions(self):
            prompt = self.prompt.compo(task= 'G')

            #2. run ________________________              
            llm_output = get_llm_output(self.LLMs['G'],prompt,self.args.agent.nb_sample,self.log,self.idx_essay,self.idx_repetition)

            #3. Extract ____________________
            extract_llm_prediction(self,llm_output,prompt,type_extraction=self.args.agent.output_format['G'], task='G')

            #4. build the annotated essay with the segmentation________________________
            #self.essay_ann = self.build_annotated_essay()


    # def  get_questions(log,arg_text_pred, idx_repetition,idx_essay,args,LLMs,essay_id,augm_kn,counter) : #essay labeled? cb questions?
    #         # I. generation of the questions from theo===============================================
    #         questions_llm = ''
    #         questions_sch = ''
    #         sq1 = sq2 = []
    #         sq_llm = sq_sch = None
    #         sch_list = augm_kn['sch']
    #         if 'G' in args.agent.task_id:
    #             #1. prompt composition____________
    #             prompt = prompt_compo_G(essay_segmented= arg_text_pred,nb_questions=args.agent.nb_questions,idx_essay = idx_essay,idx_repetition= idx_repetition,log=log)

    #             #2. run ________________________              
    #             llm_output = get_llm_output(LLMs['G'],prompt,log,idx_essay = idx_essay,idx_repetition= idx_repetition)
                
    #             #3. Extract ____________________
    #             _,_,_,_,_, sq1,_, counter['G'], _,_,_ = extract_llm_prediction(
    #             llm_output,log,args, llm=LLMs['G'], prompt = prompt,essay_id= essay_id,type_extraction='sq', output_query='pred_list',)
    #             for i in range(len(sq1)):
    #                     sq1[i]['prompt'] = prompt
                        
    #             if sq1 is None or len(sq1) < 3:
    #                 return None, None,None,None, counter
    #             questions_llm  = ''.join(sq1[i]['cq'] for i in range(len(sq1)))
                
    #         # II. generation of the questions without theo ==========================================
    #         if 'H' in args.agent.task_id or 'E' in args.agent.task_id:
    #             sq2 = []
    #             #1. prompt composition____________              
    #             prompt = prompt_question_sch(essay_segmented= arg_text_pred,sch_list =sch_list ,nb_questions=args.agent.nb_questions,idx_essay = idx_essay,idx_repetition= idx_repetition,log=log,task = args.agent.task_id)

    #             #2. run ________________________              
    #             llm_output = get_llm_output(LLMs['G'],prompt,log,idx_essay = idx_essay,idx_repetition= idx_repetition)
                
    #             #3. Extract ____________________
    #             _, sq2, counter['G_theo'], _,_,_ = extract_llm_prediction(
    #             llm_output,log,args, LLMs['G'], prompt,essay_id,type_extraction='sq', output_query='pred_list',)
            
    #             if sq2 is None or len(sq2) < 3:
    #                 return None, None,None,None,counter
    #             log(len(sq2))    
    #             questions_sch  = ''.join(sq2[i]['cq'] for i in range(len(sq2))) 
                
    #         # III. Selection of the best questions===========================================
    #         # choice the best
    #         questions=  questions_sch +  questions_llm
    #         if 'C' in args.agent.task_id :
    #             prompt = prompt_compo_C( essay_segmented= arg_text_pred,task=args.agent.task_id,questions= questions ,idx_essay = idx_essay,idx_repetition= idx_repetition,log=log,sch_list =sch_list)

    #             #2. run ________________________              
    #             llm_output = get_llm_output(LLMs['C'],prompt,log,idx_essay,idx_repetition)
    #             llm_output = re.sub(r'\?(?!\n)', '?\n ', llm_output)
    #             #3. Extract ____________________
    #             _,_, sq, counter['choice'], _,_,_ = extract_llm_prediction(
    #             llm_output,log,args, LLMs['C'], prompt,essay_id,type_extraction='sq_choice', output_query='pred_list',sq_list_llm =[sq1[i]['cq'] for i in range(len(sq1))],sq_list_sch = [sq2[i]['cq'] for i in range(len(sq2))] )

    #             #find the kind of question that has been selected
    #             for i in range(len(sq)):
    #                 sq[i]['prompt'] = prompt
    #         else:
    #             sq =[]
    #         #no choice
    #         sq_rand = random.sample(sq1+sq2,3)
    #         return questions,sq,sq1,sq2, sq_rand,counter
        
        
        
    def  get_final_output(log,arg_text_pred, idx_repetition,idx_essay,args,LLMs,essay_id,augm_kn,counter,sq,kind_convo): #essay labeled? cb questions?
        #1. prompt composition____________
        prompt = prompt_final_output(essay_segmented= arg_text_pred,idx_essay = idx_essay,
                                        idx_repetition= idx_repetition,log=log,sq=sq,input =args.input, kind_convo = kind_convo)

        #2. run ________________________              
        llm_output = get_llm_output(LLMs['F'],prompt,log,idx_essay = idx_essay,idx_repetition= idx_repetition)

        #3. Extract ____________________
        _,_, _,_,_,_,final_output, counter['F'], _,_,_ = extract_llm_prediction(
        llm_output,log,args, LLMs['F'], prompt,essay_id,type_extraction='text_alone', output_query='pred_list',)

        return final_output, counter   

    def store_parameters(self, task, llm_output):
        pass
    def store_as_dict(self):
        try:
            nb_arg = len(self.arg_S)
            
            optional_fields = {
                'arg_text': self.arg_S,
                'arg_type': self.arg_T,
                'arg_eff': self.arg_Q,
                'arg_relation': self.arg_L,
                'arg_rel_type': self.arg_C,
            }

            df_dict = {
                'ID_full': [f"essay{self.essay_id}_{i}" for i in range(nb_arg)],
                'essay_id': [self.essay_id] * nb_arg,
                'essay_text': [self.essay] * nb_arg,
                'arg_id': list(range(nb_arg)),
                **{k: (v if v is not None else [None] * nb_arg) for k, v in optional_fields.items()}
            }
            
        except TypeError:
            # If self.arg_S is None, we handle it gracefully
            df_dict = {}
            
        optional_fields = {
            'position': self.arg_P,
            'quest': self.arg_C,
            'final_out': self.arg_F,
        }

        data_dict = {
            'essay_id': [self.essay_id],
            'essay_text': self.essay,
            'essay_ann': self.essay_ann,
            **{k: (v if v is not None else [None]) for k, v in optional_fields.items()},
            'duration': [str(round((time.time() - self.start_time) / 60, 2))],
            'retry': [dict(self.retry)],
            'missing_percentage': [dict(self.miss_per)],
            'quest': self.arg_G,
            'final_out': self.arg_G,
        }

        return df_dict, data_dict
        
        
        
        

        
