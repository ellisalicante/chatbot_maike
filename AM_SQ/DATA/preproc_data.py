import json
import ast
from sklearn.model_selection import train_test_split
from  UTILS.util_data import *
from itertools import compress
from UTILS.util_proc_text import clean_string

def fb(name_dataset, cor_bool):
    print('processing data')
    dir_data = 'DATA/row/'+name_dataset+'/'
    #if need to change the name of the columns
    if False:

        # Loop over all files in the folder
        for filename in os.listdir(dir_data):
            if filename.endswith(".csv"):  # Process only CSV files
                file_path = os.path.join(dir_data, filename)
                
                # Read the CSV file
                df = pd.read_csv(file_path)
                
                # Rename columns if they exist
                column_mapping = {
                    'id': 'essay_id',
                    'discourse_id': 'arg_id', 
                    'discourse_text': 'arg_text', 
                    'discourse_type': 'arg_type', 
                    'discourse_effectiveness': 'arg_eff'
                }
                df = df.rename(columns=column_mapping)
                
                # Save the updated DataFrame to the output folder
                output_path = os.path.join(dir_data, filename)
                df.to_csv(output_path, index=False)
                
                print(f"Processed and saved: {output_path}")
        #end for filename in os.listdir(dir_data):
    #end if False:
    #split_dataset(dir_data)
    for idx_dataset_type in ['train','validation','test']:

        # 1. Load data
        print('loading data')
        df = pd.read_csv(dir_data+idx_dataset_type+'_split.csv')

        #2. Preprocess data
        print('preprocessing data')
        df, data, df_cor, data_cor = preprocess(df, cor_bool)
            
        #3. ana data and compare with cor data
        #ana_cor(df, df_cor)
        if idx_dataset_type == 'validation':
            idx_dataset_type = 'val'  
        data.to_csv('./DATA/proc/'+  name_dataset + '/'+'data_'+idx_dataset_type +'.csv', index=False)
        df.to_csv('./DATA/proc/'+  name_dataset + '/'+'df_'+idx_dataset_type +'.csv', index=False)
        
        if cor_bool == True:
            df_cor.to_csv('./DATA/proc/'+  name_dataset + '/'+'df_'+'test' +'_cor.csv', index=False)
            data_cor.to_csv('./DATA/proc/'+  name_dataset + '/'+'data_'+'test' +'_cor.csv', index=False)
def sq(name_dataset, cor_bool):            
    #1. load row data_______________________________________
    print('loading data')
    with open(f'./DATA/row/sq/validation.json','r', encoding='utf-8') as file:
        #with open(f'./DATA/row/sq/compet.json','r', encoding='utf-8') as file:
        raw_data = json.load(file)
    set_sch()
    # 2. grab the relevant data________________________ 
    essay_id_list = []
    essay_text_list = []
    sq_list = []
    dataset_id = []
    schemes =[]
    
    for idx_essay in raw_data.keys():
        print(idx_essay)
        essay_id_list.append(idx_essay)
        essay =raw_data[idx_essay]['intervention'].split('"',1)[1]
        essay_text_list.append(essay[:-1])
        sq_list.append(raw_data[idx_essay]['cqs'])
        dataset_id.append(raw_data[idx_essay]['dataset'])
        schemes.append(raw_data[idx_essay]['schemes'])   
        
    # 3. create the DataFrame data_______________________
    data = pd.DataFrame({'dataset_id': dataset_id, 'essay_id': essay_id_list, 'essay_text': essay_text_list,
                        'schemes':schemes, 'sq': sq_list,})#'nb_useful': [sum([item['label']=='Useful' for item in sq]) for sq in sq_list],
                        #'perc_useful': [sum([item['label']=='Useful' for item in sq])/len(sq) for sq in sq_list],'nb_cq': [len(sq) for sq in sq_list]})
    #clean sche
    data['schemes_proc'] = data['schemes'].apply(lambda x: list(dict.fromkeys(x)))
    existing_labels = set([label for sublist in data['schemes_proc'] for label in sublist])

    def merge_er_labels(label_list):
        new_list = []
        for label in label_list:
            if label == "ERAdHominem":  # Explicitly handle ERAdHominem
                new_list.append("Ad hominem")
            elif label == "ERExpertOpinion":  # Explicitly handle ERAdHominem
                new_list.append("ExpertOpinion")
            elif label.startswith("ER") and label[2:] in existing_labels:
                new_list.append(label[2:])
            else:
                new_list.append(label)
        return new_list

    # Apply the merging function
    data['schemes'] = data['schemes_proc'].apply(merge_er_labels)
    
    #4. split the data_________________________    
    #ana_sq(data,'data',log =None, args=None,spe_path='DATA/proc/sq/',name_fig='data_stat')
    data_train, data_temp = train_test_split(data, test_size=0.6, random_state=3948)
    data_val, data_test = train_test_split(data_temp, test_size=0.7, random_state=3948)
    
    # find a split with at least 8 useful questions in the train and val set, trial rejection
    # while not success:
    #     seed += 1
    #     data_train, data_temp = train_test_split(data, test_size=0.6, random_state=3948)
    #     data_val, data_test = train_test_split(data_temp, test_size=0.7, random_state=3948)

    #     # Check train set
    #     train_check = all(
    #         np.sum([sq['label']=='Useful' for sq in data_train['sq'].iloc[idx]]) >= 8 for idx in range(len(data_train))
    #     )

    #     # Check validation set
    #     val_check = all(
    #         np.sum([sq['label']=='Useful' for sq in data_val['sq'].iloc[idx]]) >= 8
    #         for idx in range(len(data_val))
    #     )

    #     if train_check and val_check:
    #         success = True
    #     else:
    #         print('error')


    # success =False
    # seed = 0
    # #4.split and save the data
    # while success == False:
    #     seed = seed +1
    #     data_train, data_temp = train_test_split(data, test_size=0.6, random_state=seed)
    #     data_val, data_test = train_test_split(data_temp, test_size=0.7, random_state=seed)


    #     for idx in range(len(data_train)):
    #         if np.sum([data_train['sq'][i]['label'] for i in range(len(data_train['sq'].iloc[idx]))]) < 8:
    #             print('error')
    #             break
    #     for idx in range(len(data_val)):
    #         if np.sum([data_val['sq'][i]['label'] for i in data_val['sq'].iloc[idx]]) < 8:
    #             print('error')
    #             break
    #     success = True
        
    #5 save__________________________________________________
    data_train.to_csv('./DATA/proc/sq/data_train.csv', index=False)
    print('data_train saved. lenght ' +str(len(data_train)))
    data_val.to_csv('./DATA/proc/sq/data_val.csv', index=False)
    print('data_val saved. lenght ' +str(len(data_val)))
    data_test.to_csv('./DATA/proc/sq/data_test.csv', index=False)
    print('data_test saved. lenght ' +str(len(data_test)))
    
    # 6 analysis of the data____________________________________________________
    # ana_sq(data_train,'data_train: ' + str(len(data_train)),log =None, args=None,spe_path='DATA/proc/sq/',name_fig='train_stat')
    # ana_sq(data_val,'data_val '+ str(len(data_val)),log =None, args=None,spe_path='DATA/proc/sq/',name_fig='val_stat')
    # ana_sq(data_test,'data_test '+ str(len(data_test)),log =None, args=None,spe_path='DATA/proc/sq/',name_fig='test_stat')
def old_aaec(name_dataset, cor_bool):
    from transformers import BartTokenizer
    print('loading data')
    for idx_dataset_type in ['train','test','dev']:
        #1. load row data   and initialisation variables
        with open(f'./DATA/row/AAEC/aaec_para_{idx_dataset_type}.mrp' , 'r', encoding='utf-8') as file:
            raw_data = [json.loads(line.strip()) for line in file]

        bart_tokenizer = BartTokenizer.from_pretrained("facebook/bart-base", add_prefix_space=True)
        
        essay_id_list = []
        para_id_list = []
        arg_id_list =   [] 
        para_text_list = [] 
        arg_text_list = [] 
        arg_type_list =[] 
        arg_relation_list = [] 
        arg_relation_type_list = [] 
        essay_nodes_list = [] 
        essay_edges_list = [] 
        essay_text_list = []
        
        type_label_update= { 'AAECPARA_Premise': 'Premise', 'AAECPARA_Position': 'Position', 'AAECPARA_Claim:For': 'ClaimFor', 'AAECPARA_Claim:Against': 'ClaimAgainst'}
        relation_type_label_update = {'AAECPARA_supports': 'Support', 'AAECPARA_attacks': 'Attack'}
        
        #loop through the paragraphs (1314 in train)
        for para in raw_data:
            # 2. ini and grab the essay id and paragraph id, text 
            essay_id = para['id'][5:8]
            essay_id = para['id']
            para_id = para['id']
            para_text = para['input']
            essay_text = ''
            
            # 3. loop through the arguments of the paragraph
            for arg in para['nodes']:
                arg_id = arg['id']
                arg_type = type_label_update[arg['label']]

                span = arg['anchors'] #grab the span of the node
                span_s = span[0]['from'] #start of the span
                span_e = span[0]['to'] #end of the span
                
                tokens = bart_tokenizer.tokenize(para_text[span_s:span_e].replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').strip(), add_prefix_space=True)
                #str_id += len(para_text[span_s:span_e]) #increment the string id with the length of the current token
                
                arg_text =  bart_tokenizer.convert_tokens_to_string(tokens)
                essay_text+= arg_text + ' '
                
                # 5. grab the relation of the arg
                if arg['label'] == 'AAECPARA_Premise':
                    temp_relation = [(item['source'], item['label']) for item in para['edges'] if item['target'] == arg['id']]
                    if len(temp_relation) == 1:
                        arg_relation = temp_relation[0][0]
                        arg_relation_type = relation_type_label_update[temp_relation[0][1]]
                    else:
                        raise ValueError('Too many relations')
                else:
                    arg_relation = ''
                    arg_relation_type = ''
                    
                # 6. append this arg data extracted to temp_list
                essay_id_list.append(essay_id)
                para_id_list.append(para_id)
                arg_id_list.append(str(arg_id))
                para_text_list.append(para_text)
                arg_text_list.append(arg_text)
                arg_type_list.append(arg_type)
                arg_relation_list.append(arg_relation)
                arg_relation_type_list.append(arg_relation_type)
                
            # end for arg in para['nodes']:
            essay_text_list.append(para_text)
            essay_nodes_list.append([para['nodes']]) 
            essay_edges_list.append([para['edges']])
            
        #end for para in raw_data:        

        # 7. create the DataFrame df and data
        df = pd.DataFrame({'essay_id':essay_id_list, 'para_id':para_id_list,  'para_text':para_text_list,
                            'arg_id':arg_id_list,'arg_text':arg_text_list, 'arg_type':arg_type_list, 'arg_relation':arg_relation_list,
                        'arg_relation_type':arg_relation_type_list})
        
        df, data,df_cor,data_cor = preprocess(df, cor_bool)
        #8. postprocessing to have df and data at the level at the paragraph and not the essay 
        # update all claimfor and claimagainst to claim
        df.loc[df['arg_type']=='ClaimAgainst','arg_type'] = 'Claim'
        df.loc[df['arg_type']=='ClaimFor','arg_type'] = 'Claim'
        
        #remove the major claim from the data
        mc_idx =df[(df['arg_type']=='Position') ]['essay_id'].unique()
        data = data.drop(labels = data[data['essay_id'].isin(mc_idx)].index, axis = 0)
        df=df.drop(labels = df[df['arg_type']=='Position'].index, axis = 0)
        if idx_dataset_type == 'dev':
            idx_dataset_type = 'val'

        data.to_csv('./DATA/proc/'+  name_dataset + '/'+'data_'+idx_dataset_type +'.csv', index=False)
        df.to_csv('./DATA/proc/'+  name_dataset + '/'+'df_'+idx_dataset_type +'.csv', index=False)
        
        if cor_bool == True:
            df_cor.to_csv('./DATA/proc/'+  name_dataset + '/'+'df_'+idx_dataset_type +'_cor.csv', index=False)
            data_cor.to_csv('./DATA/proc/'+  name_dataset + '/'+'data_'+idx_dataset_type +'_cor.csv', index=False)
            
        # 9. Extract the major claim from the DataFrame 
        # major_claim_list = []
        # df['essay_reconst'] = df['essay_id'].apply(lambda x: x[5:8])
        # # loop over all essay 
        # for essay_id in df['essay_reconst'].unique():
        #     print(essay_id)
        #     # grab the first major claim of this essay
        #     major_claim = df.loc[(df['essay_reconst']==essay_id) &(df['arg_type'] == 'Position'), 'arg_text'].values[0]
            
        #     #store it
        #     major_claim_list= major_claim_list + [major_claim]*sum(df['essay_reconst']==essay_id)

        # df['major_claim'] = major_claim_list
        
    #end  for idx_dataset_type in ['train','val','dev']:
def aaec(name_dataset, cor_bool):
    
    def remap_ac_to_mc(text: str, flags: list[bool]) -> str:
        """
        1) For each <AC> in the text, if flags[i] is True, replace that <AC> with <MC>.
        2) Then for each <MC> in the resulting text, replace the very next </AC> with </MC>.
        """
        # Step 1: replace selected opening tags
        count = 0
        def open_repl(m):
            nonlocal count
            i = count
            count += 1
            return "<Position>" if i < len(flags) and flags[i] else m.group(0)

        text = re.sub(r"<AC>", open_repl, text)

        # Step 2: for each <MC>, replace the next </AC> with </MC>
        result = []
        i = 0
        while True:
            idx_mc = text.find("<Position>", i)
            if idx_mc == -1:
                result.append(text[i:])
                break

            # copy up to and including this <MC>
            result.append(text[i:idx_mc + len("<Position>")])
            i = idx_mc + len("<Position>")

            # find next closing AC
            idx_close = text.find("</AC>", i)
            if idx_close == -1:
                # no more </AC>, just copy rest
                result.append(text[i:])
                break

            # copy part between <MC> and </AC>
            result.append(text[i:idx_close])
            # replace this </AC> with </MC>
            result.append("</Position>")
            i = idx_close + len("</AC>")

        return "".join(result)

    # 0. load row data and split_______________________________
    raw_data = pd.read_csv(f'./DATA/row/AAEC/PE_data.csv', encoding='utf-8')
    #split the data according to the provided split
    split_id = pd.read_csv('./DATA/row/AAEC/train-test-split.csv',sep=';')
    data_raw_train = raw_data[raw_data['essay_id'].isin(split_id[split_id['SET'] == 'TRAIN'].index)]
    data_raw_test = raw_data[raw_data['essay_id'].isin(split_id[split_id['SET'] == 'TEST'].index)]

    # loop through train and test kind of split
    for kind_split, raw_data in zip(['train','test'],[data_raw_train, data_raw_test]):
        print(kind_split)
        essay_id = []
        essay_id_arg_lvl = []
        essay_text = []
        essay_text_mc = []
        essay_text_arg_lvl =[]
        topic = []
        para_tag= []
        para_id = []
        
        arg_text = []
        arg_text_extended = []
        arg_text_extended_df = []
        arg_id = []
        arg_type = []

        arg_rel = []
        arg_rel_type = []
        ID_full = []
        
        # 1. grab the relevant data and put it in the right format________  ____________________
        #Loop through each essay
        for idx_essay in raw_data['essay_id'].unique():
            print(idx_essay)
            essay_id.append(idx_essay)
            
            #initialize
            arg_text_essay_level= []
            arg_text_extended_essay_level= []
            arg_type_essay_level= []
            rel_essay_level = []
            rel_type_essay_level = []
            essay_mc = ''
            arg_idx_essay_lvl = -1
            
            #reconstruct the essay from the paragraphs by aggregating them
            essay = ''.join(raw_data[raw_data['essay_id'] == idx_essay]['para_text'].values)
            essay = essay.split('</prompt>')[1]  # Ensure AC tags are properly formatted
            # if not double_labels_bool:
            #     essay = essay.replace('<AC>', '').replace('</AC>', '<AC>').strip()  # Ensure AC tags are properly formatted
            essay_text.append(essay)
            
            # Loop through each paragraph in the essay #raw_data[(raw_data['para_types']  != 'prompt') &
            for idx_para, para in  raw_data[(raw_data['essay_id'] == idx_essay)].iterrows():
                if para['para_types'] == 'prompt':
                    topic.append(para['para_text'].replace('<prompt>', '').replace('</prompt>', '').strip())
                else:
                    # a. grab each argument and store the text and the type-----------------------------------
                    ACs =re.findall(r'<AC>(.*?)</AC>', para['para_text'], flags=re.DOTALL)
                    
                    para_text_single = para['para_text'].replace('<AC>', '').replace('</AC>', '<AC>').strip()  # Ensure AC tags are properly formatted 
                    para['para_text'] = para_text_single
                    tags_to_remove = ['prompt','para-intro','para-body','para-conclusion']
                    ACs_extended = re.findall(r'(.*?)<AC>',re.sub(r'<\s*\/?\s*(' + '|'.join(tags_to_remove) + r')\s*[^>]*>', '', para_text_single).strip(), flags=re.DOTALL)
                    
                    # Strip leading punctuation and whitespace from each AC
                    punctuation_to_strip = ('.', ',', '!', ';', '?')
                    ACs = [ac.lstrip(''.join(punctuation_to_strip) + ' ').strip() for ac in ACs]
                    ACs_extended = [ac.lstrip(''.join(punctuation_to_strip) + ' ').strip() for ac in ACs_extended]    
                                        
                    arg_text_essay_level.extend(ACs)
                    arg_text_extended_essay_level.extend(ACs_extended)
                    
                    #type arg
                    AC_types = ast.literal_eval(para['AC_types'])
                    AC_types = [t if t != 'MajorClaim' else 'Position' for t in AC_types] # replace Position by Position
                    arg_type.extend(AC_types)# if len(ast.literal_eval(para['AC_types']))>0 else ';')
                    arg_type_essay_level.extend(AC_types)
                    
                    # b. grab the relation and the type of relation ------------------------------------
                    ARs_type = ast.literal_eval(para['AR_types'])
                    AR_pairs = ast.literal_eval(para['AR_pairs'])
                    # Build a lookup dict: target_idx → source_idx
                    mapping_rel = { target: source for source, target in AR_pairs }
                    mapping_rel_type = { target: ARs_type[idx] for idx,(_,target) in enumerate(AR_pairs)}
                    # map the ACs to their corresponding source indices
                    rel_para_level = [ACs[mapping_rel[idx]] if idx in mapping_rel else '' for idx in range(len(ACs))]
                    rel_type_para_level =  [mapping_rel_type[idx] if idx in mapping_rel_type else '' for idx in range(len(ACs))]
                    
                    # c. store the type of paragraph-------------------------------------------------
                    para_tag.extend([para['para_types']]*len(ACs))
                    para_id.extend([para['para_id']]*len(ACs))
                    
                    # d. add major claim label to the essay text segmented with AC
                    essay_mc = essay_mc + remap_ac_to_mc(para['para_text'],[t == 'Position' for t in AC_types])
                    
                    #loop over each arguments
                    for idx_arg in list(range(len(ACs))):
                        arg_idx_essay_lvl += 1
                        arg_id.append(arg_idx_essay_lvl)
                        #build and unique id for each argument containing the essay id, paragraph id and arg id
                        #ID_full.append('essay'+str(para['essay_id'])+'_'+str(idx_para)+'_'+str(arg_idx_essay_lvl))
                        ID_full.append('essay'+str(para['essay_id'])+'_'+str(arg_idx_essay_lvl))
                        # store essay and id essay for each argument 
                        essay_id_arg_lvl.append(idx_essay)
                        essay_text_arg_lvl.append(essay)
                    # store what done at para level for the essay level
                    rel_essay_level.extend(rel_para_level)
                    rel_type_essay_level.extend(rel_type_para_level)
            #end for idx_para, para in raw_data[raw_data['essay_id'] == idx_essay].iterrows():
            
            #add major claim to the essay segmentated
            # add the major claim in relation supported by the claims
            major_claim_text = arg_text_essay_level[arg_type_essay_level.index('Position')] 
            for idx_claim in list(compress(range(len(arg_type_essay_level)), [t == 'Claim' for t in arg_type_essay_level])):
                rel_essay_level[idx_claim] = major_claim_text
                rel_type_essay_level[idx_claim] = 'Support'

            
            #store-----------------------------------------------------------
            arg_text.extend(arg_text_essay_level)
            arg_text_extended_df.extend(arg_text_extended_essay_level)
            arg_rel.extend(rel_essay_level)
            arg_rel_type.extend(rel_type_essay_level)
            essay_text_mc.append(essay_mc)
        
        #end for idx_essay in raw_data['essay_id'].unique():
        essay_text = clean_string(essay_text)
        arg_text_extended_df=clean_string(arg_text_extended_df)
        
        essay_text_mc = clean_string(essay_text_mc)
        
        essay_text_extended = [remove_tags(essay_text_temp, ['AC'], back_slash_bool=False, replacement='') for essay_text_temp in essay_text]
        essay_text_extended = [remove_tags(essay_text_extended_temp, ['/AC'], back_slash_bool=False, replacement='<AC>') for essay_text_extended_temp in essay_text_extended]
        if len(arg_text) != len(arg_type): 
            raise ValueError('length of para_text and arg_type do not match')
        
        # 2. Create  data and df___________________________________________________
        data_temp = pd.DataFrame({'essay_id':essay_id,'essay_text': essay_text,'essay_text_extended':essay_text_extended,'essay_text_mc': essay_text_mc,'topic': topic})
        df_temp = pd.DataFrame({'ID_full':ID_full,'essay_id':essay_id_arg_lvl,'essay_text': clean_string(essay_text_arg_lvl),
                            'para_id': para_id, 'para_tag':para_tag, 
                            'arg_id':arg_id,'arg_text': clean_string(arg_text),'arg_text_extended': clean_string(arg_text_extended_df),'arg_type': arg_type,'arg_relation': arg_rel,'arg_rel_type': clean_string(arg_rel_type),})
        # build BIO
        data_temp = build_BIO(data_temp,df_temp)
        
        #3 create the validation set from the training set___________________________________________
        if kind_split=='train':
            data_val, data = train_test_split(data_temp, test_size=0.8, random_state=3948)
            df = df_temp[df_temp['essay_id'].isin(data['essay_id'])]
            df_val = df_temp[df_temp['essay_id'].isin(data_val['essay_id'])]
            print(' len val: ' + str(len(data_val)))
            #save
            data_val.to_csv('./DATA/proc/'+  name_dataset + '/'+'data_val.csv', index=False)
            df_val.to_csv('./DATA/proc/'+  name_dataset + '/'+'df_val.csv', index=False)
        
        #     data_val.to_csv('./DATA/proc/'+  name_dataset + '/'+'data_val_double'*double_labels_bool+'_single'*np.abs(1-double_labels_bool)+'.csv', index=False)
        #     df_val.to_csv('./DATA/proc/'+  name_dataset + '/'+'df_val_double'*double_labels_bool+'_single'*np.abs(1-double_labels_bool)+'.csv', index=False)
        # else:
        data = data_temp 
        df = df_temp
            
        # 4 save train / test data____________________________________
        print(' len '+kind_split + ' : '+str(len(data))) 
        from UTILS.util_data import vis_arg
        #vis_arg(df,0,2)
        data.to_csv('./DATA/proc/'+  name_dataset + '/'+'data_'+kind_split +'.csv', index=False)
        df.to_csv('./DATA/proc/'+  name_dataset + '/'+'df_'+kind_split +'.csv', index=False)
    
    #     data.to_csv('./DATA/proc/'+  name_dataset + '/'+'data_'+kind_split +'_double'*double_labels_bool+'_single'*np.abs(1-double_labels_bool)+'.csv', index=False)
    #     df.to_csv('./DATA/proc/'+  name_dataset + '/'+'df_'+kind_split +'_double'*double_labels_bool+'_single'*np.abs(1-double_labels_bool)+'.csv', index=False)
    # # end for kind_split, raw_data in zip(['train','test'],[data_raw_train, data_raw_test]):
                                    
def preproc_data(name_dataset,cor_bool):
    if name_dataset == 'fb':
        fb(name_dataset, cor_bool)
    elif name_dataset == 'sq':
        sq(name_dataset, cor_bool)
  
    elif name_dataset == 'old aaec':
        old_aaec(name_dataset, cor_bool)
    elif name_dataset == 'aaec':

        aaec(name_dataset, cor_bool)
    else:
        raise ValueError('name_dataset not recognized')    
    # end if name_dataset == 'fb':
        
    print(name_dataset +' processed') 