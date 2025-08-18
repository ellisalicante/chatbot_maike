#pip install requirements
# ollama create aaec_T_ll_dic1 -f Modelfile # need to have llama in the name
#FROM ./downloads/gem_fb_gem_S_cor.gguf

# Set the environment variable globally
# os.environ['OLLAMA_KEEP_ALIVE'] = '0'
# os.environ['OLLAMA_MAX_LOADED_MODELS']='1'
# os.environ['OLLAMA_NUM_PARALLEL']='1'
#os.environ['OLLAMA_DEBUG']='true' launchctl setenv OLLAMA_NUM_PARALLEL 1

# Start the Ollama server
#subprocess.run(['ollama', 'serve'])

def main():

    # 0. INITIALISATION  ===================================================================================================
    import time
    from UTILS.util import search_folder, parse_args, set_args, convert_into_dataclass
    from RUN import set_run
    from UTILS.util import get_args_from_name

    if False: # load data from a previous run
        chat_history={'2': [{'role': 'user', 'content': 'The most effective strategies include asking clarifying and probing questions, comparing multiple perspectives, checking evidence credibility, identifying biases, and practicing reasoned argumentation.'}], '1': [{'role': 'AI', 'content': 'If engaging in active questioning and evaluating sources can indeed foster informed decision-making, what specific skills or strategies are most effective for developing these essential critical thinking abilities?'}], '0': [{'role': 'user', 'content': 'help me'}]}
        essay_versions={'2': "<para-body>Critical thinking is essential for navigating today's information-rich world. While many believe that consuming more information leads to greater knowledge, the key is to engage in active questioning and evaluation of sources. This is because critical thinking allows us to distinguish between valid claims and misinformation, ultimately fostering informed decision-making.</para-body>", '0': "<para-body>Critical thinking is essential for navigating today's information-rich world. While many believe that consuming more information leads to greater knowledge, the key is to engage in active questioning and evaluation of sources. This is because critical thinking allows us to distinguish between valid claims and misinformation, ultimately fostering informed decision-making.</para-body>"}
        question_essay='what is the benefit of critical thinking?'
        essay="<para-body>Critical thinking is essential for navigating today's information-rich world. While many believe that consuming more information leads to greater knowledge, the key is to engage in active questioning and evaluation of sources. This is because critical thinking allows us to distinguish between valid claims and misinformation, ultimately fostering informed decision-making.</para-body>"
        perf_AM=False
        memory = get_args_from_name("20250818153152_llama3.1llama3.1llama3.1_R1_own1_ST__Q__G_Q3test")
        
        # chat_history = "{}"
        # essay_versions = "{}"
        # memory = "{}"
        # perf_AM = True # if True, perform the argument mining again, if False, use the memory to run the script
        
        #essay = "<para-intro> Nowadays , the variety of communication systems used widely . As technology develops , it has negative influences in many respects . However , I strongly agree with that <Position> the technology has large positive effects on relationships between people </Position> . </para-intro><para-body> The main advantage is that <AC> technology has enabled people stay in contact with each other more closely </AC> . <AC> While public use the Internet or smart phone to share information to each other at different positions </AC> . <AC> Instead of using letters , technology advanced not only gives us more spare time but also convenient and efficient </AC> . More , <AC> even if family members who are in different countries , they also can use the Internet to connect each others , especially though the images or videos , they can feel close </AC> . Furthermore , <AC> technology is also essential for students , live in remote districts , shared the valuable natural resources with friends </AC> . </para-body><para-body> Another issue is that in the ever - accelerated updating of science and technology , <AC> technology provides opportunities for people to establish the social network </AC> . <AC> In the past , people might have had pen friends in other countries , but now , thanks to the social networking websites , people can easily to find someone who has similar interests </AC> . Also , <AC> they can connect with friends who have been out of touch for a long time by using the Internet </AC> . In this way , <AC> technology is beneficial to humanity develops positive relationships </AC> . </para-body><para-conclusion> In conclusion , I agree with that <Position> the technology has more optimal effects on people ' s interaction </Position> , because <AC> it helps ordinary people to make new friends and to maintain relationships </AC> . </para-conclusion>"    
        # essay = "Nowadays , the variety of communication systems used widely . As technology develops , it has negative influences in many respects . However , I strongly agree with that the technology has large positive effects on relationships between people. The main advantage is that technology has enabled people stay in contact with each other more closely. While public use the Internet or smart phone to share information to each other at different positions . Instead of using letters , technology advanced not only gives us more spare time but also convenient and efficient . More , even if family members who are in different countries , they also can use the Internet to connect each others , especially though the images or videos , they can feel close. Furthermore , technology is also essential for students , live in remote districts , shared the valuable natural resources with friends  .  Another issue is that in the ever - accelerated updating of science and technology , technology provides opportunities for people to establish the social network  . In the past , people might have had pen friends in other countries , but now, thanks to the social networking websites , people can easily to find someone who has similar interests . Also ,they can connect with friends who have been out of touch for a long time by using the Internet . In this way , technology is beneficial to humanity develops positive relationships. In conclusion , I agree with that the technology has more optimal effects on people ' s interaction, because it helps ordinary people to make new friends and to maintain relationships."

        # chat_history = {0: [{'role': 'AI', 'content': "Haven't there been numerous cases where social media and other digital technologies have led to increased isolation, decreased empathy, and even cyberbullying?"}],
        #                   1: [{'role': 'user', 'content': "Yes, that's true—technology can sometimes lead to isolation and negative behaviors. However, overall, it has significantly improved communication and made it easier for people to connect and maintain relationships, especially across distances."}]}
        # essay_versions = {0: "Nowadays , the variety of communication systems used widely . As technology develops , it has negative influences in many respects . However , I strongly agree with that the technology has large positive effects on relationships between people. The main advantage is that technology has enabled people stay in contact with each other more closely. While public use the Internet or smart phone to share information to each other at different positions . Instead of using letters , technology advanced not only gives us more spare time but also convenient and efficient . More , even if family members who are in different countries , they also can use the Internet to connect each others , especially though the images or videos , they can feel close. Furthermore , technology is also essential for students , live in remote districts , shared the valuable natural resources with friends  .  Another issue is that in the ever - accelerated updating of science and technology , technology provides opportunities for people to establish the social network  . In the past , people might have had pen friends in other countries , but now, thanks to the social networking websites , people can easily to find someone who has similar interests . Also ,they can connect with friends who have been out of touch for a long time by using the Internet . In this way , technology is beneficial to humanity develops positive relationships. In conclusion , I agree with that the technology has more optimal effects on people ' s interaction, because it helps ordinary people to make new friends and to maintain relationships.",
        #                   1: "Nowadays, a variety of communication systems are widely used. While technology can have negative impacts, I strongly agree that it has a large positive effect on relationships. The main advantage is that technology allows people to stay in touch easily and efficiently. Instead of using letters, the internet and smartphones let us share information instantly. Even family members in different countries can feel close through images and video calls. Furthermore, technology benefits students in remote areas by sharing valuable resources and building connections. With the rapid development of science and technology, social networks allow people to find friends with similar interests and reconnect with those they’ve lost touch with. In conclusion, technology strengthens relationships by helping people make new friends and maintain existing ones."}
        # parser = argparse.ArgumentParser(description="My script description.")
        # name = "20250818153152_llama3.1llama3.1llama3.1_R1_own1_ST__Q__G_Q3test" #name of the run, to be used in the args
        # name = name.replace("/", "_")
        # name = name.replace(':','_')
        # path = search_folder(name,"RESULT")
        # with open (path+"/input_args.json", "r") as f:
        #     args_from_parser = json.load(f)
        # args_from_parser = Namespace(**args_from_parser)

        #args_from_parser.perf_AM =False# Convert dict to Namespace

    else: #se the a new essay and question
        question_essay ="What are the key benefits of critical thinking in today's information-rich world?"
        essay = "<para-body>Critical thinking is essential for navigating today's information-rich world. While many believe that consuming more information leads to greater knowledge, the key is to engage in active questioning and evaluation of sources. This is because critical thinking allows us to distinguish between valid claims and misinformation, ultimately fostering informed decision-making.</para-body>"
        chat_history = "{}"
        essay_versions = "{}"
        memory = "{}"
        perf_AM = True # if True, perform the argument mining again, if False, use the memory to run the script
        
    args_from_parser = parse_args(essay, chat_history, essay_versions, memory, question_essay, perf_AM)
    

    if args_from_parser.memory == {}: # it is the first time we run the script, so we set the memory ie args
        args = args_from_parser
        args.show_bool = True
        
        ################################################
        args.spe_setting_name =['test']
        
        args.preproc_data_bool = False #put data in format to run prediction 
        args.set_df_FT_bool = False #create the df for fine tuning   
        args.run_bool = True
        args.analysis_bool = False #run analysis? if just want to run analysis set 
        
        args.nb_repetition = 1
        args.nb_select_data = 1#number of essay selected in the dataset, random selection
        args.task_id ='T__Q__G'
        args.segm_given= False
        
        args.model_P = 'qwen2.5' #model for the argument mining, if not set, it will use the model_S
        args.model_S ='llama3.1:8b'#llama3.1'#'ft:gpt-4o-mini-2024-07-18:ellis-alicante-foundation:s-full:B103RAdr'#'gem_fb_gem_S_cor'
        args.model_T ='llama3.1:8b' #''aaec_qw_LT2'#'qwen3'#'aaec_ll_T_impr'#'aaec_qw_T'# 'qwen3:14b'#'llama3.1:8b'# 'gemma3:12b'#'gpt-4o-mini'
        
        args.output_format = {'T':'text_labels', # dic claim
            'Q':'text_labels',
            'S': 'text_labels', 
            'L': 'link',
            'P':'text_alone',
            'G':'text_alone',}
                
        args.name_list = ['20250714162248_qwen3_R1_aaec80_Ttest']# ['20250630055219_llama3.1_R2_aaec80_SStest']#'temp'. 20250629122741_llama3.1_R1_aaec80_SS__test
        post_run_process_bool = False # if True, it will ask to change the number of data, repetition or the name of the run
        ################################################
        
        # 1. preproc data and set the list of examples for the prompt

        args.set_list_eg_prompt_bool = False #yyset list of eg for few shot
        args.dataset_kind = '_test' #'_test'#'_train', '_test', '_val' or '' <-all data
         
        #2. run 
        args.nb_sample = 1 # number of sample to generate for each essay, if >1, it will generate several samples for each essay
        args.overall_analysis_bool = False
        args.name_dataset = 'own'#'own' #fb, own, sq, aaec err

        args.lvl_para_bool = True # if True, the model will perform on each paragraph separatly, if False, whole essay
        args.stance_bool = False # if True, the model will use the stance in the prompt
        args.topic_bool = False # if True, the model will use the topic in the prompt
        args.eg_bool = False # if True, the model will use the example in the prompt
#_Q_G_F' 
        #AM: 'S__T' #T_Q, T__Q, T_Qf , if want S alone: 'S__'  
        #SQ:  'G_H_C' , "G_E_C", 'G_B' G-> generation without the scheme, H and E-> generation with template questions, C-> choose of the most useful question
        
        args.run_type_list = ['no'] #to run several experiment at once: 'all' 
        args.cor_text_bool = False  # use the corrected dataset?
        args.double_labels_bool = False # use the double label (AC and \AC) to segment the text, if False, just use AC
        args.nb_shot = 0 
         
        #3. AM
        args.model_Q ='llama3.1:8b'
        args.model_T_Q = 'llama3.1:8b'#'llama3.1:8b'#'aaec_qw_LT2'#'qwen3'#'aaec_ll_T_impr'#'aaec_qw_T'# 'qwen3:14b'#'llama3.1:8b'# 'gemma3:12b'#'gpt-4o-mini'
        #args.model_S_T_Q = 'qwen3'#'gpt-4o-mini'#'llama3.1:8b'#'aaec_qw_LT2'#'qwen3'#'aaec_ll_T_impr'#'aaec_qw_T'# 'qwen3:14b'#'llama3.1:8b'# 'gemma3:12b'#'gpt-4o-mini'
        args.model_L ='llama3.1:8b'#'qwen3'#'aaec_ll_T_impr'#'aaec_qw_T'# 'qwen3:14b'#'llama3.1:8b'# 'gemma3:12b'#'gpt-4o-mini'
        

        # 4. SQ
        args.model_G ='llama3.1:8b'#'deepseek-r1:14b'
        args.model_C ='llama3.1:8b' #'gpt-4o-mini'#'sq_gem_c3'#'gemma2'
        args.model_F ='llama3.1:8b' #'gpt-4o-mini'#'sq_gem_c3'#'gemma2'
        
        args.nb_questions = 1 #ft done with 8 questions
    
        
        #5.ana
        args = set_args(args)
        
    else: #arg already set, so we just load them
        # recovery the args from the memory
        args=convert_into_dataclass(args_from_parser.memory)
        if args_from_parser.perf_AM: # perform again the argument mining
           args.task_id ='S_T__Q_G'
           args.run.id.AM= True
        else:
            args.task_id ='G'
            args.run.id.AM = False
            
        args.input.chat_history = args_from_parser.chat_history #load the chat history
        args.input.essay = args_from_parser.essay #load the essay
        args.input.question_essay = args_from_parser.question_essay
        args.input.essay_versions = args_from_parser.essay_versions #load the essay versions   
    # end if args_from_parser.memory == {}: # it is the first time we run the script, so we set the memory ie args
    
    start_global_time = time.time()
    
    
    # 1. PREPROC==============================================================================
    if args.run.id.preproc_data: # preproc the data: #set and save data.csv and df.csv
        from DATA.preproc_data import preproc_data
        preproc_data(args.data.name, args.agent.cor_text_bool)
        
        
    if args.run.id.set_FT:# set train and val for fine tuning TODO
        from DATA.creation_in_out_datasets_FT import set_args, set_list_eg_prompt_SQ, set_list_eg_prompt_AAEC_from_link,set_list_eg_prompt_SQ_judge, set_list_eg_prompt, set_list_eg_prompt_AAEC, set_list_eg_repro, set_list_eg_prompt_AAEC_stance

        if args.data.name== 'aaec':
            set_list_eg_prompt_AAEC('T',args.agent.output_format['T'])
            #set_list_eg_prompt_AAEC_stance()
            #set_list_eg_repro()
            #set_list_eg_prompt_AAEC('S_T') #can be (T_Q or T)
            #set_list_eg_prompt_AAEC_from_link()
        elif args.data.name == 'sq':
            set_list_eg_prompt_SQ()
            set_list_eg_prompt_SQ_judge()
        else:
            #preproc_data(args.data.name,'train',args.agent.cor_text_bool)
            #preproc_data(args.data.name,'validation',args.agent.cor_text_bool) #fb 3600 args 
            # set_list_eg_prompt(args.data.name,'SEP_T',corrected_id='_cor',val_bool =False)#essay with SEP
            # set_list_eg_prompt(args.data.name,'SEP_Q',corrected_id='_cor',val_bool =False)#essay with SEP        
            # set_list_eg_prompt(args.data.name,'SEP_T',corrected_id='_cor',val_bool =True)#essay with SEP
            # set_list_eg_prompt(args.data.name,'SEP_Q',corrected_id='_cor',val_bool =True)#essay with SEP
            # set_list_eg_prompt(args.data.name,'SEP_S',corrected_id='_cor',val_bool =True)#essay with SEP
            # set_list_eg_prompt(args.data.name,'SEP_TQ',corrected_id= '_cor',val_bool =True)#essay with type and quality
            set_list_eg_prompt(args.data.name,'SEP_S',corrected_id='',val_bool =True)#essay with SEP
            set_list_eg_prompt(args.data.name,'SEP_T',corrected_id= '',val_bool =True)#essay with type and quality
            set_list_eg_prompt(args.data.name,'SEP_S',corrected_id='',val_bool =False)#essay with SEP
            set_list_eg_prompt(args.data.name,'SEP_T',corrected_id= '',val_bool =False)#essay with type and quality
            # set_list_eg_prompt(args.data.name,'SEP_Q',corrected_id='',val_bool =True)#essay with SEP
            # set_list_eg_prompt(args.data.name,'SEP_TQ',corrected_id= '',val_bool =True)#essay with type and quality
            
            
    # 2. RUNS (AND ANALYSIS OF THE RUNS)===================================================================================
    if  args.run.id.run:
        import torch
        print("gpu available: " +str(torch.cuda.is_available())) 
        
        # execute all the run from: the list run_type_list, set_run is in util
        for idx_run, run_type in enumerate(args.run.type_list):
            print('\033[35m RUN ' + str(idx_run)+ '/'+ str(len(args.run.type_list))+ ' :  '+run_type + '\033[0m')    
            args = set_run(args,run_type)
            
   
    # 3. ANALYSIS OF THE RUNS================================================================        
    elif args.run.id.ana:# just analyse the runs without prediction, need to update arg 
        import ANA
        from UTILS.util import get_args_from_name

        # for each run mention in name_list, locate them
        for idx, name in enumerate(args.run.name_list):
            #print the number of the analysis in purple
            print('\033[35m ANALYSIS OF: '+name + ':      '+ str(idx)+'/'+str(len(args.run.name_list))+'\033[0m')
            args = get_args_from_name(name)
            # run the analysis

            if post_run_process_bool: # if we want to change the number of data or repetition or the name of the run
                new_nb_data = None
                new_nb_repet= None
                new_spe_name = None
                if input('\033[35m Do you want to change the number of data? (y/n) \033[0m') == 'y':
                    new_nb_data = input('\033[35m Enter the new number of data (or press enter to keep the same): \033[0m')
                    if new_nb_data == '':
                        new_nb_data = None
                    else:
                        new_nb_data = int(new_nb_data)
                if input('\033[35m Do you want to change the number of repetition? (y/n) \033[0m') == 'y':
                    new_nb_repet = input('\033[35m Enter the new number of repetition (or press enter to keep the same): \033[0m')
                    if new_nb_repet == '':
                        new_nb_repet = None
                    else:
                        new_nb_repet = int(new_nb_repet)
                if input('\033[35m Do you want to change the spe name of the run? (y/n) \033[0m') == 'y':
                    new_spe_name = input('\033[35m Enter the new spe name of the run (or press enter to keep the same): \033[0m')
                    if new_spe_name == '':
                        new_spe_name = None
                args = ANA.post_run_process(args,new_nb_data, new_nb_repet, new_spe_name)  
            try:    
                ANA.main(args)
            except:
                print('\033[35m no analysis for '+name+'\033[0m')
                continue
        # end for idx, name in enumerate(args.run.name_list):        
    
    # 4. OVERALL ANALYSIS OF THE RUNS================================================================ 
    try:
        if args.run.id.overall_ana or args.overall_analysis_bool:
            from OVERALL import plot_overall_pos
            plot_overall_pos()
            #OVERALL.main(args)
    except:
        print('\033[35m no overall analysis \033[0m')
        pass
             
    print('END. Total duration: '+str(round((time.time() - start_global_time)/60,2)) )
    print('###############################################################################################################')  
    
    if args.data.name == 'own':
        # Save the input arguments to a JSON file
        import json
        from dataclasses import asdict
        with open(args.run.dir_save+'/input_args.json', 'w') as f:
            json.dump(vars(args_from_parser), f, indent=2)
    
        result = {
            "arg_id": args.output.arg_id,
            "arg_text": args.output.arg_text,
            "arg_type": args.output.arg_type,
            "arg_eff": args.output.arg_eff,
            'annotated_essay': args.output.annotated_essay,
            "final_output": args.output.final_output,
            "memory": asdict(args)
        }

        print("\n===JSON_OUTPUT_START===")
        print(json.dumps(result, indent=2))
        print("===JSON_OUTPUT_END===")
        
        #return args.arg_id, args.arg_text, args.arg_type, args.arg_eff, args.final_output , args #return the args for the own dataset, to be used in the next run
        #end if args.data.name == 'own':
if __name__ == "__main__":
    main()
    a=1
    
    # UTIL
    #rebuild_args('20241210124732_llama3.1_R2_fb2_T_test')
    #transfer_temp_2_keep(name_keep)
    # with open ('./RESULT/keep/'+args.name +"/args"+args.name+".pkl",'wb') as f:
    #     pickle.dump(args,f)







