from UTILS.util_inference import *
from copy import deepcopy
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import re
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
from UTILS.util_proc_text import clean_string, smart_tokenize

pd.options.mode.chained_assignment = None


def build_BIO(data: pd.DataFrame, df: pd.DataFrame) -> pd.DataFrame:
    """
    Generate BIO tags for arguments in each essay.
    
    Parameters:
    - data: DataFrame with at least 'essay_id' column (used to store final BIO).
    - df: DataFrame containing 'essay_id' and 'arg_text' columns.
    
    Returns:
    - data DataFrame with a new 'BIO' column containing BIO tags per essay.
    """
    bio_dict = {}

    for essay_id, group in df.groupby('essay_id'):
        bio_tags = []

        for arg_text in group['arg_text'].fillna('').astype(str):
            arg_text = clean_string(arg_text.strip(), allow_unicode_accents=True, rm_ponctuation_bool =True,to_lower=True, normalize_ellipsis=True)
            if arg_text:
                tokens = smart_tokenize(arg_text)
                if tokens:
                    bio_tags.append('B' + tokens[0])
                    bio_tags.extend(['I' + token for token in tokens[1:]])

        bio_dict[essay_id] = bio_tags

    # Assign BIO tags back to the original data
    data = data.copy()
    data['BIO'] = data['essay_id'].map(bio_dict).fillna('').tolist()
    
    if 'arg_text_extended' in df.columns:
        bio_dict = {}

        for essay_id, group in df.groupby('essay_id'):
            bio_tags = []

            for arg_text in group['arg_text_extended'].fillna('').astype(str):
                arg_text = clean_string(arg_text.strip(), allow_unicode_accents=True, rm_ponctuation_bool =True,to_lower=True, normalize_ellipsis=True)
                if arg_text:
                    tokens = smart_tokenize(arg_text)
                    if tokens:
                        bio_tags.append('B' + tokens[0])
                        bio_tags.extend(['I' + token for token in tokens[1:]])

            bio_dict[essay_id] = bio_tags

        # Assign BIO tags back to the original data
        data = data.copy()
        data['BIO_extended'] = data['essay_id'].map(bio_dict).fillna('').tolist()
        #################################
        bio_dict = {}
        df=df[~df['para_tag'].isin(['intro', 'conclusion'])].reset_index(drop=True)
        for essay_id, group in df.groupby('essay_id'):
            bio_tags = []

            for arg_text in group['arg_text_extended'].fillna('').astype(str):
                arg_text = clean_string(arg_text.strip(), allow_unicode_accents=True, rm_ponctuation_bool =True,to_lower=True, normalize_ellipsis=True)
                if arg_text:
                    tokens = smart_tokenize(arg_text)
                    if tokens:
                        bio_tags.append('B' + tokens[0])
                        bio_tags.extend(['I' + token for token in tokens[1:]])

            bio_dict[essay_id] = bio_tags

        # Assign BIO tags back to the original data
        data = data.copy()
        data['BIO_extended_para'] = data['essay_id'].map(bio_dict).fillna('').tolist()


    print("BIO rebuilt")
    
    return data
    
def split_dataset(path):
    ###########################complete dataset and split############################################################
    # I. ADD PROMPT ID: add the id of prompt of the essay to the dataset
    # II. COMPLETE DATASET WITH SUBMISSION RESULTS
    # III. SPLIT DATASET INTO TRAIN, VALIDATION AND TEST according to the id files and save them
    
    ################################################################################################
    def get_slice(name, dataframe):
        ##############filter a DataFrame based on a list of arg_id ###########################################
        # get_slice('train', df)
        #keep only the rows where the arg_id matches one of the IDs in id_list
        ################################################################################################
        
        #load the relevant dataset and extract into a array the id 
        id_list = pd.read_csv(name + '_ids.csv', encoding='utf-8')['arg_id'].to_numpy()
        #print(id_list)
        #keep only the rows where the arg_id matches one of the IDs in id_list
        dataframe = dataframe[dataframe['arg_id'].isin(id_list)]
        #save filtered dataset
        dataframe.to_csv(name + '_split.csv', encoding='utf-8', index=False)

    #load train.cvs datset from FB dataset of kaggle
    df = pd.read_csv(path+'train.csv', encoding='utf-8')
    
    # I. ADD PROMPT ID: add the id of prompt of the essay to the dataset
    prompts = pd.read_csv(path+'clusters_effectivness.csv', encoding='utf-8')# load prompt
    df['prompt'] = df['essay_id'].map(prompts.set_index('essay_id')['cluster'])# add promp id to the dataset by matching the idx btw prompts dataset and df
    
    # II. COMPLETE DATASET WITH SUBMISSION RESULTScomplete the column with result of effectiveness of each eassay in order to have the full dataset wiht results
    # load the submission file
    submission = pd.read_csv(path+'sample_submission.csv', encoding='utf-8')
    target_list = submission.columns[1:].tolist()     # seleect the column with results_
    for col in target_list:
        df[col] = np.where(df['arg_eff'] == col, 1, 0)

    #III. SPLIT DATASET INTO TRAIN, VALIDATION AND TEST according to the id files and save them ###########################################
    get_slice(path+'train', df)
    get_slice(path+'validation', df)
    get_slice(path+'test', df)
    
    # test if the same as test_ids 
    s1 =pd.read_csv(path+'test_ids.csv')
    s2 =pd.read_csv(path+'test_split.csv')
    
    # Check if they contain the same elements
    same_elements = s1['arg_id'].isin(s2['arg_id']).all() and s2['arg_id'].isin(s1['arg_id']).all()
    print("The Series contain the same elements:", same_elements)
        
    print('Data splited done')

def preprocess(df,cor_bool):
    #df = df.head(10)
    # Initialize the corrected dataframes
    df_cor, data_cor = None, None
    
    #1. build arg_id and index for df _______________________________________________________________
    for essay_id in df['essay_id'].unique():
        # Generate a sequential list of argument IDs
        num_args = (df['essay_id'] == essay_id).sum()
        arg_list = list(range(num_args))
        df.loc[df['essay_id'] == essay_id, 'arg_id'] = arg_list
        
    df['index'] = df['essay_id'].astype(str) + '_' + df['arg_id'].astype(str)
    
    #df = df.drop(['Ineffective',  'Adequate', 'Effective'],axis= 1)
    # 2.  build corrected df_______________________________________________________________________________________________
    if cor_bool:
        df_cor = deepcopy(df)
        import language_tool_python
        tool = language_tool_python.LanguageTool('en-US')

        for idx, arg in enumerate(df['arg_text']):
            if idx%100==0:
                print(idx)
            matches = tool.check(arg)
                
            # 5. If you want an auto-corrected text (best-effort):
            corrected_text = language_tool_python.utils.correct(arg, matches)
            #remove \n
            corrected_text = corrected_text.replace('\n', ' ').strip()
            df_cor.loc[df_cor['arg_text']==arg,'arg_text'] = corrected_text
            #print("Original text:  ", arg)
            #print("Corrected text: ", corrected_text)

                
    print('Corrected version created')
        
    # 3. buid data and data corrected: concatenation of all the arguments to create the essay and build BIO_______________________________________________________________________________________________
    #for data_____________________
    essay_id_list =  []
    essay_text_list = []
    for essay_id in df['essay_id'].unique(): # loop over all files in the folder    
        essay_text = ''
        essay_id_list.append(essay_id)
        for segment in df.loc[df['essay_id'] == essay_id, 'arg_text']:
            essay_text += segment
        essay_text_list.append(essay_text)  
    data = pd.DataFrame({'essay_id': essay_id_list, 'essay_text': essay_text_list})
    #build BIO
    data = build_BIO(data,df)
    
    if cor_bool:
        # for data_cor_____________________
        essay_id_list =  []
        essay_text_list = []
        for essay_id in df_cor['essay_id'].unique(): # loop over all files in the folder    
            essay_text = ''
            essay_id_list.append(essay_id)
            for segment in df_cor.loc[df_cor['essay_id'] == essay_id, 'arg_text']:
                essay_text += segment
            essay_text_list.append(essay_text)  
        data_cor = pd.DataFrame({'essay_id': essay_id_list, 'essay_text': essay_text_list})
        #build BIO
        data_cor = build_BIO(data_cor,df_cor)
        
    #rebuild text_split for df
    # text_split_list = []
    # for essay_id in df['essay_id'].unique():
    #     #grab text split in data
    #     text_split = data.loc[data['essay_id']==essay_id,'text_split'].values[0]
    #     text_split_list.extend([text_split]*len(df[df['essay_id']==essay_id]))
    # df['text_split'] = text_split_list
    
    return df, data, df_cor, data_cor
def data_analysis(data,df,name_dataset):
    # ana the difference of words between the essay and the segment
    # sanity check 
    if name_dataset =='aaec':
        ana_aaec(data,df)
        #vis_arg( df,essay_id, para_id)
def ana_aaec(data,df):
    # grab the 2 texts to compare
    text_partial = []
    text_full = []
    for essay_id in df['essay_id'].unique():
        segments = df.loc[df['essay_id'] == essay_id,'arg_text']
        essay_segmented =''
        
        # build the essay with the segmentation 
        for idx, segm in enumerate(segments):
            essay_segmented += segm 
        text_partial.append(essay_segmented)
    
        text_full.append(data.loc[data['essay_id'] == essay_id,'essay_text'].item())
    

    missing_counts = []
    missing_words_list = []
    missing_pourcentage = []

    for i in range(len(text_full)):
        
        words_full = smart_tokenize(text_full[i])
        words_partial = smart_tokenize(text_partial[i])
        
        # Option 1: Set difference
        set_full = set(words_full)
        set_partial = set(words_partial)
        missing_words = set_full.difference(set_partial)
        
        missing_words_list.append(list(missing_words))
        missing_counts.append(len(missing_words))
        missing_pourcentage = len(missing_words)/len(set_full)
    df_analysis = pd.DataFrame({
        'text_full': text_full,
        'text_partial': text_partial,
        'missing_words': missing_words_list,
        'missing_count': missing_counts,
        'missing_pourcentage': missing_pourcentage
    })

    # Plot distribution
    plt.figure(figsize=(6,4))
    sns.histplot(df_analysis['missing_count'], bins=range(0, max(missing_counts)+2), kde=False)
    plt.title("Distribution of Missing Words per Text")
    plt.xlabel("Number of Missing Words")
    plt.ylabel("Frequency")
    plt.show()

    # Average missing
    avg_missing = df_analysis['missing_count'].mean()
    print(f"Average number of missing words: {avg_missing:.2f}")

    # Which words are missing the most?
    all_missing_words = []
    for missing_list in missing_words_list:
        all_missing_words.extend(missing_list)

    missing_word_counter = Counter(all_missing_words)
    df_missing_summary = pd.DataFrame(
        missing_word_counter.most_common(),
        columns=['word', 'frequency_missing']
    )

    print("Words missing the most:")
    print(df_missing_summary)

    
    # # Analyze the distribution of the number of tokens in each essa
    # plot tree structure of the argument 
    if False:
        for essay_id in df['essay_id'][:]:
            vis_arg(df,essay_id,essay_id)


    #plot the distribution of the argument types across the paragraphs    
    if False:
        import seaborn as sns
        import matplotlib.pyplot as plt
        data = {
        "Position": Position_count_list,
        "ClaimFor": claimfor_count_list,
        "ClaimAgainst": claimagainst_count_list,
        "Premise": premise_count_list,}
        # Creating a DataFrame from the count lists
        df_counts = pd.DataFrame(data)

        # Melting the DataFrame for Seaborn compatibility
        df_melted = df_counts.melt(var_name="Argument Type", value_name="Count")

        # Creating the violin plot
        plt.figure(figsize=(10, 6))
        sns.violinplot(x="Argument Type", y="Count", data=df_melted, palette="Set2", inner="quartile")
        plt.title("Distribution of Argument Types Across Para", fontsize=16)
        plt.xlabel("Argument Type", fontsize=12)
        plt.ylabel("Count", fontsize=12)
        plt.xticks(fontsize=10)
        plt.yticks(fontsize=10)
        plt.grid(axis="y", linestyle="--", alpha=0.7)
        plt.tight_layout()

        # Show the plot
        plt.show()


    # # Display the first few rows of the data to understand its structure
    # data.head()
    # data.dtypes
    # # Check for missing values in the dataset
    # missing_values = data.isnull().sum()

    # # Analyze the distribution of arg_BIO tags
    # #arg_tags = data['arg_BIO'].apply(lambda x: eval(x)).explode().value_counts()

    # # Analyze the distribution of effectiveness_BIO tags
    # #effectiveness_tags = data['effectiveness_BIO'].apply(lambda x: eval(x)).explode().value_counts()

    # # Prepare results for display
    # #missing_values, arg_tags, effectiveness_tags, text_length.describe()

    # #nb_token =len(data.text_split.explode().unique())

    # # Compute the number of elements in each cell of the 'text_split' column
    # data['text_split_length'] = data['text_split'].apply(lambda x: len(x))

    # # Plot the distribution of the number of elements in 'text_split'
    # import matplotlib.pyplot as plt
    # print(sum(data['text_split_length']>1024))
    
    # plt.figure(figsize=(10, 6))
    # plt.hist(data['text_split_length'], bins=50)
    # plt.title('Number token in each essay test dataset')
    # plt.xlabel('Number of token')
    # plt.ylabel('Frequency')
    # plt.show()
    
    # """data
    # # Plot distribution of arg_BIO tags
    # plt.figure(figsize=(10, 6))
    # arg_tags.plot(kind='bar', color='skyblue')
    # plt.title('Distribution of arg Tags')
    # plt.xlabel('arg Tags')
    # plt.ylabel('Frequency')
    # plt.xticks(rotation=45, ha="right")
    # plt.tight_layout()
    # plt.show()

    # # Plot distribution of effectiveness_BIO tags
    # plt.figure(figsize=(10, 6))
    # effectiveness_tags.plot(kind='bar', color='lightgreen')
    # plt.title('Distribution of Effectiveness Tags')
    # plt.xlabel('Effectiveness Tags')
    # plt.ylabel('Frequency')
    # plt.xticks(rotation=45, ha="right")
    # plt.tight_layout()
    # plt.show()

    # # Plot distribution of text lengths
    # plt.figure(figsize=(8, 6))
    # plt.hist(text_length, bins=20, color='lightcoral', edgecolor='black')
    # plt.title('Distribution of Text Lengths (Number of Tokens)')
    # plt.xlabel('Number of Tokens')
    # plt.ylabel('Frequency')
    # plt.tight_layout()
    # plt.show()
    # """
    
def vis_arg( df,essay_id, para_id):
    """
    Visualize an argument structure as a tree using NetworkX.
    
    Parameters:
    -----------
    nodes    : list
        A list of node IDs (e.g., strings).
    edges    : list of tuples (node1, node2, relation)
        - node1: source node
        - node2: target node
        - relation: either 'attack' or 'defense'
    claim    : str
        The single claim node (root of the tree).
    premises : list
        A list of premise nodes (leaves of the tree).
    """
    import networkx as nx
    try:
        from networkx.drawing.nx_agraph import graphviz_layout
        LAYOUT_AVAILABLE = True
    except ImportError:
        LAYOUT_AVAILABLE = False
    import textwrap
    premises =[]
    edges =[]
    claim =[]
    nodes = []
    selec_para = df.loc[(df['essay_id'] == essay_id) & (df['para_id']== para_id)]
    for idx, node in selec_para.iterrows():
        print(idx)
        node_text = "\n".join(textwrap.wrap(node['arg_text'], width=30))
        nodes.append(node_text)
        if 'Claim' in node['arg_type']:# make it flexible to several claim
            claim.append(node_text)
        else:   
            premises.append(node_text)
            selec_row = selec_para.loc[selec_para['arg_id'] == node['arg_relation']]
            source = "\n".join(textwrap.wrap(selec_row['arg_text'].values[0], width=30))
            edges.append((source, node_text, node['arg_relation_type']))
    fig = plt.figure(figsize=(12, 8))
    # Create a directed graph
    G = nx.DiGraph()
    # Add each node with attributes to distinguish claim vs. premise
    for node in nodes:
        if node in claim:
            # Mark the claim node in a special color (e.g., 'skyblue')
            G.add_node(node, color='white', style='filled', shape='box')
        elif node in premises:
            # Mark premise nodes in another color (e.g., 'lightgreen')
            G.add_node(node, color='white', style='filled', shape='box')
        else:
            # Optional: handle intermediate or other types of nodes
            G.add_node(node, color='white', style='filled', shape='box')

    # Add edges with attributes for color/style depending on 'attack' or 'defense'
    for (src, tgt, relation) in edges:
        if relation == 'Attack':
            # Attack edges in red/dashed
            G.add_edge(src, tgt, color='red', style='dashed')
        elif relation == 'Support':
            # Defense edges in green/solid
            G.add_edge(src, tgt, color='green', style='solid')
        else:
            # Fallback for unknown relation
            G.add_edge(src, tgt, color='black', style='solid')

    # Choose a layout
    try:
        # Use graphviz_layout if available
        pos = nx.nx_agraph.graphviz_layout(G, prog='dot')  # 'dot' gives a nice hierarchy
        from networkx.drawing.nx_pylab import rescale_layout
        pos = nx.spring_layout(G, k=0.1)  # Generate initial layout
        pos = rescale_layout(pos, scale=0.5)  # Scale positions to 80% of their original spread

    except:
        # Otherwise, fall back to a spring layout (less "tree-like" but works)
        #pos = nx.spring_layout(G)
        print('er')

    # Prepare node/edge attributes for drawing
    node_colors = [G.nodes[n].get('color', 'white') for n in G.nodes()]
    edge_colors = [G[u][v]['color'] for u, v in G.edges()]
    edge_styles = [G[u][v]['style'] for u, v in G.edges()]

    # Set label font colors based on node type
    label_colors = {}
    for node in G.nodes():
        if node in claim:
            label_colors[node] = 'blue'  # Font color for claims
        elif node in premises:
            label_colors[node] = 'green'  # Font color for premises
        else:
            label_colors[node] = 'black'  # Default font color

    labels = {n: n for n in G.nodes()}  # Node labels

    node_sizes = []
    for n in G.nodes():
        text_length = len(n)
        # Example formula: base size plus 20 * length
        size_for_this_node = 500 + 60 * text_length
        node_sizes.append(size_for_this_node)

    # Draw nodes
    nx.draw_networkx_nodes(
        G, pos, node_color=node_colors, node_size=node_sizes, edgecolors='white'
    )

    # Draw labels with font color based on node type
    for node, label in labels.items():
        nx.draw_networkx_labels(
            G,
            pos,
            labels={node: label},
            font_size=10,
            font_color=label_colors[node]
        )

    # Draw edges with style
    for (edge, color, style) in zip(G.edges(), edge_colors, edge_styles):
        nx.draw_networkx_edges(
            G,
            pos,
            edgelist=[edge],
            edge_color=color,
            style=style,
            arrows=True,
            arrowsize=10
        )

    plt.title("Essay: " + str(essay_id) + " Paragraph: " + str(para_id))
    # Remove axis for a cleaner look
    plt.axis('off')
    plt.tight_layout()
    plt.show()
    fig.savefig('./DATA/visualisation/'+str(essay_id) +'.png')

def ana_sq(data,title,idx_repetition=0,log =None, args=None,spe_path=None,name_fig=None, df_stat =None):
    if args != None:
        #initialisation some columns of data: 
        data['nb_useful_llama'] = None
        data['nb_unhelpful_llama'] = None
        data['nb_invalid_llama'] = None
        data['nb_useful_sch'] = None
        data['nb_unhelpful_sch'] = None
        data['nb_invalid_sch'] = None
        data['nb_llama'] = None
        data['nb_sch'] = None
        data['nb_useful'] = None
        data['nb_unhelpful'] = None
        data['nb_invalid'] = None
        data['nb_no_able'] = None
        data_bad_perf = pd.DataFrame(columns = ['essay_id','nb_useful','nb_unhelpful','nb_invalid','nb_not_able_to_evaluate','essay_text','sq'])

    # Ini temp var
    nb_useful_llama, nb_unhelpful_llama, nb_invalid_llama = [], [], []
    nb_useful_sch, nb_unhelpful_sch, nb_invalid_sch, nb_no_able = [], [], [], []

    for essay_id in data['essay_id']:
        sq = data.loc[data['essay_id'] == essay_id, 'sq'].values[0]
        
        # Initialize counters for Llama and Schema intersections
        useful_llama_count, unhelpful_llama_count, invalid_llama_count = 0, 0, 0
        useful_sch_count, unhelpful_sch_count, invalid_sch_count, no_able_count = 0, 0, 0, 0
        
        # Count questions for both Llama and Schema with specific labels
        for question in ast.literal_eval(sq):
            #print(question)
            #is_llama = 'llama' in str(question['id'])
            try:
                is_llama = 'llm' in str(question['kind'])
            except:
                if "G" in args.agent.task_id:
                    is_llama = True
                else:
                    is_llama = False
            if is_llama:
                if question['label'] == 'Useful':
                    useful_llama_count += 1
                elif question['label'] == 'Unhelpful':
                    unhelpful_llama_count += 1
                elif question['label'] == 'Invalid':
                    invalid_llama_count += 1
            else:  # Schema questions
                if question['label'] == 'Useful':
                    useful_sch_count += 1
                elif question['label'] == 'Unhelpful':
                    unhelpful_sch_count += 1
                elif question['label'] == 'Invalid':
                    invalid_sch_count += 1
                elif question['label'] == 'not_able_to_evaluate':
                    no_able_count += 1
                    
        #for question in ast.literal_eval(sq):
        if args != None and (invalid_sch_count>1 or no_able_count>1):
            data_bad_perf.loc[len(data_bad_perf)] = [essay_id, useful_sch_count, unhelpful_sch_count, invalid_sch_count,
                                                   no_able_count,data.loc[data['essay_id'] == essay_id, 'essay_text'].values[0], sq]
            
        # Append results to lists
        nb_useful_llama.append(useful_llama_count)
        nb_unhelpful_llama.append(unhelpful_llama_count)
        nb_invalid_llama.append(invalid_llama_count)
        nb_useful_sch.append(useful_sch_count)
        nb_unhelpful_sch.append(unhelpful_sch_count)
        nb_invalid_sch.append(invalid_sch_count)
        #nb_llama.append(llama_count)
        #nb_sch.append(sch_count)
        nb_no_able.append(no_able_count)
        
    data['nb_useful_llama'] = nb_useful_llama #mean number of question useful and llama over the 3 oens
    data['nb_unhelpful_llama'] = nb_unhelpful_llama
    data['nb_invalid_llama'] = nb_invalid_llama
    data['nb_useful_sch'] = nb_useful_sch
    data['nb_unhelpful_sch'] = nb_unhelpful_sch
    data['nb_invalid_sch'] = nb_invalid_sch
    #data['nb_llama'] = nb_llama
    #data['nb_sch'] = nb_sch
    data['nb_useful'] = np.add(data['nb_useful_llama'],data['nb_useful_sch'])
    data['nb_unhelpful'] = np.add(data['nb_unhelpful_llama'],data['nb_unhelpful_sch'])
    data['nb_invalid'] = np.add(data['nb_invalid_llama'],data['nb_invalid_sch'])
    data['nb_no_able'] = nb_no_able

    if args != None:
        df_stat['useful_1']= np.sum(i for i in data['nb_useful'] if i == 1)
        df_stat['useful_2']= np.sum(i for i in data['nb_useful'] if i == 2)
        df_stat['useful_3']= np.sum(i for i in data['nb_useful'] if i == 3)
        df_stat['unhelpful_1']= np.sum(i for i in data['nb_unhelpful'] if i == 1)
        df_stat['unhelpful_2']= np.sum(i for i in data['nb_unhelpful'] if i == 2)
        df_stat['unhelpful_3']= np.sum(i for i in data['nb_unhelpful'] if i == 3)
        df_stat['invalid_1']= np.sum(i for i in data['nb_invalid'] if i == 1)
        df_stat['invalid_2']= np.sum(i for i in data['nb_invalid'] if i == 2)
        df_stat['invalid_3']= np.sum(i for i in data['nb_invalid'] if i == 3)
        df_stat['no_able_1']= np.sum(i for i in data['nb_no_able'] if i == 1)
        df_stat['no_able_2']= np.sum(i for i in data['nb_no_able'] if i == 2)
        df_stat['no_able_3']= np.sum(i for i in data['nb_no_able'] if i == 3)
        df_stat['kind_sch_1']= np.sum(i for i in data['kind_choice'] if i == 1)
        df_stat['kind_sch_2']= np.sum(i for i in data['kind_choice'] if i == 2)
        df_stat['kind_sch_3']= np.sum(i for i in data['kind_choice'] if i == 3)

        help_save(log,args,data,'SQ_data_ana_'+str(idx_repetition), kind='data', paper_bool = False)
        help_save(log,args,df_stat,'SQ_stat', kind='data', paper_bool = False)
    print('Done processing and save data.')
    
    if args != None:
        help_save(log,args,data_bad_perf,'data_bad_perf_'+str(idx_repetition), kind='data', paper_bool = False)
    #################################################################################################################################
    # Function to calculate bin edges
    def calculate_bin_edges(data_lists):
        max_value = max([max(lst) for lst in data_lists if lst])  # Handle empty lists
        n_bins = int(np.ceil(np.log2(len(data_lists[0]))) + 1)
        return np.linspace(0, max_value, n_bins + 1)

    # Calculate bin edges for all datasets
    all_data = [nb_useful_llama, nb_unhelpful_llama, nb_invalid_llama,
                nb_useful_sch, nb_unhelpful_sch, nb_invalid_sch]
    bin_edges = calculate_bin_edges(all_data)

    # Create figure and subplots
    fig, axs = plt.subplots(2, 5, figsize=(12, 8), sharex=False)
    ax1, ax2, ax3, ax4, ax9,ax5, ax6, ax7, ax8, ax10 = axs[0, 0], axs[0, 1], axs[0, 2], axs[0, 3],axs[0, 4], axs[1, 0], axs[1, 1], axs[1, 2], axs[1, 3],axs[1, 4]

    # # Generate xtick labels from bin_edges (rounded for readability)
    if spe_path is not False:
        xticks = bin_edges
        xticklabels = [int(round(x)) for x in bin_edges]
    #xticks = [(bin_edges[:-1] + bin_edges[1:]) / 2  # Midpoints: [0.5, 1.5, 2.5, 3.5]
    elif spe_path == False:
        bin_edges = [-0.5, 0.5, 1.5, 2.5, 3.5]
        xticks = [0, 1, 2, 3]# (np.array(bin_edges[:-1]) + np.array(bin_edges[1:])) / 2  # Midpoints
        xticklabels = [0, 1, 2, 3]

    # Subplot 1: Combined Llama and Schema Questions (Counts)
    ax9.hist([ 3-data['kind_choice'],data['kind_choice'],],
            bins=bin_edges, stacked=True,
            color=['purple', 'blue'], alpha=0.7, label=['ll', 'sch'])

    ax9.set_ylabel('freq', fontsize=12)
    ax9.set_xlabel('# quest per interven', fontsize=12)
    ax9.legend()
    ax9.grid(True, alpha=0.3)
    
    # Subplot 1: Combined Llama and Schema Questions (Counts)
    ax1.hist([np.add(nb_useful_llama, nb_unhelpful_llama) + nb_invalid_llama, 
            np.add(nb_useful_sch, nb_unhelpful_sch) + nb_invalid_sch], 
            bins=bin_edges, stacked=True,
            color=['purple', 'blue'], alpha=0.7, label=['ll', 'sch'])

    ax1.set_ylabel('freq', fontsize=12)
    ax1.set_xlabel('# quest per interven', fontsize=12)
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    # Center labels
    ax1.set_xticks(xticks)
    ax1.set_xticklabels(xticklabels, fontsize=8)

    # Subplot 2: Quality of the questions (Counts)
    ax2.hist([np.add(nb_useful_llama,nb_useful_sch), np.add(nb_unhelpful_llama,nb_unhelpful_sch), np.add(nb_invalid_llama,nb_invalid_sch)], 
            bins=bin_edges, stacked=True,
            color=['green', 'orange','grey'], alpha=0.7, label=['Useful', 'Unhelpful', 'Invalid'])
    ax2.set_ylabel('freq', fontsize=12)
    ax2.set_xlabel('# quest per interven', fontsize=12)
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    ax2.set_xticks(xticks)
    ax2.set_xticklabels(xticklabels, fontsize=8)

    # Subplot 3: Quality of the Llama Questions (Counts)
    ax3.hist([nb_useful_llama, nb_unhelpful_llama, nb_invalid_llama], 
            bins=bin_edges, stacked=True, 
            color=['green', 'orange', 'grey'], 
            alpha=0.7, 
            label=['Useful', 'Unhelpful', 'Invalid'])
    ax3.set_ylabel('freq', fontsize=12)
    ax3.set_xlabel('# LLM quest per interven', fontsize=12)
    ax3.legend()
    ax3.grid(True, alpha=0.3)
    ax3.set_xticks(xticks)
    ax3.set_xticklabels(xticklabels, fontsize=8)

    # Subplot 4: Quality of Schema Questions (Counts)
    ax4.hist([nb_useful_sch, nb_unhelpful_sch, nb_invalid_sch], 
            bins=bin_edges, stacked=True, 
            color=['green', 'orange', 'grey'], 
            alpha=0.7, 
            label=['Useful', 'Unhelpful', 'Invalid'])
    ax4.set_ylabel('Frequency', fontsize=12)
    ax4.set_xlabel('# sch quest per interven', fontsize=12)
    ax4.legend()
    ax4.grid(True, alpha=0.3)
    ax4.set_xticks(xticks)
    ax4.set_xticklabels(xticklabels, fontsize=8)

    # Function to compute histogram and normalize to 100% per bin
    def plot_normalized_hist(ax, data_list, bins, colors, labels, show_legend=False):
        # Compute histogram for each dataset
        hists = [np.histogram(d, bins=bins)[0] for d in data_list]
        # Convert to array and handle zero totals
        hists = np.array(hists, dtype=float)
        totals = np.sum(hists, axis=0)
        # Avoid division by zero
        with np.errstate(divide='ignore', invalid='ignore'):
            proportions = hists / totals[:, np.newaxis].T
            proportions[:, totals == 0] = 0  # Set proportions to 0 where total is 0
        # Plot stacked bars manually
        bottom = np.zeros_like(hists[0], dtype=float)
        for i, (hist, color, label) in enumerate(zip(proportions, colors, labels)):
            ax.bar(bins[:-1], hist, width=np.diff(bins), bottom=bottom, color=color, alpha=0.7, label=label, align='edge')
            bottom += hist
        ax.set_ylim(0, 1)
        ax.set_ylabel('Proportion', fontsize=12)
        if show_legend:
            ax.legend()
        ax.grid(True, alpha=0.3)
        ax.set_xticks(xticks)
        ax.set_xticklabels(xticklabels, fontsize=8)

    # Subplot 5: Normalized Proportions - Combined Llama and Schema
    data_10 = [ 3-data['kind_choice'],data['kind_choice'],]
    plot_normalized_hist(ax10, data_10, bin_edges, ['purple', 'blue'], ['ll', 'sch'])
    ax10.set_xlabel('# quest per interven', fontsize=12)

    # Subplot 5: Normalized Proportions - Combined Llama and Schema
    data_5 = [np.array(nb_useful_llama) + nb_unhelpful_llama + nb_invalid_llama, 
            np.array(nb_useful_sch) + nb_unhelpful_sch + nb_invalid_sch]
    plot_normalized_hist(ax5, data_5, bin_edges, ['purple', 'blue'], ['ll', 'sch'])
    ax5.set_xlabel('# quest per interven', fontsize=12)

    # Subplot 6: Normalized Proportions - Quality of all questions
    data_6 = [np.array(nb_useful_llama) + nb_useful_sch, 
            np.array(nb_unhelpful_llama) + nb_unhelpful_sch, 
            np.array(nb_invalid_llama) + nb_invalid_sch]
    plot_normalized_hist(ax6, data_6, bin_edges, ['green', 'orange', 'grey'], ['Useful', 'Unhelpful', 'Invalid'])
    ax6.set_xlabel('# quest per interven', fontsize=12)

    # Subplot 7: Normalized Proportions - Llama Questions
    data_7 = [nb_useful_llama, nb_unhelpful_llama, nb_invalid_llama]
    plot_normalized_hist(ax7, data_7, bin_edges, ['green', 'orange', 'grey'], ['Useful', 'Unhelpful', 'Invalid'])
    ax7.set_xlabel('# LLM quest per interven', fontsize=12)

    # Subplot 8: Normalized Proportions - Schema Questions
    data_8 = [nb_useful_sch, nb_unhelpful_sch, nb_invalid_sch]
    plot_normalized_hist(ax8, data_8, bin_edges, ['green', 'orange', 'grey'], ['Useful', 'Unhelpful', 'Invalid'])
    ax8.set_xlabel('# sch quest per interven', fontsize=12)


    fig.suptitle(title, fontsize=16, fontweight='bold', color='darkblue')
    plt.tight_layout()
    plt.show(block =False)
    help_save(log=log, args=args,to_save= fig,name_to_save=name_fig, kind='fig', spe_path = spe_path)
    plt.close()
    
def sq_ana(data):
    # 1. sch distribution_____
    nb_sch =[]
    for idx, essay_id in enumerate(data['essay_id'].unique()):
        nb_sch.append(len(data[data['essay_id']==essay_id]['schemes'].values[0]))
    nb_sch.count(1) #116 / 186

    # Sample data (replace with actual nb_sch list if available)
    # Set up the plot with scientific paper style
    # plt.style.use('seaborn-v0_8-whitegrid')
    #     'font.size': 12,
    #     'font.family': 'serif',
    #     'axes.labelsize': 14,
    #     'axes.titlesize': 16,
    #     'xtick.labelsize': 12,
    #     'ytick.labelsize': 12,
    #     'legend.fontsize': 12,
    #     'figure.titlesize': 18,
    #     'axes.linewidth': 0.8,
    #     'pdf.fonttype': 42,
    #     'ps.fonttype': 42
    # })

    # Create figure
    sns.set(style="whitegrid", context="paper", font_scale=1.5)
    plt.rcParams.update({    'axes.facecolor': '#f5f5f5','figure.facecolor': 'white', 'xtick.labelsize': 25,
            'ytick.labelsize': 25,'font.family':'times new roman',})
    fig, ax = plt.subplots(figsize=(8, 6))

    # Calculate histogram
    counts, bins, _ = ax.hist(nb_sch, bins=[0.5, 1.5, 2.5, 3.5, 4.5, 5.5,6.5], 
                            density=True, alpha=0.7, color='#2ca02c',edgecolor='white', linewidth=1.5, )

    # # Add KDE
    # kde = gaussian_kde(nb_sch)
    # x_range = np.linspace(0.5, 6.5, 200)
    # ax.plot(x_range, kde(x_range), 'r-', lw=2, label='KDE')

    # Customize plot
    ax.set_xlabel('Number of schemes per intervention', fontsize=25,weight = 'bold')
    ax.set_ylabel('Frequency', fontsize=25,weight = 'bold')
    ax.set_xticks([1, 2, 3, 4, 5,6])
    ax.set_xlim(0.5, 6.5)
    # Adjust layout to prevent label cutoff
    plt.tight_layout()

    # Save to PDF
    plt.savefig('sch_distribution.pdf')
    
    # 2. label distribution________________________________
    len_anno = [ ] 
    num_useful = 0
    num_unhelpful = 0
    num_invalid = 0
        
    for idx, essay in data.iterrows(): # for each intervention
        essay_id = essay['essay_id']
        len_anno.append(len(list(essay["sq"])))
        for line in essay["sq"]:
            if line['label'] == 'Useful':
                num_useful += 1
            elif line['label'] == 'Unhelpful':
                num_unhelpful += 1
            elif line['label'] == 'Invalid':
                num_invalid += 1
            else:
                raise ValueError('Label not recognized')
        dist_label = [num_useful/np.sum(len_anno), num_unhelpful/np.sum(len_anno), num_invalid/np.sum(len_anno)]
        

    sns.set(style="whitegrid", context="paper", font_scale=1.5)
    plt.rcParams.update({    'axes.facecolor': '#f5f5f5','figure.facecolor': 'white', 'xtick.labelsize': 25,
            'ytick.labelsize': 25,'font.family':'times new roman',})
    fig, ax = plt.subplots(figsize=(8, 6))

    # Calculate histogram
    counts, bins, _ = ax.bar([0,1,2],dist_label,
                            alpha=0.7, color='rebeccapurple',edgecolor='white', linewidth=1.5, )

    # # Add KDE
    # kde = gaussian_kde(nb_sch)
    # x_range = np.linspace(0.5, 6.5, 200)
    # ax.plot(x_range, kde(x_range), 'r-', lw=2, label='KDE')

    # Customize plot
    ax.set_xlabel('Labels', fontsize=23,weight = 'bold')
    ax.set_ylabel('Frequency', fontsize=25,weight = 'bold')
    ax.set_xticks([0, 1, 2])
    ax.set_xticklabels(['Useful', 'Unhelpful', 'Invalid'])

    # ax.set_xlim(0.5, 6.5)
    
    # Adjust layout to prevent label cutoff
    plt.tight_layout()

    # Save to PDF
    plt.savefig('label_distribution.pdf')
    
    # 3. annotation distribution____________________________________________
    sns.set(style="whitegrid", context="paper", font_scale=1.5)
    plt.rcParams.update({    'axes.facecolor': '#f5f5f5','figure.facecolor': 'white', 'xtick.labelsize': 25,
            'ytick.labelsize': 25,'font.family':'times new roman',})
    fig, ax = plt.subplots(figsize=(8, 6))

    # Calculate histogram
    counts, bins, _ = ax.hist(len_anno,
                            density=True, alpha=0.7, color='darkblue',edgecolor='white', linewidth=1.5, )

    # # Add KDE
    # kde = gaussian_kde(nb_sch)
    # x_range = np.linspace(0.5, 6.5, 200)
    # ax.plot(x_range, kde(x_range), 'r-', lw=2, label='KDE')

    # Customize plot
    ax.set_xlabel('Number of annotated questions per intervention', fontsize=23,weight = 'bold')
    ax.set_ylabel('Frequency', fontsize=25,weight = 'bold')
    # ax.set_xticks([1, 2, 3, 4, 5,6])
    # ax.set_xlim(0.5, 6.5)
    
    # Adjust layout to prevent label cutoff
    plt.tight_layout()

    # Save to PDF
    plt.savefig('anno_distribution.pdf')
        
    
    
  