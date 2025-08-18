                         
import pandas as pd
import ast
import re
from UTILS.util import *

        
def set_list_eg_prompt_SQ_judge():  
    for id_kind_dataset in ['train','val']: 
        df_eg = pd.read_csv(f'./DATA/proc/sq/data_{id_kind_dataset}.csv')# load data at the level of the segment     

        essay_list = []    
        cq_list = []
        
        for idx_essay in range(len(df_eg)):
            sq_json = ast.literal_eval(df_eg['sq'][idx_essay])

            # grab useful 3 cqs and  
            cq_aggregated = ''
            q_aggregated = ''
            useful_count = 0 
            idx_question = 0
            
            while 16>idx_question and len(sq_json)>idx_question:
                q_aggregated += sq_json[idx_question]['cq']+ '\n'  #aggregate all questions up to 16                
                if sq_json[idx_question]['label'] =='Useful' and  useful_count< 3 :
                    cq_aggregated += sq_json[idx_question]['cq']+ '\n'
                    useful_count +=1
                idx_question +=1
            # if less than 8 useful critical questions, skip    
            if useful_count<3:
                print('not enough useful:' + str(useful_count))   
            if idx_question<16:
                print('not enough q:' + str(idx_question)) 
            else: #store 
                cq_list.append(cq_aggregated )
                #grab essay
                prompt_query =f""" Critical questions are the set of enquiries that should be asked in order to judge if an argument is good or fallacious by unmasking the assumptions held by the premises of the argument.
                Select the 3 best critical questions among this list that should be raised before accepting the arguments in the essay. Give one question per line, and do not give any explanation regarding why the question is relevant."""
                essay_temp = """\n#ESSAY:\n""" + df_eg['essay_text'][idx_essay] +"""\n #QUESTIONS\n"""+ q_aggregated + """ \n#QUERY: \n""" + prompt_query #+ outputrequirement
               
                essay_temp.replace('\n', ' ') 
                essay_temp= ' '.join(essay_temp.split())
                essay_list.append(essay_temp)

        #end for idx_essay in range(len(df_eg)):  
        
        #save the list of examples_____________________________________________
        essay_df = pd.DataFrame(essay_list)
        cq_df = pd.DataFrame(cq_list)
    
        essay_df.to_csv('./DATA/proc/sq/eg_for_prompt_in_judge'+id_kind_dataset+'.csv', index=False)
        cq_df.to_csv('./DATA/proc/sq/eg_for_prompt_out_judge'+id_kind_dataset+'.csv', index=False)    

        print('saved ' + id_kind_dataset)
                            
def set_list_eg_prompt_SQ():  
    for id_kind_dataset in ['train','val']: 
        df_eg = pd.read_csv(f'./DATA/proc/sq/data_{id_kind_dataset}.csv')# load data at the level of the segment     

        essay_list = []    
        cq_list = []
        
        for idx_essay in range(len(df_eg)):
            sq_json = ast.literal_eval(df_eg['sq'][idx_essay])

            # grab useful 5 cqs 
            cq_aggregated = ''
            useful_count = 0 
            idx_question = 0
            while useful_count< 8 and len(sq_json)>idx_question:
                if sq_json[idx_question]['label'] =='Useful':
                    cq_aggregated += sq_json[idx_question]['cq']+ '\n'
                    useful_count +=1
                idx_question +=1
            # if less than 8 useful critical questions, skip    
            if useful_count<8:
                print('not enough useful:' + str(useful_count))   
            else: #store 
                cq_list.append(cq_aggregated )
                #grab essay
                essay_temp = "#ESSAY:"+df_eg['essay_text'][idx_essay]+f""" #QUERY: List 8 critical questions that should be raised before accepting the arguments in the given essay. Critical questions are the set of enquiries that should be asked in order to judge if an argument is good or fallacious by unmasking the assumptions held by the premises of the argument.
                Give one question per line. Make the questions simple, and do not give any explanation regarding why the question is relevant."""      
                essay_temp.replace('\n', ' ') 
                essay_temp= ' '.join(essay_temp.split())
                essay_list.append(essay_temp)

        #end for idx_essay in range(len(df_eg)):  
        
        #save the list of examples_____________________________________________
        essay_df = pd.DataFrame(essay_list)
        cq_df = pd.DataFrame(cq_list)
    
        essay_df.to_csv('./DATA/proc/sq/eg_for_topic_'+id_kind_dataset+'.csv', index=False)
        cq_df.to_csv('./DATA/proc/sq/eg_for_prompt_cq_'+id_kind_dataset+'.csv', index=False)    

        print('saved ' + id_kind_dataset)

def set_list_eg_repro():
    # set the list of examples for according to the type of prompt
    # for the ft reproduction trial 
    name_dataset= 'aaec'
    eg_prompt_id ='T'
    corrected_id= ""
    
    prompt = """instruction ### You are an expert in Argument Mining. You are given an essay which contains 
            numbered argument components enclosed by <AC></AC> tags. Your task is to classify each argument 
            components in the essay as either "MajorClaim", "Claim" or "Premise". You must return a list of 
            argument component types in following JSON format: \{"component_types": [component_type (str), 
            component_type (str), ..., component_type (str)] \} input ### Here is the essay text:"""
    prompt =prompt.replace('\n', ' ') 
    prompt= ' '.join(prompt.split())
    
    for data_id in ['train', 'val']:
        #load data from train or validatation set
        df_eg = pd.read_csv('./DATA/proc/'+  name_dataset + '/df_'+data_id+corrected_id+'.csv')# load data at the level of the segment
        data_eg = pd.read_csv('./DATA/proc/'+  name_dataset + '/data_'+data_id+corrected_id+'.csv')# load data at the level of the segment

        eg_list = [] 
        for i, essay_id in enumerate([essay_id for essay_id in df_eg['essay_id'].unique()]):#loop over the unique essay_id
            #get the types of the given essay
            type_list = df_eg.loc[df_eg['essay_id'] == essay_id,'arg_type'].tolist()
            
            eg_i_temp = prompt + data_eg.loc[data_eg['essay_id'] == int(essay_id),'essay_text'].values[0] + " output### " + str(type_list)
            eg_list.append(eg_i_temp)
        #end for i, essay_id in enumerate(essay_id_list):#loop over the unique essay_id
        
        #save the list of examples_______________________________________________________
        eg_df = pd.DataFrame(eg_list)
        eg_df.to_csv('./DATA/proc/'+  name_dataset + '/'+'eg_for_prompt_'+eg_prompt_id+corrected_id+'_'+data_id+'.csv', index=False)
    #  end  for data_id in ['train', 'val']:
    print(eg_prompt_id+'  saved')
        
def set_list_eg_prompt_AAEC(eg_prompt_id,output_format='dic'):
    import re
        # set the list of examples for according to the type of prompt
    # for the ft reproduction trial 
    if eg_prompt_id =='S':
        pass
    elif eg_prompt_id =='T':
        name_dataset= 'aaec'
        corrected_id= ""
        if output_format == 'dic':
            prompt = """###ROLE### You are the most accurate argument type annotator AI.
###OBJECTIVE### Given a text segmented into argument component, identify and extract each type of argument component: Claims or Premises.
###INSTRUCTION###   
- You are given an argumentative paragraph. 
- Each argument component is marked with <AC> at its end
- Your task is to identify the type of each argument component: Claim, or Premise.
- Give your output as a list. For example: ["Claim","Premise","Premise","Premise"]   
- Start by: "#OUTPUT:" and end it with "#END".
###DEFINITION OF ARGUMENT COMPONENT TYPE###
*Claim*
- The main position of the author on the topic
- Often opens or closes the paragraph.
- The paragraph ALWAYS has one main claim; multiple claims may rarely occur if different facets are addressed.
- Claims themselves are not Premises; they require premises for support.
*Premise*
- A reason or justification that supports or refutes a premise or a claim.
- Always linked to a single claim or premise.
- Can be expressed in one sentence or across clauses.
#################################################### 
###QUERY### For each argument component <AC> on the following argumentative paragraph, identify and label its type as either a Claim or a Premise.
#ARGUMENTATIVE PARAGRAPH: """
        elif output_format == 'claim':
            prompt=\
"""###ROLE### You are the most accurate argument type annotator AI.
###OBJECTIVE### Identify the one argument component that expresses the Major Claim.
###INSTRUCTION###   
- You are given an argumentative paragraph. 
- Each argument component is marked with <AC> at its end
- Extract exactly one argument component: the one that serves as the Major Claim
- Do not paraphrase, rephrase, or summarize. Copy the argument component exactly as it appears in the paragraph
- Only one component should be returned — the one that best represents the author’s main position on the topic
- Start by: "#OUTPUT:" and end it with "#END".
###DEFINITION OF MAJOR CLAIM###
- The Major Claim is the main standpoint or position the author takes on the topic.
- It often opens or closes the paragraph.
-It encapsulates the overall conclusion or opinion supported by the rest of the paragraph
#################################################### 
###EXAMPLE1###
#ARGUMENTATIVE PARAGRAPH:
There is no doubt that some behaviors of the tourists are not welcome in the local area <AC>. Firstly, some people leave the rubbish after visiting the attractions <AC>. Therefore, those local residents have to clean the place frequently <AC> so that the new batch of tourists will have a tidy and neat environment <AC>. Moreover, tourists may offend the local people due to their different culture background <AC>. For example, Indians don't eat beef <AC> since they worship cows <AC>. Thus, if tourists want to respect the tradition, they will not order any beef in the local restaurant <AC>.
#OUTPUT:There is no doubt that some behaviors of the tourists are not welcome in the local area #END

###EXAMPLE2###
#ARGUMENTATIVE PARAGRAPH:
First of all, through cooperation, children can learn about interpersonal skills which are significant in the future life of all students <AC>. What we acquired from team work is not only how to achieve the same goal with others but more importantly , how to get along with others <AC>. During the process of cooperation, children can learn about how to listen to opinions of others, how to communicate with others, how to think comprehensively, and even how to compromise with other team members when conflicts occurred <AC>. All of these skills help them to get on well with other people and will benefit them for the whole life <AC>. 
#OUTPUT: First of all, through cooperation, children can learn about interpersonal skills which are significant in the future life of all students #END

###EXAMPLE3###
#ARGUMENTATIVE PARAGRAPH:
Firstly, extra income that women earn will contribute to their family's expenses <AC>. By taking up a job, a wife can earn more money to support her family life <AC>. This is really necessary in cases of her husband's low salary and the difficulty of getting a good job at the present <AC>. So, it is a normal practice for women to be helpmates in earning money <AC>.
#OUTPUT: So, it is a normal practice for women to be helpmates in earning money #END

#################################################
#ARGUMENTATIVE PARAGRAPH:"""

    elif eg_prompt_id =='S_T_Q':
        name_dataset= 'aaec'
        corrected_id= ""
        
        prompt = """###ROLE### You are the most accurate argument type annotator AI.
###OBJECTIVE### Given a text segmented into argument component, identify and extract each type of argument component: Claims or Premises.
###INSTRUCTION###   
- You are given an argumentative paragraph. 
- Each argument component is marked with <AC> at its end
- Your task is to identify the type of each argument component: Claim, or Premise.
- Give your output as a list. For example: ["Claim","Premise","Premise","Premise"]   
- Start by: "#OUTPUT:" and end it with "#END".
###DEFINITION OF ARGUMENT COMPONENT TYPE###
*Claim*
- The main position of the author on the topic
- Often opens or closes the paragraph.
- The paragraph ALWAYS has one main claim; multiple claims may rarely occur if different facets are addressed.
- Claims themselves are not Premises; they require premises for support.
*Premise*
- A reason or justification that supports or refutes a premise or a claim.
- Always linked to a single claim or premise.
- Can be expressed in one sentence or across clauses.
#################################################### 
###EXAMPLE1###
#ARGUMENTATIVE PARAGRAPH:
There is no doubt that some behaviors of the tourists are not welcome in the local area <AC>. Firstly, some people leave the rubbish after visiting the attractions <AC>. Therefore, those local residents have to clean the place frequently <AC> so that the new batch of tourists will have a tidy and neat environment <AC>. Moreover, tourists may offend the local people due to their different culture background <AC>. For example, Indians don't eat beef <AC> since they worship cows <AC>. Thus, if tourists want to respect the tradition, they will not order any beef in the local restaurant <AC>.
#ARGUMENT COMPONENT COUNT: 8
#OUTPUT: ["Claim","Premise","Premise","Premise","Premise","Premise","Premise","Premise"] #END

###EXAMPLE2###
#ARGUMENTATIVE PARAGRAPH:
First of all, through cooperation, children can learn about interpersonal skills which are significant in the future life of all students <AC>. What we acquired from team work is not only how to achieve the same goal with others but more importantly , how to get along with others <AC>. During the process of cooperation, children can learn about how to listen to opinions of others, how to communicate with others, how to think comprehensively, and even how to compromise with other team members when conflicts occurred <AC>. All of these skills help them to get on well with other people and will benefit them for the whole life <AC>. 
#ARGUMENT COMPONENT COUNT: 4
#OUTPUT: ["Claim","Premise","Premise","Premise"] #END

###EXAMPLE3###
#ARGUMENTATIVE PARAGRAPH:
Firstly, extra income that women earn will contribute to their family's expenses <AC>. By taking up a job, a wife can earn more money to support her family life <AC>. This is really necessary in cases of her husband's low salary and the difficulty of getting a good job at the present <AC>. So, it is a normal practice for women to be helpmates in earning money <AC>.
#ARGUMENT COMPONENT COUNT: 3
#OUTPUT: ["Premise","Premise","Claim"] #END

#################################################
###QUERY### For each argument component <AC> on the following argumentative paragraph, identify and label its type as either a Claim or a Premise. Exactly one component is a Claim; all others are Premises.
#ARGUMENTATIVE PARAGRAPH: First of all, to obtain information, using the internet is quicker and more convenient than reading newspapers <AC>. Contrary to the past when people had to wait long hours to take a daily newspaper, nowadays, they can acquire latest news updated every second through their mobile phones or computers connected to the internet, everywhere and at anytime <AC>. As can be seen, these devices and machines are very common in all parts of the world, making it easier for people to read a number of things that newspapers can not provide in only some pages <AC>. Hence, the print media has failed to keep its important role in the provision of information <AC>. """
    else:
        raise ValueError('eg prompt id not recognized')
    #end if eg_prompt_id =='T':
    
    #prompt = prompt.replace('\n', ' ') 
    #prompt = ' '.join(prompt.split())
    
    for data_id in ['train', 'val']:
        #load data from train or validatation set
        df_eg = pd.read_csv('./DATA/proc/'+  name_dataset + '/df_'+data_id+corrected_id+'.csv')# load data at the level of the segment
        data_eg = pd.read_csv('./DATA/proc/'+  name_dataset + '/data_'+data_id+corrected_id+'.csv')# load data at the level of the segment

        eg_list = [] 
        counter = 0
        for i, essay_id in enumerate(df_eg['essay_id'].unique()):#loop over the unique essay_id
            #PARAGRAPH LEVEL <-----------
            for idx_para, df_eg_para in df_eg[df_eg['essay_id'] == essay_id].groupby('para_id', sort = False):
                if df_eg_para['para_tag'].iat[0] != 'body':
                    continue

                #get the types of the given essay
                type_list = df_eg_para['arg_type'].tolist()
                claim_idx = [key for key, value in enumerate(type_list) if value == 'Claim']#get the index of the MajorClaim
                #print(claim_idx)
                if len(claim_idx) >1:
                    counter +=1
                    print('more than one claim in the paragraph: ' + str(essay_id) + ' ' + str(df_eg_para['para_id'].iat[0]))
                    continue
                else:
                    claim = df_eg_para.loc[df_eg_para['arg_type'] == 'Claim', 'arg_text'].values[0] if len(claim_idx) > 0 else None
                # extract the essay 
                #essay = data_eg.loc[data_eg['essay_id'] == int(essay_id),'essay_text'].values[0]
                essay = ' <AC> '.join(df_eg_para['arg_text'].tolist())+ ' <AC> ' #join the argument components with <AC> tags
                #remove the prompt from the essay
                #essay_without_prompt = essay.split('</prompt>')[1] 
                # if eg_prompt_id == 'S_T_Q':
                #     essay = re.sub(r'</?AC>', '', essay) #remove the <AC> </AC> tags from the essay
                # # compile a regex that captures everything between <AC> and </AC>
                # import re
                # pattern = re.compile(r"<AC>(.*?)</AC>", flags=re.DOTALL)
                # label_iter = iter(type_list)

                def repl(m):
                    # get next label (or fall back to 'AC' if you run out)
                    label = next(label_iter, "AC")
                    inner = m.group(1)
                    #return f"<{label}>{inner}</{label}>"
                    if 'T_Q' in eg_prompt_id:
                        return f"<{label},Effective>{inner}" 
                if output_format == 'dic':
                    eg_i_temp = prompt + essay + f"#ARGUMENT COMPONENT COUNT: {len(type_list)}" +  " #OUTPUT: " +f"[{', '.join(type_list)}]"+ " #END"
                elif output_format == 'claim':
                    eg_i_temp = prompt + essay + " #OUTPUT: " + claim + " #END"                    
                eg_list.append(eg_i_temp)
        #end for i, essay_id in enumerate(essay_id_list):#loop over the unique essay_id
        print('counter for more than one claim in the paragraph: ' + str(counter))
        #save the list of examples_______________________________________________________
        eg_df = pd.DataFrame(eg_list)
        eg_df.to_csv(f'./DATA/proc/{name_dataset}/eg_{output_format}_{eg_prompt_id}{corrected_id}_{data_id}.csv', index=False)
    #  end  for data_id in ['train', 'val']:
    print(eg_prompt_id+'  saved')
    
    
def set_list_eg_prompt_AAEC_stance():
    
    import re
    prompt = f"""###ROLE### You are the most accurate stance Annotator AI.
                            ###OBJECTIVE### Given a text, identify and extract the stance on the topic.
                            ###DEFINITION OF STANCE###
                            -Main position i.e. major claim on the topic.
                            -It should reflect the author’s overall attitude or conclusion regarding the issue
                            - Important: It is self-contained and does not require additional context to be understood.
                        ###INSTRUCTIONS###
                        -You are given a short text discussing a specific topic.
                            -Your task is to extract the assertion that clearly expresses the self-contained stance of the text.
                            -Important: Use the exact words from the original text. Do not paraphrase, rephrase, summarize, or modify the sentence in any way.
                            -If no clear stance is expressed, respond with “No explicit stance found.”
                        - Start by: "#OUTPUT:" and end it with "#END".
                            ###EXAMPLE###
                            #TOPIC: International tourism leads to both - tension and understanding 
                            #TEXT: I agree with both opinions that international tourism not only causes tension but also leads to understanding between people from different culture,
                            because most people will be trying to understand each other after they have conflict or debates. 
                            #OUTPUT: international tourism not only causes tension but also leads to understanding between people from different culture #END
                            ###QUERY### Extract the author’s stance from the following text using their exact original wording:"""
    
    prompt= ' '.join(prompt.split())
    prompt= prompt.strip()
    
    for data_id in ['train', 'val']:
        #load data from train or validatation set
        df_eg = pd.read_csv('./DATA/proc/aaec/df_'+data_id+'_double.csv')# load data at the level of the segment
        data_eg = pd.read_csv('./DATA/proc/aaec/data_'+data_id+'_double.csv')# load data at the level of the segment

        eg_list = [] 
        for i, essay_id in enumerate(df_eg['essay_id'].unique()):#loop over the unique essay_id
            #get the types of the given essay
            MC = df_eg.loc[(df_eg['essay_id'] == essay_id) & (df_eg['arg_type']=='Position'),'arg_text'].values[0]
            # extract the essay 
            essay = data_eg.loc[data_eg['essay_id'] == int(essay_id),'essay_text'].values[0]
            # try:
            #     annotated_essay_intro = essay.split('</prompt>')[1]   
            # except IndexError:
            #     continue 
            annotated_essay_intro = essay.split('</para-intro>')[0]
            annotated_essay_intro = annotated_essay_intro.replace('<para-intro>', '').replace('</para-intro>', '').strip()
            annotated_essay_intro = annotated_essay_intro.replace('<AC>', '')
            text = annotated_essay_intro.replace('</AC>', '')
            #remove the prompt from the essay
            topic = data_eg.loc[data_eg['essay_id'] == int(essay_id),'topic'].values[0]

            eg_i_temp = f"{prompt} #TOPIC: {topic} #TEXT: {text} #OUTPUT: {MC} #END"
            eg_list.append(eg_i_temp)
        #end for i, essay_id in enumerate(essay_id_list):#loop over the unique essay_id
        
        #save the list of examples_______________________________________________________
        eg_df = pd.DataFrame(eg_list)
        eg_df.to_csv(f'./DATA/proc/aaec/eg_pos_{data_id}.csv', index=False)
    #  end  for data_id in ['train', 'val']:
        
def set_list_eg_prompt_AAEC_from_link():
    # set the list of examples for according to the type of prompt
    # for the ft reproduction trial 
    name_dataset= 'aaec'
    eg_prompt_id ='T'
    corrected_id= ""
    
    prompt = """#ROLE: You are an Argument Annotator AI.  OBJECTIVE: Analyze a segmented essay and determine the most direct support relationships among its argument components. 
               #INPUT: The essay text, in which:
                -The subject of the essay is wrapped in <prompt> </prompt>. 
                -Major claims are wrapped in <MajorClaim> </MajorClaim>.
                -Supporting arguments components are wrapped in <AC> </AC>
                #TASK: For each <AC> component, identify which unique other component it supports. Starts your final response by : "#OUTPUT:" and ends it with "#END".
                #ESSAY """
    prompt = prompt.replace('\n', ' ') 
    prompt = ' '.join(prompt.split())
    
    for data_id in ['train', 'val']:
        #load data from train or validatation set
        df_eg = pd.read_csv('./DATA/proc/'+  name_dataset + '/df_'+data_id+corrected_id+'.csv')# load data at the level of the segment
        data_eg = pd.read_csv('./DATA/proc/'+  name_dataset + '/data_'+data_id+corrected_id+'.csv')# load data at the level of the segment

        eg_list = [] 
        eg_verif = []
        for i, essay in df_eg.groupby(df_eg['essay_id'], sort = False):#loop over the unique essay_id
            essay_id = essay['essay_id'].iat[0]# get the list of unique essay_id
            eg_i_temp =[]
            essay_text = data_eg.loc[data_eg['essay_id'] == int(essay_id),'essay_text_mc'].iat[0]#essay with major claim
            for _,arg in essay.iterrows():
                if not pd.isna(arg['arg_rel_type']): 
                    eg_i_temp.append( '<AC>'+arg['arg_text']+'</AC> <' +arg['arg_rel_type'] +'>'+arg['arg_relation']  + ' ')
                
            eg_list.append([prompt + essay_text + " #OUTPUT:" + ''.join(eg_i_temp)+ " #END"])
            eg_verif.append(" #OUTPUT:" + ''.join(eg_i_temp)+ " #END")
        #end for i, essay in df_eg.groupby(df_eg['essay_id'], sort = False):
        
        #save the list of examples_______________________________________________________
        eg_df = pd.DataFrame(eg_list)
        eg_verif = pd.DataFrame({'essay_id':[essay_id for essay_id in df_eg['essay_id'].unique()],'llm_output':eg_verif})
        eg_df.to_csv('./DATA/proc/'+  name_dataset + '/'+'eg_for_prompt_'+eg_prompt_id+corrected_id+'_'+data_id+'.csv', index=False)
        eg_verif.to_csv('./DATA/proc/'+  name_dataset + '/'+'eg_verif_'+eg_prompt_id+corrected_id+'_'+data_id+'.csv', index=False)
        
    #  end  for data_id in ['train', 'val']:
    print(eg_prompt_id+'  saved')
        
def set_list_eg_prompt(name_dataset, eg_prompt_id, corrected_id, val_bool =False):

    # set the list of examples for according to the type of prompt
    #load data from train set
    if val_bool: #load data from val set
        df_eg = pd.read_csv('./DATA/proc/'+  name_dataset + '/df_val'+corrected_id+'.csv')# load data at the level of the segment
    else: 
        df_eg = pd.read_csv('./DATA/proc/'+  name_dataset + '/df_train'+corrected_id+'.csv')# load data at the level of the segment     
        
    #remove major claim and paragraph with more than 1 claims
    #replace claimfor and claim against by claim
    #mc_idx =df_eg[df_eg['arg_type']=='MajorClaim']['essay_id'].unique()
    df_eg=df_eg.drop(labels = df_eg[df_eg['arg_type']=='MajorClaim'].index, axis = 0)

    #loop over the unique essay_id
    for i, essay_id in enumerate(df_eg['essay_id'].unique()):
      filtered_df_eg = df_eg.loc[
      (df_eg['essay_id'] == essay_id) &
      ((df_eg['arg_type'] == 'ClaimFor') | (df_eg['arg_type'] == 'ClaimAgainst'))]

      # Check if the filtered DataFrame has more than 2 rows
      while len(filtered_df_eg) >2:
          # Get the index of the second row in the filtered DataFrame
          second_row_index = filtered_df_eg.iloc[1].name  # Use .name to get the original index

          # Drop the second row from the original DataFrame
          df_eg = df_eg.drop(index=second_row_index)
          print(f"Removed index {second_row_index} from dataset")
          filtered_df_eg = df_eg.loc[
          (df_eg['essay_id'] == essay_id) &
          ((df_eg['arg_type'] == 'ClaimFor') | (df_eg['arg_type'] == 'ClaimAgainst'))]
    #end for i, essay_id in enumerate(df_eg['essay_id'].unique()):

    df_eg.loc[df_eg['arg_type']=='ClaimFor','arg_type'] = 'Claim'
    df_eg.loc[df_eg['arg_type']=='ClaimAgainst','arg_type'] = 'Claim'

    eg_list = [] 
    essay_id_list = [essay_id for essay_id in df_eg['essay_id'].unique()]# get the list of unique essay_id 
    
    for i, essay_id in enumerate(essay_id_list):#loop over the unique essay_id
        #get the segments, type and quality of the segments for the essay_id
        segments = df_eg.loc[df_eg['essay_id'] == essay_id,'arg_text'].tolist()
        type_list = df_eg.loc[df_eg['essay_id'] == essay_id,'arg_type'].tolist()
        if name_dataset == 'fb':
            eff_list = df_eg.loc[df_eg['essay_id'] == essay_id,'arg_eff'].tolist()
        
        # extract the essay
        eg_i  = """ **ESSAY**:"""+ ' '.join(segments) + ' '
        # extract type and quality for each segments for the essay_id
        eg_i_temp = ''
        
        for idx_segment in range(0, len(segments)):
            if  'SEP' in eg_prompt_id:
                if 'TQ' in eg_prompt_id:
                    eg_i_temp += segments[idx_segment] + " <"+ type_list[idx_segment]+","+ eff_list[idx_segment]+ "> "
                elif 'T' in eg_prompt_id:
                    eg_i_temp += segments[idx_segment] + " <"+ type_list[idx_segment]+ "> "
                elif 'Q' in eg_prompt_id:
                    eg_i_temp += segments[idx_segment] + " <"+ eff_list[idx_segment]+ "> "
                elif 'S' in eg_prompt_id:
                  eg_i_temp += segments[idx_segment] + " <SEP> "
                else:
                    raise ValueError('eg prompt id not recognized')
            else:
                raise ValueError('eg prompt not recognized')
        #end for idx_segment in range(0, len(segments)):
        eg_list.append(eg_i_temp)
    #end for i, essay_id in enumerate(essay_id_list):#loop over the unique essay_id
    
    #save the list of examples_______________________________________________________
    eg_df = pd.DataFrame(eg_list)
    if val_bool:
        eg_df.to_csv('./DATA/proc/'+  name_dataset + '/'+'eg_for_prompt_'+eg_prompt_id+corrected_id+'_val.csv', index=False)
    else: 
        eg_df.to_csv('./DATA/proc/'+  name_dataset + '/'+'eg_for_prompt_'+eg_prompt_id+corrected_id+'.csv', index=False)
    print(eg_prompt_id+'  saved')
