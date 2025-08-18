import re
from UTILS.util import *
from UTILS.util_augm_kn import prompt_compo_eg
from UTILS.util_proc_text import clean_string
class PromptCompo():
    def __init__(self,pip):
        self.pip = pip
    ############################################################################## ROLE ########################################################################################################
    def role(self,task):
        if task == 'S':
            text = 'You are an AI system specialized in identifying and segmenting argument components in essays.'
        elif task == 'P':
            text = 'You are the most accurate stance Annotator AI.'
        elif task == 'T':
            text = 'You are the most accurate argument type annotator AI.'
        elif task == 'Q':
            text = 'You are a very very strict critical and sceptical argument quality Annotator AI.'
        elif task == 'L':
            text = 'You are the most accurate relationship detection Annotator AI.'
        elif task == 'G':
            text = 'You are a very strict critical and sceptical judge.'
        elif task == 'C':
            text = ' You are a critical judge.'
        elif task == 'F':
            text = 'You are a strict Socratic philosopher.'
        else:
            raise ValueError('task not recognized')
        return '###ROLE### ' + text
    ############################################################################# OBJECTIVE ########################################################################################################

    def objective(self,task):
        if task == 'S':#_____________________________________________________________________________________________________________________________________________        
            text = """Segment the following essay into distinct argument components. 
                    Keep the original text in the same order without adding, removing, or altering any words."""

        elif task == 'P':#_____________________________________________________________________________________________________________________________________________        
            if self.pip.args.agent.segm_given: #so if give the whole essay 
                text = "Given a text segmented into argument component, identify and extract the stance on the topic."
            else:
                text = "Given a text, identify and extract the stance on the topic."
                
        elif task == 'T':#_____________________________________________________________________________________________________________________________________________        
            if self.pip.args.agent.segm_given: 
                if self.pip.args.agent.output_format['T']== 'claim':
                    text = "Identify the one argument component that expresses the Major Claim."
                else:
                    text = "Given a text segmented into argument component, identify and extract each type of argument component: Claims or Premises."
            else:
                text = "Given an argumentative paragraph, segmente it into argument component, identify each type of argument component: Claims or Premises."
        
        elif task == 'Q': #__________________________________________
            text = "Given an essay and its identified argument components, assess the strength of these components."
            
        elif task == 'G': #________________________________________________________________________________________
            text = "Given an essay and its identified argument components type and strength, generate a critical question."
        else:
            raise ValueError('task not recognized')
        
        return '###OBJECTIVE### ' + text
    ############################################################################## INSTRUCTION ########################################################################################################
    def instruction(self,task):
        if task == 'S':#_____________________________________________________________________________________________________________________________________________                    
            if self.pip.args.run.id.double_labels:
                text_prompt = " Place <AC>  at the beginning of each of these unit of argument and </AC> immediately at the end."
            else:
                text_prompt = " Place <AC>  at the end of each of these unit of argument. "
                
            text = f"""Identify each coherent segment that forms a logical unit of the argument (e.g., claims, premises, evidence, or conclusions). {text_prompt}.
                        Preserve all original words spacing, and order. Start your response with "#OUTPUT:" and end it with "#END"."""

        elif task == 'P':#_____________________________________________________________________________________________________________________________________________        
            # if not self.pip.agent.segm_given:
                text =""" -You are given a short text discussing a specific topic.
                        -Your task is to extract the assertion that clearly expresses the self-contained stance of the text.
                        -Important: Use the exact words from the original text. Do not paraphrase, rephrase, summarize, or modify the sentence in any way.
                        -If no clear stance is expressed, respond with “No explicit stance found.”
                        -Start by: "#OUTPUT:" and end it with "#END"."""
            # else:
            #     if self.pip.args.run.id.double_labels:
            #         text_segm =  """Each argument component is marked with <AC> at its begining and <\AC> at its end """
            #     else:
            #         text_segm = """Each argument component is marked with <AC> at its end."""
                    
            #     text = f"""""-You are given a short text discussing a specific topic. It has been segmented into argument components. {text_segm}
            #             -Your task is to extract the assertion that clearly expresses the self-contained stance of the text.
            #             -Important: Use the exact words from the original text. Do not paraphrase, rephrase, summarize, or modify the sentence in any way.
            #             -If no clear stance is expressed, respond with “No explicit stance found.”
            #         - Start by: "#OUTPUT:" and end it with "#END"."""
            #end if self.pip.agent.segm_given:
            
        elif task == 'T':#____________________________________________________________________________________________________________________________________________
            if self.pip.args.agent.segm_given: #defending a certain stance on a specific topic.
                
                if self.pip.args.agent.output_format['T']== 'text_labels':
                    text = """ 
- You are given an argumentative paragraph. 
- Each argument component is marked with <AC> at its end
- Your task is to identify the type of each argument component.
- Replace each  <AC> by the type of the argument component: <Claim>, or <Premise>   
- Start by: "#OUTPUT:" and end it with "#END"."""
                elif self.pip.args.agent.output_format['T']== 'dic':
                    text = """  
- You are given an argumentative paragraph. 
- Each argument component is marked with <AC> at its end
- Your task is to identify the type of each argument component: Claim, or Premise.
- Give your output as a list. For example: ["Claim","Premise","Premise","Premise"]   
- Start by: "#OUTPUT:" and end it with "#END"."""
                elif self.pip.args.agent.output_format['T']== 'claim':
                    text = """  
- You are given an argumentative paragraph. 
- Each argument component is marked with <AC> at its end
- Extract exactly one argument component: the one that serves as the Major Claim
- Do not paraphrase, rephrase, or summarize. Copy the argument component exactly as it appears in the paragraph
- Only one component should be returned — the one that best represents the author’s main position on the topic
- Start by: "#OUTPUT:" and end it with "#END"."""

            else: #need also to segment the paragraph
                    text= """
- You are given an argumentative paragraph defending a certain stance on a specific topic.
- Your task is to extract each argument component of this argumentative paragraph and identify their type.
- Important: Use the exact words from the original paragraph. Do not paraphrase, rephrase, summarize, or modify the argument components in any way.
- Extract each argument component and add its type: <Claim>, or <Premise> at the end.
- Start by: "#OUTPUT:" and end it with "#END"."""
        elif task == 'Q': #_____________________________________________________________________________________________________________________________________________
            text = """ 
- You are given an argumentative paragraph.
- Each argument component ends with the marker <AC>.
- Your task is to replace each <AC> with one of the following labels: <strong> or <weak>.
- Output only the modified paragraph, with no additional explanation.
- Begin the response with #OUTPUT: and end it with #END.
"""
        elif task == "G":
            text = """
- You are given an argumentative paragraph.
- Each argument component ends with its type and strength <type, strength>.
- Your task is to generate a critical question based on the argument components type and strength.
- Output only the question, with no additional explanation.
- Begin the response with #OUTPUT: and end it with #END.
"""
        else:
            raise ValueError('task not recognized')
        return '###INSTRUCTION### ' + text
    ############################################################################### DEFINITION ########################################################################################################
    def definition(self,task):
        if task == 'S':#_____________________________________________________________________________________________________________________________________________        
            return ''
        elif task == 'P':#_____________________________________________________________________________________________________________________________________________        
            text = """ 
###DEFINITION OF STANCE###
-Main position i.e. major claim on the topic.
-It should reflect the author’s overall attitude or conclusion regarding the issue
-Important: It is self-contained and does not require additional context to be understood."""

        elif task == 'T':
            if self.pip.args.agent.output_format['T']== 'claim':
                text =\
"""###DEFINITION OF MAJOR CLAIM###
- The Major Claim is the main standpoint or position the author takes on the topic.
- It often opens or closes the paragraph.
-It encapsulates the overall conclusion or opinion supported by the rest of the paragraph"""
            else:
                text = \
"""###DEFINITION OF ARGUMENT COMPONENT TYPE###
*Claim*
- The main position of the author on the topic
- Often opens or closes the paragraph.
- The paragraph ALWAYS has one main claim; multiple claims may rarely occur if different facets are addressed.
- Claims themselves are not Premises; they require premises for support.
*Premise*
- A reason or justification that supports or refutes a premise or a claim.
- Always linked to a single claim or premise.
- Can be expressed in one sentence or across clauses."""
        elif task == 'Q': #_____________________________________________________________________________________________________________________________________________
            text = \
"""###DEFINITION OF ARGUMENT COMPONENT STRENGTH###
*strong* An argument component that is clear, specific, and supported (with evidence, reasoning, or logical connection).
*weak* An argument component that is vague, unsupported, or based only on opinion (no evidence, poor logic, or irrelevant). """
        elif task == "G":
            text = \
"""###DEFINITION OF ARGUMENT COMPONENT TYPE###
*Claim*
- The main position of the author on the topic
- Often opens or closes the paragraph.
- The paragraph ALWAYS has one main claim; multiple claims may rarely occur if different facets are addressed.
- Claims themselves are not Premises; they require premises for support.
*Premise*
- A reason or justification that supports or refutes a premise or a claim.
- Always linked to a single claim or premise.
- Can be expressed in one sentence or across clauses.
###DEFINITION OF ARGUMENT COMPONENT STRENGTH###
*strong* An argument component that is clear, specific, and supported (with evidence, reasoning, or logical connection).
*weak* An argument component that is vague, unsupported, or based only on opinion (no evidence, poor logic, or irrelevant).
###DEFINITION OF CRITICAL QUESTION###
A critical question is a query that challenges the assumptions, evidence, or reasoning behind an argument component. It aims to uncover potential weaknesses or gaps in the argument and encourages deeper analysis and reflection.
"""

        else:
            raise ValueError('task not recognized')
        return  text
        
    ################################################################################ EXAMPLE ########################################################################################################
    def example(self,task):
        if task == 'S':#_____________________________________________________________________________________________________________________________________________        
            if self.pip.args.run.id.double_labels:
                text = """#TOPIC: International tourism leads to both - tension and understanding 
                #OUTPUT:  I agree with both opinions that <AC> international tourism not only causes tension but also leads to understanding between people from different culture </AC> , 
                because <AC> most people will be trying to understand each other after they have conflict or debates </AC> . There is no doubt that <AC> some behaviors of the tourists are not welcome in the local area </AC> .
                Firstly , <AC> some people leave the rubbish after visiting the attractions </AC> . Therefore , <AC> those local residents have to clean the place frequently </AC> so that <AC> the new batch of tourists will have a tidy and neat environment </AC> . 
                Moreover , <AC> tourists may offend the local people due to their different culture background </AC> . For example , <AC> Indians don ' t eat beef </AC> since <AC> they worship cows </AC> . Thus , <AC> if tourists want to respect the tradition , 
                they will not order any beef in the local restaurant </AC> . On the other hand , <AC> in order to avoid the conflicts between foreigners and locals , people are trying to understand different culture and find solutions </AC> . 
                For instance , <AC> tourists are given the brochures about the local traditions and customs before they visit the place </AC> . Furthermore , <AC> the tour guide are willing to help tourists to understand the culture from other countries </AC> .
                Thus , <AC> the possibility of the conflicts is reduced because the understanding between both parties </AC> . </para-body><para-conclusion> Obviously , <AC> people are looking for the solution such as understanding each other while they encounter the conflicts caused by international tourism </AC> .
                Hence , I think <AC> international tourism leads to both tension and understanding between people from different culture </AC> #END."""

            else: #if self.pip.args.run.id.double_labels:
                text =  """ #TOPIC: International tourism leads to both - tension and understanding 
                #OUTPUT:  I agree with both opinions that international tourism not only causes tension but also leads to understanding between people from different culture <AC> ,
            because most people will be trying to understand each other after they have conflict or debates <AC>.
            There is no doubt that some behaviors of the tourists are not welcome in the local area <AC> . 
            Firstly , some people leave the rubbish after visiting the attractions <AC> .
            Therefore , those local residents have to clean the place frequently <AC>
            so that the new batch of tourists will have a tidy and neat environment <AC> .
            Moreover , tourists may offend the local people due to their different culture background <AC> . 
            For example , Indians don ' t eat beef <AC> since they worship cows <AC> .
            Thus , if tourists want to respect the tradition , they will not order any beef in the local restaurant <AC> .
            On the other hand , in order to avoid the conflicts between foreigners and locals , people are trying to understand different culture and find solutions <AC> .
            For instance , tourists are given the brochures about the local traditions and customs before they visit the place <AC> . 
            Furthermore , the tour guide are willing to help tourists to understand the culture from other countries <AC> . 
            Thus , the possibility of the conflicts is reduced because the understanding between both parties <AC> . 
            Obviously , people are looking for the solution such as understanding each other while they encounter the conflicts caused by international tourism <AC> .
            Hence , I think international tourism leads to both tension and understanding between people from different culture <AC> #END."""
                
            
        elif task == 'P': #_____________________________________________________________________________________________________________________________________________   
                text ="""#TOPIC: International tourism leads to both - tension and understanding 
                    #TEXT: I agree with both opinions that international tourism not only causes tension but also leads to understanding between people from different culture,
                    because most people will be trying to understand each other after they have conflict or debates. 
                    #OUTPUT: international tourism not only causes tension but also leads to understanding between people from different culture #END
                    """

        elif task == 'T':#_____________________________________________________________________________________________________________________________________________        
            if self.pip.args.agent.segm_given:
                if self.pip.args.run.id.double_labels:
                    if self.pip.args.agent.prompt_config.stance and self.pip.args.agent.prompt_config.topic:
                        text =\
"""###EXAMPLE1###
#TOPIC: International tourism leads to both - tension and understanding 
#STANCE: international tourism not only causes tension but also leads to understanding between people from different culture
#ARGUMENTATIVE PARAGRAPH:
There is no doubt that <AC> some behaviors of the tourists are not welcome in the local area </AC>.
Firstly, <AC> some people leave the rubbish after visiting the attractions </AC> . Therefore , <AC> those local residents have to clean the place frequently </AC> so that <AC> the new batch of tourists will have a tidy and neat environment </AC> . 
Moreover , <AC> tourists may offend the local people due to their different culture background </AC> . For example , <AC> Indians don ' t eat beef </AC> since <AC> they worship cows </AC> . Thus , <AC> if tourists want to respect the tradition , 
they will not order any beef in the local restaurant </AC>.
#OUTPUT: 
- some behaviors of the tourists are not welcome in the local area <Claim> 
- some people leave the rubbish after visiting the attractions <Premise> 
- those local residents have to clean the place frequently <Premise>
- the new batch of tourists will have a tidy and neat environment <Premise> 
-  tourists may offend the local people due to their different culture background <Premise>
- Indians don ' t eat beef <Premise>
- they worship cows <Premise>
- if tourists want to respect the tradition , they will not order any beef in the local restaurant <Premise>"""
                    else: #don't give the stance or the topic if self.pip.args.agent.prompt_config.stance and self.pip.args.agent.prompt_config.topic:
                        pass   
                else: #if self.pip.args.run.id.double_labels:
                    if self.pip.args.agent.prompt_config.stance and self.pip.args.agent.prompt_config.topic:
                        if self.pip.args.agent.output_format['T']== 'text_labels':
                            text = \
"""###EXAMPLE1###
#TOPIC: International tourism leads to both - tension and understanding 
#STANCE: international tourism not only causes tension but also leads to understanding between people from different culture
#ARGUMENTATIVE PARAGRAPH:
There is no doubt that some behaviors of the tourists are not welcome in the local area <AC>. Firstly, some people leave the rubbish after visiting the attractions <AC>. Therefore, those local residents have to clean the place frequently <AC> so that the new batch of tourists will have a tidy and neat environment <AC>. Moreover, tourists may offend the local people due to their different culture background <AC>. For example, Indians don't eat beef <AC> since they worship cows <AC>. Thus, if tourists want to respect the tradition, they will not order any beef in the local restaurant <AC>.
#OUTPUT: 
- There is no doubt that some behaviors of the tourists are not welcome in the local area <Claim> 
- Firstly, some people leave the rubbish after visiting the attractions <Premise> 
- Therefore, those local residents have to clean the place frequently <Premise>
- so that the new batch of tourists will have a tidy and neat environment <Premise> 
- Moreover, tourists may offend the local people due to their different culture background <Premise>
- For example, Indians don't eat beef <Premise>
- since they worship cows <Premise>
- Thus, if tourists want to respect the tradition, they will not order any beef in the local restaurant <Premise> #END

###EXAMPLE2###
#TOPIC: Should students be taught to compete or to cooperate ? 
#STANCE: We should attach more importance to cooperation during primary education
#ARGUMENTATIVE PARAGRAPH:
 First of all, through cooperation, children can learn about interpersonal skills which are significant in the future life of all students <AC>. What we acquired from team work is not only how to achieve the same goal with others but more importantly , how to get along with others <AC>. During the process of cooperation, children can learn about how to listen to opinions of others, how to communicate with others, how to think comprehensively, and even how to compromise with other team members when conflicts occurred <AC>. All of these skills help them to get on well with other people and will benefit them for the whole life <AC>. 
 #OUTPUT:
 - First of all, through cooperation , children can learn about interpersonal skills which are significant in the future life of all students <Claim>
 - What we acquired from team work is not only how to achieve the same goal with others but more importantly , how to get along with others <Premise>
 - During the process of cooperation, children can learn about how to listen to opinions of others, how to communicate with others, how to think comprehensively, and even how to compromise with other team members when conflicts occurred <Premise>
 - All of these skills help them to get on well with other people and will benefit them for the whole life <Premise> #END

###EXAMPLE3###
#TOPIC: Do married women usually work ? Why and why not ?
#STANCE: Married women nowadays have right to take up jobs like men when employment discrimination based on gender have been erased significantly 
#ARGUMENTATIVE PARAGRAPH:
Firstly, extra income that women earn will contribute to their family's expenses <AC>. By taking up a job, a wife can earn more money to support her family life  <AC>. This is really necessary in cases of her husband's low salary and the difficulty of getting a good job at the present <AC>. So, it is a normal practice for women to be helpmates in earning money <AC>.
#OUTPUT: 
- Firstly, extra income that women earn will contribute to their family's expenses <Premise>
- By taking up a job, a wife can earn more money to support her family life Premise This is really necessary in cases of her husband's low salary and the difficulty of getting a good job at the present <Premise>
- So, it is a normal practice for women to be helpmates in earning money <Claim> #END
"""                 
                        elif self.pip.args.agent.output_format['T']== 'dic':
                            text = \
"""###EXAMPLE1###
#TOPIC: International tourism leads to both - tension and understanding 
#STANCE: international tourism not only causes tension but also leads to understanding between people from different culture
#ARGUMENTATIVE PARAGRAPH:
There is no doubt that some behaviors of the tourists are not welcome in the local area <AC>. Firstly, some people leave the rubbish after visiting the attractions <AC>. Therefore, those local residents have to clean the place frequently <AC> so that the new batch of tourists will have a tidy and neat environment <AC>. Moreover, tourists may offend the local people due to their different culture background <AC>. For example, Indians don't eat beef <AC> since they worship cows <AC>. Thus, if tourists want to respect the tradition, they will not order any beef in the local restaurant <AC>.
#OUTPUT: ["Claim","Premise","Premise","Premise","Premise","Premise","Premise","Premise"] #END

###EXAMPLE2###
#TOPIC: Should students be taught to compete or to cooperate ? 
#STANCE: We should attach more importance to cooperation during primary education
#ARGUMENTATIVE PARAGRAPH:
First of all, through cooperation, children can learn about interpersonal skills which are significant in the future life of all students <AC>. What we acquired from team work is not only how to achieve the same goal with others but more importantly , how to get along with others <AC>. During the process of cooperation, children can learn about how to listen to opinions of others, how to communicate with others, how to think comprehensively, and even how to compromise with other team members when conflicts occurred <AC>. All of these skills help them to get on well with other people and will benefit them for the whole life <AC>. 
#OUTPUT: ["Claim","Premise","Premise","Premise"] #END

###EXAMPLE3###
#TOPIC: Do married women usually work ? Why and why not ?
#STANCE: Married women nowadays have right to take up jobs like men when employment discrimination based on gender have been erased significantly 
#ARGUMENTATIVE PARAGRAPH:
Firstly, extra income that women earn will contribute to their family's expenses <AC>. By taking up a job, a wife can earn more money to support her family life <AC>. This is really necessary in cases of her husband's low salary and the difficulty of getting a good job at the present <AC>. So, it is a normal practice for women to be helpmates in earning money <AC>.
#OUTPUT: ["Premise","Premise","Claim"] #END
"""  
                                                      
                    else: # no stance and topic if self.pip.args.agent.prompt_config.stance and self.pip.args.agent.prompt_config.topic:
                        if self.pip.args.agent.output_format['T']== 'text_labels':
                            text = \
"""###EXAMPLE1###
#ARGUMENTATIVE PARAGRAPH:
There is no doubt that some behaviors of the tourists are not welcome in the local area <AC>. Firstly, some people leave the rubbish after visiting the attractions <AC>. Therefore, those local residents have to clean the place frequently <AC> so that the new batch of tourists will have a tidy and neat environment <AC>. Moreover, tourists may offend the local people due to their different culture background <AC>. For example, Indians don't eat beef <AC> since they worship cows <AC>. Thus, if tourists want to respect the tradition, they will not order any beef in the local restaurant <AC>.
#OUTPUT: 
- There is no doubt that some behaviors of the tourists are not welcome in the local area <Claim> 
-  Firstly, some people leave the rubbish after visiting the attractions <Premise> 
- Therefore, those local residents have to clean the place frequently <Premise>
- so that the new batch of tourists will have a tidy and neat environment <Premise> 
- Moreover, tourists may offend the local people due to their different culture background <Premise>
- For example, Indians don't eat beef <Premise>
- since they worship cows <Premise>
- Thus, if tourists want to respect the tradition, they will not order any beef in the local restaurant <Premise> #END

###EXAMPLE2###
#ARGUMENTATIVE PARAGRAPH:
 First of all, through cooperation, children can learn about interpersonal skills which are significant in the future life of all students <AC>. What we acquired from team work is not only how to achieve the same goal with others but more importantly , how to get along with others <AC>. During the process of cooperation, children can learn about how to listen to opinions of others, how to communicate with others, how to think comprehensively, and even how to compromise with other team members when conflicts occurred <AC>. All of these skills help them to get on well with other people and will benefit them for the whole life <AC>. 
 #OUTPUT:
 - First of all, through cooperation , children can learn about interpersonal skills which are significant in the future life of all students <Claim>
 - What we acquired from team work is not only how to achieve the same goal with others but more importantly , how to get along with others <Premise>
 - During the process of cooperation, children can learn about how to listen to opinions of others, how to communicate with others, how to think comprehensively, and even how to compromise with other team members when conflicts occurred <Premise>
 - All of these skills help them to get on well with other people and will benefit them for the whole life <Premise> #END

###EXAMPLE3###
#ARGUMENTATIVE PARAGRAPH:
Firstly, extra income that women earn will contribute to their family's expenses <AC>. By taking up a job, a wife can earn more money to support her family life  <AC>. This is really necessary in cases of her husband's low salary and the difficulty of getting a good job at the present <AC>. So, it is a normal practice for women to be helpmates in earning money <AC>.
#OUTPUT: 
- Firstly, extra income that women earn will contribute to their family's expenses <Premise>
- By taking up a job, a wife can earn more money to support her family life Premise This is really necessary in cases of her husband's low salary and the difficulty of getting a good job at the present <Premise>
- So, it is a normal practice for women to be helpmates in earning money <Claim> #END
"""
                
                        elif self.pip.args.agent.output_format['T']== 'dic':
                            text = \
"""###EXAMPLE1###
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
"""     
                        elif self.pip.args.agent.output_format['T']== 'claim':  
                            text = \
"""###EXAMPLE1###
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
""" 
                            
            else:
                text = """###EXAMPLE1###
#ARGUMENTATIVE PARAGRAPH:
There is no doubt that some behaviors of the tourists are not welcome in the local area  . Firstly, some people leave the rubbish after visiting the attractions . Therefore, those local residents have to clean the place frequently  so that the new batch of tourists will have a tidy and neat environment . Moreover, tourists may offend the local people due to their different culture background . For example, Indians don't eat beef  since they worship cows . Thus, if tourists want to respect the tradition, they will not order any beef in the local restaurant .
#OUTPUT: 
- There is no doubt that some behaviors of the tourists are not welcome in the local area <Claim> 
- Firstly, some people leave the rubbish after visiting the attractions <Premise> 
- Therefore, those local residents have to clean the place frequently <Premise>
- so that the new batch of tourists will have a tidy and neat environment <Premise> 
- Moreover, tourists may offend the local people due to their different culture background <Premise>
- For example, Indians don't eat beef <Premise>
- since they worship cows <Premise>
- Thus, if tourists want to respect the tradition, they will not order any beef in the local restaurant <Premise> #END

###EXAMPLE2###
#ARGUMENTATIVE PARAGRAPH:
 First of all, through cooperation, children can learn about interpersonal skills which are significant in the future life of all students . What we acquired from team work is not only how to achieve the same goal with others but more importantly , how to get along with others . During the process of cooperation, children can learn about how to listen to opinions of others, how to communicate with others, how to think comprehensively, and even how to compromise with other team members when conflicts occurred . All of these skills help them to get on well with other people and will benefit them for the whole life . 
 #OUTPUT:
 - First of all, through cooperation , children can learn about interpersonal skills which are significant in the future life of all students <Claim>
 - What we acquired from team work is not only how to achieve the same goal with others but more importantly , how to get along with others <Premise>
 - During the process of cooperation, children can learn about how to listen to opinions of others, how to communicate with others, how to think comprehensively, and even how to compromise with other team members when conflicts occurred <Premise>
 - All of these skills help them to get on well with other people and will benefit them for the whole life <Premise> #END

###EXAMPLE3###
#ARGUMENTATIVE PARAGRAPH:
Firstly, extra income that women earn will contribute to their family's expenses . By taking up a job, a wife can earn more money to support her family life  . This is really necessary in cases of her husband's low salary and the difficulty of getting a good job at the present . So, it is a normal practice for women to be helpmates in earning money .
#OUTPUT: 
- Firstly, extra income that women earn will contribute to their family's expenses <Premise>
- By taking up a job, a wife can earn more money to support her family life Premise This is really necessary in cases of her husband's low salary and the difficulty of getting a good job at the present <Premise>
- So, it is a normal practice for women to be helpmates in earning money <Claim> #END
"""   
        elif task == 'Q': #_____________________________________________________________________________________________________________________________________________
            text = """
###EXAMPLE1###
#ARGUMENTATIVE PARAGRAPH:
Climate change policies are necessary because rising global temperatures have been linked to extreme weather events <AC> In addition, research shows that reducing greenhouse gas emissions can slow down the rate of global warming <AC> Implementing renewable energy sources such as wind and solar power also creates jobs and strengthens the economy <AC>
#OUTPUT:
-Climate change policies are necessary because rising global temperatures have been linked to extreme weather events <strong>
- In addition, research shows that reducing greenhouse gas emissions can slow down the rate of global warming <strong> 
- Implementing renewable energy sources such as wind and solar power also creates jobs and strengthens the economy <strong> #END
###EXAMPLE2###
#ARGUMENTATIVE PARAGRAPH:
School uniforms should be banned because they are uncomfortable <AC> Studies also indicate that allowing students to choose their clothing increases self-expression and confidence <AC> On the other hand, some people say uniforms are good just because they always have been <AC>    
#OUTPUT:
- School uniforms should be banned because they are uncomfortable <weak>
- Studies also indicate that allowing students to choose their clothing increases self-expression and confidence <strong>
- On the other hand, some people say uniforms are good just because they always have been <weak> #END
"""
        elif task == "G": #_____________________________________________________________________________________________________________________________________________
            text = """
###EXAMPLE1###
#ARGUMENTATIVE PARAGRAPH:
Implementing renewable energy will significantly reduce greenhouse gas emissions <Claim, strong>. Solar panels are already widely available and affordable for households <Premise, strong>. Many people prefer renewable energy because it is environmentally friendly <Premise, weak>."
#OUTPUT: If renewable energy adoption is already affordable and available, what specific barriers remain that could prevent its widespread implementation? #END
###EXAMPLE2###
#ARGUMENTATIVE PARAGRAPH:
School uniforms improve student discipline <Claim, weak>. Teachers notice better classroom focus when students wear uniforms <Premise, weak>. Some studies suggest that uniforms reduce bullying by minimizing visible economic differences <Premise, strong>."
#OUTPUT: How reliable is the evidence that school uniforms directly improve discipline, rather than other factors like teaching style or school policies? #END"""

        else:
            raise ValueError('task not recognized')
        return '#################################################### \n' + text
    
    ############################################################################### QUERY ########################################################################################################    
    def query(self,task):
        from UTILS.util_proc_text import remove_tags
        if task == 'S':
            text = f"""Extract the argument component from the following text using their exact original wording:
                    #TOPIC: {self.pip.augm_kn['topic']}
                    #TEXT: {self.pip.essay}"""
                    
        elif task == 'P': #_____________________________________________________________________________________________________________________________________________
            essay = self.pip.essay_ann.split('</para-intro>')[0]
            essay = remove_tags(essay,['AC', 'para-intro'])
            text = f"""Extract the author’s stance from the following text using their exact original wording:
                    #TOPIC: {self.pip.augm_kn['topic']}
                    #TEXT: {essay}"""
            
        elif task == 'T':#_____________________________________________________________________________________________________________________________________________
            if self.pip.args.agent.segm_given:
                essay = self.pip.essay_ann
                if self.pip.args.agent.output_format['T']== 'text_labels':
                    
                    if self.pip.args.agent.prompt_config.stance and self.pip.args.agent.prompt_config.topic: 
                        text = \
f"""Replace <AC> by <Claim> or <Premise> from the following argumentative paragraph.
#TOPIC: {self.pip.augm_kn['topic']}
#STANCE: {self.pip.arg_P}
#ARGUMENTATIVE PARAGRAPH: {essay}"""
                    else: # don't add stance or topic
                        text =\
f"""Replace <AC> by <Claim> or <Premise> from the following argumentative paragraph.
#ARGUMENTATIVE PARAGRAPH: {essay}"""


                elif self.pip.args.agent.output_format['T']== 'dic':
                    if self.pip.args.agent.prompt_config.stance and self.pip.args.agent.prompt_config.topic:
                        text = \
f"""For each argument component <AC> on the following argumentative paragraph, identify and label its type as either a Claim or a Premise. Exactly one component is a Claim; all others are Premises.
#TOPIC: {self.pip.augm_kn['topic']}
#STANCE: {self.pip.arg_P}
#ARGUMENTATIVE PARAGRAPH: {essay}"""
                    else: # don't add stance or topic
                        text =\
f"""For each argument component <AC> on the following argumentative paragraph, identify and label its type as either a Claim or a Premise. Exactly one component is a Claim; all others are Premises.
#ARGUMENTATIVE PARAGRAPH: {essay}
#ARGUMENT COMPONENT COUNT:{self.pip.essay_ann.count('AC')}"""
    

                elif self.pip.args.agent.output_format['T']== 'claim':
                        text = \
f"""#ARGUMENTATIVE PARAGRAPH: {essay}"""

            else:# if no segmentation given 
                essay = self.pip.essay
                if self.pip.args.agent.prompt_config.stance and self.pip.args.agent.prompt_config.topic: 
                    text = f""" Extract the argument component type from the following argumentative paragraph using their exact original wording:
#TOPIC: {self.pip.augm_kn['topic']}
#STANCE: {self.pip.arg_P}

#ARGUMENTATIVE PARAGRAPH: {essay}"""
                else:
                    text = f""" Extract the argument component type from the following argumentative paragraph using their exact original wording:
#ARGUMENTATIVE PARAGRAPH: {essay}"""
        elif task == 'Q':
            annotated_essay = ""
            for i, segment in enumerate(self.pip.arg_S_temp ):
                annotated_essay += f"{segment} <AC> "
            text = f""" Give each argument component strenght from the following argumentative paragraph using their exact original wording.
#ARGUMENTATIVE PARAGRAPH: {annotated_essay}"""
        elif task == 'G': 
            text = f"""Generate a question based on the following argumentative paragraph that requires critical thinking and analysis of the argument's strength or weaknesses.
#ARGUMENTATIVE PARAGRAPH: {self.pip.essay_ann}"""
        else:
            raise ValueError('task not recognized')
        return f"#################################################\n###QUERY### " + text
        
        
    ################################################################################ COMPOSITION ########################################################################################################    
    def compo(self,task,output_format='text'):
        prompt_role = self.role(task)
        prompt_objective = self.objective(task)
        prompt_instruction = self.instruction(task)
        prompt_definition = self.definition(task)
        prompt_example = self.example(task)
        prompt_query = self.query(task)
        
        # Combine all parts into a single prompt
        composition_prompt = f"{(prompt_role)}\n{ (prompt_objective)}\n{ (prompt_instruction)}\n{ (prompt_definition)}\n{ (prompt_example)}\n{ (prompt_query)}"
        #composition_prompt= clean_string(composition_prompt,rm_newline_bool = False)
        if self.pip.idx_essay ==0 and self.pip.idx_repetition==0 and self.pip.log is not None:
            self.pip.log(f'\nPrompt {task} ____________________________________________________________________________________________________________________________\n'+composition_prompt)
            
        return composition_prompt
    #######################################################################################################################################################################################    
# def prompt_compo_S(essay, nb_shot,eg_list_segm,log,idx_essay, idx_repetition):
#     begin_n_end_label_bool = False
#     #1. SET THE EXAMPLES FOR THE FEW SHOT__________________________________________________________________
#     eg_prompt = prompt_compo_eg(nb_shot, eg_list_segm)
    
#     #2. SET THE QUERY _________________________________________________________________  
#     if begin_n_end_label_bool: # AC and \AC
#         prompt ="""
#         ###ROLE### You are an AI system specialized in identifying and segmenting argument components in essays.
#         ###TASK### Segment the following essay into distinct argument components. Before each argument component, insert the marker <AC> and </AC> at the end of the argument component. Keep the original text in the same order without adding, removing, or altering any words (other than inserting the <AC> and </AC> markers).
#         ###GUIDELINES### Identify each coherent segment that forms a logical unit of the argument (e.g., claims, premises, evidence, or conclusions).
#         Place <AC>  at the beginning of each of these unit of argument and </AC> immediately at the end. Preserve all original words, spacing, and order. Start your response with "#OUTPUT:" and end it with "#END".
#         ###EXAMPLE###
#         #OUTPUT:  I agree with both opinions that <AC> international tourism not only causes tension but also leads to understanding between people from different culture </AC> , because <AC> most people will be trying to understand each other after they have conflict or debates </AC> . There is no doubt that <AC> some behaviors of the tourists are not welcome in the local area </AC> . Firstly , <AC> some people leave the rubbish after visiting the attractions </AC> . Therefore , <AC> those local residents have to clean the place frequently </AC> so that <AC> the new batch of tourists will have a tidy and neat environment </AC> . Moreover , <AC> tourists may offend the local people due to their different culture background </AC> . For example , <AC> Indians don ' t eat beef </AC> since <AC> they worship cows </AC> . Thus , <AC> if tourists want to respect the tradition , they will not order any beef in the local restaurant </AC> . On the other hand , <AC> in order to avoid the conflicts between foreigners and locals , people are trying to understand different culture and find solutions </AC> . For instance , <AC> tourists are given the brochures about the local traditions and customs before they visit the place </AC> . Furthermore , <AC> the tour guide are willing to help tourists to understand the culture from other countries </AC> . Thus , <AC> the possibility of the conflicts is reduced because the understanding between both parties </AC> . </para-body><para-conclusion> Obviously , <AC> people are looking for the solution such as understanding each other while they encounter the conflicts caused by international tourism </AC> . Hence , I think <AC> international tourism leads to both tension and understanding between people from different culture </AC> #END.
#         ###ESSAY### """ + essay 
#     else:   
#         prompt ="""
#         ###ROLE### You are an AI system specialized in identifying and segmenting argument components in essays.
#         ###TASK### Segment the following essay into distinct argument components. After each argument component, insert the marker <AC>. Keep the original text in the same order without adding, removing, or altering any words (other than inserting the <AC> markers).
#         ###GUIDELINES### Identify each coherent segment that forms a logical unit of the argument (e.g., claims, premises, evidence, or conclusions).
#         Place <AC>  at the end of each of these unit of argument. Preserve all original words, spacing, and order. Start your response with "#OUTPUT:" and end it with "#END".
#         ###EXAMPLE###
#         #OUTPUT:  I agree with both opinions that international tourism not only causes tension but also leads to understanding between people from different culture <AC> ,
#         because most people will be trying to understand each other after they have conflict or debates <AC>.
#         There is no doubt that some behaviors of the tourists are not welcome in the local area <AC> . 
#         Firstly , some people leave the rubbish after visiting the attractions <AC> .
#         Therefore , those local residents have to clean the place frequently <AC>
#         so that the new batch of tourists will have a tidy and neat environment <AC> .
#         Moreover , tourists may offend the local people due to their different culture background <AC> . 
#         For example , Indians don ' t eat beef <AC> since they worship cows <AC> .
#         Thus , if tourists want to respect the tradition , they will not order any beef in the local restaurant <AC> .
#         On the other hand , in order to avoid the conflicts between foreigners and locals , people are trying to understand different culture and find solutions <AC> .
#         For instance , tourists are given the brochures about the local traditions and customs before they visit the place <AC> . 
#         Furthermore , the tour guide are willing to help tourists to understand the culture from other countries <AC> . 
#         Thus , the possibility of the conflicts is reduced because the understanding between both parties <AC> . 
#         Obviously , people are looking for the solution such as understanding each other while they encounter the conflicts caused by international tourism <AC> .
#         Hence , I think international tourism leads to both tension and understanding between people from different culture <AC> #END.
#         ###ESSAY### """ + essay 
    
#     #end if  task_ft_bool:    
#     prompt.replace('\n', ' ')
#     prompt= ' '.join(prompt.split())
#     prompt= prompt.strip()
#     # from UTILS.util_data import remove_extra_spaces
#     # prompt = remove_extra_spaces(prompt)
#     if idx_essay ==0 and idx_repetition==0 and log is not None:
#         log('\nPrompt S____________________________________________________________________________________________________________________________ \n'+prompt)
            
#     return prompt   

# ############################################################################ AM #######################################################################################
# ###########################################################################################################################################################################################

# def prompt_comp_P( essay_segmented,nb_shot,eg_list,name_dataset = 'aaec',topic= '',log=None,idx_essay=None, perform_seg_bool = False,
#                            idx_repetition=None):
#     eg_prompt = prompt_compo_eg(nb_shot, eg_list)
#     if perform_seg_bool: 
#         if name_dataset =='aaec' or name_dataset =='own':
#             prompt= f"""###ROLE### You are an Argument Annotator AI.
#                     ###OBJECTIVE### Given an essay, find the position of the author on the topic. 
#                     ###DEFINITION OF POSITION###
#                     -The author’s overarching stance on the topic.
#                     -Signaled by opinion markers (e.g. “I believe…,” “In my view…,” “It is clear that…”).
#                     -Appears in the introduction as a broad assertion and reappears in the conclusion to reinforce the position.
#                     ###QUERY###
#                     You are given an essay on a specific topic. The structure of the essay is has follow: introduction, body paragraphs, and conclusion.
#                     is given by the labels:  <para-intro>, <para-body>, and <para-conclusion>.
#                     Extract the position of the author on the topic, it should be a single assertion that summarizes the author's stance located in the introduction.
#                     - Start by: "#OUTPUT:" and end it with "#END".
#                     ###EXAMPLE###
#                     #TOPIC: International tourism leads to both - tension and understanding 
#                     #STRUCTURED ESSAY: <para-intro> I agree with both opinions that international tourism not only causes tension but also leads to understanding between people from different culture,
#                     because most people will be trying to understand each other after they have conflict or debates  . </para-intro>
#                     <para-body> There is no doubt that some behaviors of the tourists are not welcome in the local area  . Firstly, some people leave the rubbish after visiting the attractions  . Therefore, those local residents have to clean the place frequently   so that the new batch of tourists will have a tidy and neat environment  . Moreover, tourists may offend the local people due to their different culture background  . For example, Indians don ' t eat beef   since they worship cows  . Thus, if tourists want to respect the tradition, they will not order any beef in the local restaurant  . </para-body><para-body> On the other hand, in order to avoid the conflicts between foreigners and locals, people are trying to understand different culture and find solutions  . For instance, tourists are given the brochures about the local traditions and customs before they visit the place  . Furthermore, the tour guide are willing to help tourists to understand the culture from other countries  . Thus, the possibility of the conflicts is reduced because the understanding between both parties. </para-body>
#                     <para-conclusion> Obviously, people are looking for the solution such as understanding each other while they encounter the conflicts caused by international tourism  . Hence, I think international tourism leads to both tension and understanding between people from different culture  . </para-conclusion>
#                     #OUTPUT: international tourism not only causes tension but also leads to understanding between people from different culture #END
#                     ######## Here are the topic of the essay and the essay with its structure:
#                     #TOPIC: {topic}
#                     #STRUCTURED ESSAY:
#                     """+essay_segmented
                     
#             prompt= f"""###ROLE### You are an Argument Annotator AI.
#                     ###OBJECTIVE### Given a text, identify and extract the author's stance on the topic.
#                     ###DEFINITION OF STANCE###
#                     -The author’s main position on the topic.
#                     -It should reflect the author’s overall attitude or conclusion regarding the issue
#                     - Important: It is self-contained and does not require additional context to be understood.
#                    ###INSTRUCTIONS###
#                    -You are given a short text discussing a specific topic.
#                     -Your task is to extract a single sentence or assertion that clearly expresses the author's self-contained stance.
#                     -Important: Use the exact words from the original text. Do not paraphrase, rephrase, summarize, or modify the sentence in any way.
#                     -If no clear stance is expressed, respond with “No explicit stance found.”
#                    - Start by: "#OUTPUT:" and end it with "#END".
#                     ###EXAMPLE###
#                     #TOPIC: International tourism leads to both - tension and understanding 
#                     #TEXT: I agree with both opinions that international tourism not only causes tension but also leads to understanding between people from different culture,
#                     because most people will be trying to understand each other after they have conflict or debates. 
#                     #OUTPUT: international tourism not only causes tension but also leads to understanding between people from different culture #END
#                     ###QUERY### Extract the author’s stance from the following text using their exact original wording:
#                     #TOPIC: {topic}
#                     #TEXT:
#                     """+essay_segmented 
                    
#             prompt= f"""###ROLE### You are the most accurate stance Annotator AI.
#                     ###OBJECTIVE### Given a text, identify and extract the stance on the topic.
#                     ###DEFINITION OF STANCE###
#                     -Main position i.e. major claim on the topic.
#                     -It should reflect the author’s overall attitude or conclusion regarding the issue
#                     - Important: It is self-contained and does not require additional context to be understood.
#                    ###INSTRUCTIONS###
#                    -You are given a short text discussing a specific topic.
#                     -Your task is to extract the assertion that clearly expresses the self-contained stance of the text.
#                     -Important: Use the exact words from the original text. Do not paraphrase, rephrase, summarize, or modify the sentence in any way.
#                     -If no clear stance is expressed, respond with “No explicit stance found.”
#                    - Start by: "#OUTPUT:" and end it with "#END".
#                     ###EXAMPLE###
#                     #TOPIC: International tourism leads to both - tension and understanding 
#                     #TEXT: I agree with both opinions that international tourism not only causes tension but also leads to understanding between people from different culture,
#                     because most people will be trying to understand each other after they have conflict or debates. 
#                     #OUTPUT: international tourism not only causes tension but also leads to understanding between people from different culture #END
#                     ###QUERY### Extract the author’s stance from the following text using their exact original wording:
#                     #TOPIC: {topic}
#                     #TEXT:
#                     """+essay_segmented 
#         else: 
#             raise ValueError('name_dataset not recognized')
#         #end if name_dataset =='aaec' or name_dataset =='own':
#     else:
#         # SEGMENTATION GIVEN_________________________________    
#         if name_dataset =='aaec':
#             prompt= """###ROLE### You are an Argument Annotator AI.
#                     ###OBJECTIVE### Your task is to label each argument component in a segmented essay. The possible labels are:
#                     - Major Claim
#                     - Claim
#                     - Premise
#                     ###ARGUMENT COMPONENTS DEFINITION###
#                     *Major Claim:
#                     -The author’s overall stance on the topic.
#                     -Signaled by opinion markers (e.g. “I believe…,” “In my view…,” “It is clear that…”).
#                     -Appears in the introduction as a broad assertion and reappears in the conclusion to reinforce the position.
#                     *Claim:
#                     -it directly supports or attacks the Major Claim
#                     -A statement that needs support (a reason or evidence).
#                     -Often opens or closes a body paragraph, but may also appear mid-paragraph.
#                     -Each paragraph usually has one main claim; multiple claims may occur if different facets are addressed.
#                     *Premise:
#                     -A reason or justification that supports or refutes a Claim (or another Premise).
#                     -Always linked to a single Claim or Premise (never directly to the Major Claim).
#                     -Can be expressed in one sentence or across clauses.
#                     ###ANNOTATION RULES###
#                     -A Major Claim is never supported by Pemises directly.
#                     -Claims themselves are not Premises; they require premises for support.
#                     -Use logical context to determine the label:
#                         - If it supports the Major Claim, it's a Claim.
#                         - If it supports a Claim, it's a Premise.
#                 ###EXPECTED OUTPUT###
#                 - Extract each argument component (indicated by <AC> and <\AC> )and add its type: <Position>, <Claim>, or <Premise> at the end.
#                 - Start by: "#OUTPUT:" and end it with "#END".
#                 ###EXAMPLE###
#                 #OUTPUT: - international tourism not only causes tension but also leads to understanding between people from different culture <Position> 
#                 - most people will be trying to understand each other after they have conflict or debates <Claim>
#                 - that some behaviors of the tourists are not welcome in the local area <Claim> 
#                 -  some people leave the rubbish after visiting the attractions <Premise> 
#                 - those local residents have to clean the place frequently <Premise>
#                 - the new batch of tourists will have a tidy and neat environment <Premise> 
#                 -  tourists may offend the local people due to their different culture background <Premise>
#                 - Indians don ' t eat beef <Premise>
#                 - they worship cows <Premise>
#                 - if tourists want to respect the tradition , they will not order any beef in the local restaurant <Premise>
#                 - in order to avoid the conflicts between foreigners and locals , people are trying to understand different culture and find solutions <Claim>
#                 - ourists are given the brochures about the local traditions and customs before they visit the place <Premise>
#                 - the tour guide are willing to help tourists to understand the culture from other countries <Premise>
#                 - the possibility of the conflicts is reduced because the understanding between both parties <Premise> 
#                 - people are looking for the solution such as understanding each other while they encounter the conflicts caused by international tourism <Claim>
#                 - I think international tourism leads to both tension and understanding between people from different culture <Position> .#END
#                 ###SEGMENTED ESSAY###
#                     """+essay_segmented 
               
#         else: 
            
#             raise ValueError('name_dataset not recognized')
#     #end if name_dataset =='aaec':

#     #POST PROC#######################################################################################
#     #remove extra spaces
#     prompt= ' '.join(prompt.split())
#     prompt= prompt.strip()
#     from UTILS.util_data import remove_extra_spaces
#     prompt = remove_extra_spaces(prompt)
#     if idx_essay ==0 and idx_repetition==0 and log is not None:
#         log('\nPrompt AM P____________________________________________________________________________________________________________________________\n'+prompt)
    
#     return prompt  
# def prompt_comp_T_dic( essay_segmented,nb_shot,eg_list,name_dataset = 'aaec',task_ft_bool= False,log=None,idx_essay=None, segm_given_bool = False,
#                            idx_repetition=None,lvl_para=True,topic="",stance=""):
#     begin_n_end_label_bool = False
#     eg_prompt = prompt_compo_eg(nb_shot, eg_list)
#     if not segm_given_bool: #need to perf segmentation
#         if name_dataset =='aaec' or name_dataset =='own':
#             if lvl_para: #perf at the level of the para
#                 prompt= f"""###ROLE### You are an Argument Annotator AI.
#                     ###OBJECTIVE### Given an argumentative paragraph, segmente it into argument component, identify each type of argument component: Claims or Premises.
#                     ###DEFINITION OF ARGUMENT COMPONENT TYPE###
#                     *Claim:
#                     -A statement that needs support (a reason or evidence).
#                     -Often opens or closes a body paragraph, but may also appear mid-paragraph.
#                     -The paragraph usually has one main claim; multiple claims may occur if different facets are addressed.
#                     *Premise:
#                     -A reason or justification that supports or refutes a claim (or another premise).
#                     -Always linked to a single claim or premise.
#                     -Can be expressed in one sentence or across clauses.
#                     ###ANNOTATION RULES###
#                     -Claims themselves are not Premises; they require premises for support.
#                     -Use logical context to determine the label: if it supports a Claim, it's a Premise.
#                     ###INSTRUCTIONS###
#                    -You are given an argumentative paragraph defending a certain stance on a specific topic.
#                     -Your task is to extract each argument component of this argumentative paragraph and identify their type.
#                     -Important: Use the exact words from the original paragraph. Do not paraphrase, rephrase, summarize, or modify the argument components in any way.
#                     - Extract each argument component and add its type: <Claim>, or <Premise> at the end.
#                     - Start by: "#OUTPUT:" and end it with "#END".
#                     ###EXAMPLE###
#                     #TOPIC: International tourism leads to both - tension and understanding 
#                     #STANCE: international tourism not only causes tension but also leads to understanding between people from different culture
#                     #ARGUMENTATIVE PARAGRAPH:
#                     There is no doubt that some behaviors of the tourists are not welcome in the local area. 
#                     Firstly, some people leave the rubbish after visiting the attractions. 
#                     Therefore, those local residents have to clean the place frequently so that the new batch of tourists will have a tidy and neat environment  .
#                     Moreover, tourists may offend the local people due to their different culture background. 
#                     For example, Indians don ' t eat beef   since they worship cows.
#                     Thus, if tourists want to respect the tradition, they will not order any beef in the local restaurant. 
#                     #OUTPUT: 
#                     - that some behaviors of the tourists are not welcome in the local area <Claim> 
#                     -  some people leave the rubbish after visiting the attractions <Premise> 
#                     - those local residents have to clean the place frequently <Premise>
#                     - the new batch of tourists will have a tidy and neat environment <Premise> 
#                     -  tourists may offend the local people due to their different culture background <Premise>
#                     - Indians don ' t eat beef <Premise>
#                     - they worship cows <Premise>
#                     - if tourists want to respect the tradition , they will not order any beef in the local restaurant <Premise>
#                     ############
#                     #TOPIC: {topic}
#                     #STANCE: {stance}
#                     #ARGUMENTATIVE PARAGRAPH: 
#                     """+essay_segmented 
                    
#             else:#perf at the level of the whole essay
#                 prompt= """###ROLE### You are an Argument Annotator AI.
#                         ###OBJECTIVE### Given an essay, segmente it into argument component, identify each type of argument component: Major Claim, Claims, and Premises.
#                         ###ARGUMENT COMPONENTS DEFINITION###
#                         *Major Claim:
#                         -The author’s overarching stance on the topic.
#                         -Signaled by opinion markers (e.g. “I believe…,” “In my view…,” “It is clear that…”).
#                         -Appears in the introduction as a broad assertion and reappears in the conclusion to reinforce the position.
#                         *Claim:
#                         -it directly supports or attacks the Major Claim
#                         -A statement that needs support (a reason or evidence).
#                         -Often opens or closes a body paragraph, but may also appear mid-paragraph.
#                         -Each paragraph usually has one main claim; multiple claims may occur if different facets are addressed.
#                         *Premise:
#                         -A reason or justification that supports or refutes a claim (or another premise).
#                         -Always linked to a single claim or premise (never directly to the major claim).
#                         -Can be expressed in one sentence or across clauses.
#                         ###ANNOTATION RULES###
#                         -A Major Claim is never supported by Pemises directly.
#                         -Claims themselves are not Premises; they require premises for support.
#                         -Use logical context to determine the label:
#                             - If it supports the Major Claim, it's a Claim.
#                             - If it supports a Claim, it's a Premise.
#                         ###EXPECTED OUTPUT###
#                         - Extract each argument component and add its type: <Claim>, or <Premise> at the end.
#                         - Start by: "#OUTPUT:" and end it with "#END".
#                         ###EXAMPLE###
#                         #TOPIC:
#                         #ESSAY:

#                         Firstly , <AC> international tourism promotes many aspects of the destination country ’ s economy in order to serve various demands of tourists </AC> . <AC> Take Cambodia for example , a large number of visitors coming to visit the Angkowat ancient temple need services like restaurants , hotels , souvenir shops and other stores </AC> . <AC> These demands trigger related business in the surrounding settings which in turn create many jobs for local people improve infrastructure and living standard </AC> . Therefore <AC> tourism has clearly improved lives in the tourist country </AC> . </para-body>
#                         #OUTPUT: - international tourism not only causes tension but also leads to understanding between people from different culture <Position> 
#                         - most people will be trying to understand each other after they have conflict or debates <Claim>
#                         - that some behaviors of the tourists are not welcome in the local area <Claim> 
#                         -  some people leave the rubbish after visiting the attractions <Premise> 
#                         - those local residents have to clean the place frequently <Premise>
#                         - the new batch of tourists will have a tidy and neat environment <Premise> 
#                         -  tourists may offend the local people due to their different culture background <Premise>
#                         - Indians don ' t eat beef <Premise>
#                         - they worship cows <Premise>
#                         - if tourists want to respect the tradition , they will not order any beef in the local restaurant <Premise>
#                         - in order to avoid the conflicts between foreigners and locals , people are trying to understand different culture and find solutions <Claim>
#                         - ourists are given the brochures about the local traditions and customs before they visit the place <Premise>
#                         - the tour guide are willing to help tourists to understand the culture from other countries <Premise>
#                         - the possibility of the conflicts is reduced because the understanding between both parties <Premise> 
#                         - people are looking for the solution such as understanding each other while they encounter the conflicts caused by international tourism <Claim>
#                         - I think international tourism leads to both tension and understanding between people from different culture <Position> .#END
#                         ###ESSAY###

#                         """+essay_segmented 
#         else: 
#             raise ValueError('name_dataset not recognized')
#         #end if name_dataset =='aaec' or name_dataset =='own':
#     else:
#         # SEGMENTATION GIVEN_________________________________    
#         if name_dataset =='aaec':
#             prompt= """###ROLE### You are an Argument Annotator AI.
#                     ###OBJECTIVE### Your task is to label each argument component in a segmented essay. The possible labels are:
#                     - Major Claim
#                     - Claim
#                     - Premise
#                     ###ARGUMENT COMPONENTS DEFINITION###
#                     *Major Claim:
#                     -The author’s overall stance on the topic.
#                     -Signaled by opinion markers (e.g. “I believe…,” “In my view…,” “It is clear that…”).
#                     -Appears in the introduction as a broad assertion and reappears in the conclusion to reinforce the position.
#                     *Claim:
#                     -it directly supports or attacks the Major Claim
#                     -A statement that needs support (a reason or evidence).
#                     -Often opens or closes a body paragraph, but may also appear mid-paragraph.
#                     -Each paragraph usually has one main claim; multiple claims may occur if different facets are addressed.
#                     *Premise:
#                     -A reason or justification that supports or refutes a Claim (or another Premise).
#                     -Always linked to a single Claim or Premise (never directly to the Major Claim).
#                     -Can be expressed in one sentence or across clauses.
#                     ###ANNOTATION RULES###
#                     -A Major Claim is never supported by Pemises directly.
#                     -Claims themselves are not Premises; they require premises for support.
#                     -Use logical context to determine the label:
#                         - If it supports the Major Claim, it's a Claim.
#                         - If it supports a Claim, it's a Premise.
#                 ###EXPECTED OUTPUT###
#                 - Extract each argument component (indicated by <AC> and <\AC> )and add its type: <Position>, <Claim>, or <Premise> at the end.
#                 - Start by: "#OUTPUT:" and end it with "#END".
#                 ###EXAMPLE###
#                 #OUTPUT: - international tourism not only causes tension but also leads to understanding between people from different culture <Position> 
#                 - most people will be trying to understand each other after they have conflict or debates <Claim>
#                 - that some behaviors of the tourists are not welcome in the local area <Claim> 
#                 -  some people leave the rubbish after visiting the attractions <Premise> 
#                 - those local residents have to clean the place frequently <Premise>
#                 - the new batch of tourists will have a tidy and neat environment <Premise> 
#                 -  tourists may offend the local people due to their different culture background <Premise>
#                 - Indians don ' t eat beef <Premise>
#                 - they worship cows <Premise>
#                 - if tourists want to respect the tradition , they will not order any beef in the local restaurant <Premise>
#                 - in order to avoid the conflicts between foreigners and locals , people are trying to understand different culture and find solutions <Claim>
#                 - ourists are given the brochures about the local traditions and customs before they visit the place <Premise>
#                 - the tour guide are willing to help tourists to understand the culture from other countries <Premise>
#                 - the possibility of the conflicts is reduced because the understanding between both parties <Premise> 
#                 - people are looking for the solution such as understanding each other while they encounter the conflicts caused by international tourism <Claim>
#                 - I think international tourism leads to both tension and understanding between people from different culture <Position> .#END
#                 ###SEGMENTED ESSAY###
#                     """+essay_segmented 
               
#         else: 
            
#             raise ValueError('name_dataset not recognized')
#     #end if name_dataset =='aaec':

#     #POST PROC#######################################################################################
#     #remove extra spaces
#     prompt= ' '.join(prompt.split())
#     prompt= prompt.strip()
#     from UTILS.util_data import remove_extra_spaces
#     prompt = remove_extra_spaces(prompt)
#     if idx_essay ==0 and idx_repetition==0 and log is not None:
#         log('\nPrompt AM T____________________________________________________________________________________________________________________________\n'+prompt)
    
#     return prompt  

# def prompt_comp_T( essay_segmented,nb_shot,eg_list,name_dataset = 'aaec',task_ft_bool= False,log=None,idx_essay=None, perform_seg_bool = False,
#                            idx_repetition=None):
#     begin_n_end_label_bool = False
#     eg_prompt = prompt_compo_eg(nb_shot, eg_list)
#     if perform_seg_bool: 
#         #PERFORM SEGMENTATION_________________________________
#         if begin_n_end_label_bool: # AC and \AC
#             #AC AND \AC_________________________________
#             if name_dataset =='aaec' or name_dataset =='own':
#                 prompt= """###ROLE### You are an Argument Annotator AI.
#                         ###OBJECTIVE### Given an essay, segmente it into argument component, identify each type of argument component: Major Claim, Claims, and Premises.
#                         ###ARGUMENT COMPONENTS DEFINITION###
#                         *Major Claim:
#                         -The author’s overarching stance on the topic.
#                         -Signaled by opinion markers (e.g. “I believe…,” “In my view…,” “It is clear that…”).
#                         -Appears in the introduction as a broad assertion and reappears in the conclusion to reinforce the position.
#                         *Claim:
#                         -it directly supports or attacks the Major Claim
#                         -A statement that needs support (a reason or evidence).
#                         -Often opens or closes a body paragraph, but may also appear mid-paragraph.
#                         -Each paragraph usually has one main claim; multiple claims may occur if different facets are addressed.
#                         *Premise:
#                         -A reason or justification that supports or refutes a claim (or another premise).
#                         -Always linked to a single claim or premise (never directly to the major claim).
#                         -Can be expressed in one sentence or across clauses.
#                         ###ANNOTATION RULES###
#                         -A Major Claim is never supported by Pemises directly.
#                         -Claims themselves are not Premises; they require premises for support.
#                         -Use logical context to determine the label:
#                             - If it supports the Major Claim, it's a Claim.
#                             - If it supports a Claim, it's a Premise.
#                         ###EXPECTED OUTPUT###
#                         - Replicate the exact essay and add Position>, <Claim>, or <Premise> at the end of each argument component.
#                         - Start by: "#OUTPUT:" and end it with "#END".
#                         ###EXAMPLE###
#                         #OUTPUT: I agree with both opinions that international tourism not only causes tension but also leads to understanding between people from different culture <Position>, 
#                         because most people will be trying to understand each other after they have conflict or debates <Claim> .
#                         There is no doubt that some behaviors of the tourists are not welcome in the local area <Claim> . Firstly , some people leave the rubbish after visiting the attractions <Premise> . 
#                         Therefore ,  those local residents have to clean the place frequently <Premise> so that the new batch of tourists will have a tidy and neat environment <Premise> . 
#                         Moreover , tourists may offend the local people due to their different culture background <Premise> . For example , Indians don ' t eat beef <Premise> since they worship cows <Premise> .
#                         Thus , if tourists want to respect the tradition , they will not order any beef in the local restaurant <Premise> .
#                         On the other hand , in order to avoid the conflicts between foreigners and locals , people are trying to understand different culture and find solutions <Claim> . 
#                         For instance ,  tourists are given the brochures about the local traditions and customs before they visit the place <Premise> .
#                         Furthermore , the tour guide are willing to help tourists to understand the culture from other countries <Premise> .
#                         Thus , the possibility of the conflicts is reduced because the understanding between both parties <Premise> . 
#                         Obviously , people are looking for the solution such as understanding each other while they encounter the conflicts caused by international tourism <Claim> .
#                         Hence , I think international tourism leads to both tension and understanding between people from different culture <Position> .#END
#                         ## ESSAY###

#                         """+essay_segmented 
#             else: 
#                 raise ValueError('name_dataset not recognized')
#             #end if name_dataset =='aaec' or name_dataset =='own':
#         else: #begin_n_end_label_bool == False
#             # AC AT THE END ONLY_________________________________
#             if name_dataset =='aaec' or name_dataset =='own':
#                 prompt= """###ROLE### You are an Argument Annotator AI.
#                         ###OBJECTIVE### Given an essay, segmente it into argument component, identify each type of argument component: Major Claim, Claims, and Premises.
#                         ###ARGUMENT COMPONENTS DEFINITION###
#                         *Major Claim:
#                         -The author’s overarching stance on the topic.
#                         -Signaled by opinion markers (e.g. “I believe…,” “In my view…,” “It is clear that…”).
#                         -Appears in the introduction as a broad assertion and reappears in the conclusion to reinforce the position.
#                         *Claim:
#                         -it directly supports or attacks the Major Claim
#                         -A statement that needs support (a reason or evidence).
#                         -Often opens or closes a body paragraph, but may also appear mid-paragraph.
#                         -Each paragraph usually has one main claim; multiple claims may occur if different facets are addressed.
#                         *Premise:
#                         -A reason or justification that supports or refutes a claim (or another premise).
#                         -Always linked to a single claim or premise (never directly to the major claim).
#                         -Can be expressed in one sentence or across clauses.
#                         ###ANNOTATION RULES###
#                         -A Major Claim is never supported by Pemises directly.
#                         -Claims themselves are not Premises; they require premises for support.
#                         -Use logical context to determine the label:
#                             - If it supports the Major Claim, it's a Claim.
#                             - If it supports a Claim, it's a Premise.
#                         ###EXPECTED OUTPUT###
#                         - Replicate the exact essay and add Position>, <Claim>, or <Premise> at the end of each argument component.
#                         - Start by: "#OUTPUT:" and end it with "#END".
#                         ###EXAMPLE###
#                         #OUTPUT: I agree with both opinions that international tourism not only causes tension but also leads to understanding between people from different culture <Position>, 
#                         because most people will be trying to understand each other after they have conflict or debates <Claim> .
#                         There is no doubt that some behaviors of the tourists are not welcome in the local area <Claim> . Firstly , some people leave the rubbish after visiting the attractions <Premise> . 
#                         Therefore ,  those local residents have to clean the place frequently <Premise> so that the new batch of tourists will have a tidy and neat environment <Premise> . 
#                         Moreover , tourists may offend the local people due to their different culture background <Premise> . For example , Indians don ' t eat beef <Premise> since they worship cows <Premise> .
#                         Thus , if tourists want to respect the tradition , they will not order any beef in the local restaurant <Premise> .
#                         On the other hand , in order to avoid the conflicts between foreigners and locals , people are trying to understand different culture and find solutions <Claim> . 
#                         For instance ,  tourists are given the brochures about the local traditions and customs before they visit the place <Premise> .
#                         Furthermore , the tour guide are willing to help tourists to understand the culture from other countries <Premise> .
#                         Thus , the possibility of the conflicts is reduced because the understanding between both parties <Premise> . 
#                         Obviously , people are looking for the solution such as understanding each other while they encounter the conflicts caused by international tourism <Claim> .
#                         Hence , I think international tourism leads to both tension and understanding between people from different culture <Position> .#END
#                         ## ESSAY###"""+essay_segmented 
#     else: 
#         # SEGMENTATION GIVEN_________________________________    
#         if name_dataset =='aaec':
#             if begin_n_end_label_bool: # AC and \AC
#             #AC AND \AC_________________________________
#                 prompt= """###ROLE### You are an Argument Annotator AI.
#                         ###OBJECTIVE### Your task is to label each argument component in a segmented essay. The possible labels are:
#                         - Major Claim
#                         - Claim
#                         - Premise
#                         ###ARGUMENT COMPONENTS DEFINITION###
#                         *Major Claim:
#                         -The author’s overall stance on the topic.
#                         -Signaled by opinion markers (e.g. “I believe…,” “In my view…,” “It is clear that…”).
#                         -Appears in the introduction as a broad assertion and reappears in the conclusion to reinforce the position.
#                         *Claim:
#                         -it directly supports or attacks the Major Claim
#                         -A statement that needs support (a reason or evidence).
#                         -Often opens or closes a body paragraph, but may also appear mid-paragraph.
#                         -Each paragraph usually has one main claim; multiple claims may occur if different facets are addressed.
#                         *Premise:
#                         -A reason or justification that supports or refutes a Claim (or another Premise).
#                         -Always linked to a single Claim or Premise (never directly to the Major Claim).
#                         -Can be expressed in one sentence or across clauses.
#                         ###ANNOTATION RULES###
#                         -A Major Claim is never supported by Pemises directly.
#                         -Claims themselves are not Premises; they require premises for support.
#                         -Use logical context to determine the label:
#                             - If it supports the Major Claim, it's a Claim.
#                             - If it supports a Claim, it's a Premise.
#                         ###EXPECTED OUTPUT###
#                         -Replicate the exact essay and replace <AC> at the beginning of each argument component and <\AC> by the label of this argument component (either <Position>, <Claim>, or <Premise>)
#                         -Starts by: "#OUTPUT:" and ends it with "#END".
#                         ###EXAMPLE###
#                         #OUTPUT: I agree with both opinions that <Position> international tourism not only causes tension but also leads to understanding between people from different culture </Position>, 
#                         because <Claim> most people will be trying to understand each other after they have conflict or debates </Claim> .
#                         There is no doubt that <Claim> some behaviors of the tourists are not welcome in the local area </Claim> . Firstly , <Premise> some people leave the rubbish after visiting the attractions </Premise> . 
#                         Therefore , <Premise> those local residents have to clean the place frequently </Premise> so that <Premise> the new batch of tourists will have a tidy and neat environment </Premise> . 
#                         Moreover , <Premise> tourists may offend the local people due to their different culture background </Premise> . For example , <Premise> Indians don ' t eat beef </Premise> since <Premise> they worship cows </Premise> .
#                         Thus , <Premise> if tourists want to respect the tradition , they will not order any beef in the local restaurant </Premise> .
#                         On the other hand , <Claim> in order to avoid the conflicts between foreigners and locals , people are trying to understand different culture and find solutions </Claim> . 
#                         For instance , <Premise> tourists are given the brochures about the local traditions and customs before they visit the place </Premise> .
#                         Furthermore , <Premise> the tour guide are willing to help tourists to understand the culture from other countries </Premise> .
#                         Thus , <Premise> the possibility of the conflicts is reduced because the understanding between both parties </Premise> . 
#                         Obviously , <Claim> people are looking for the solution such as understanding each other while they encounter the conflicts caused by international tourism </Claim> .
#                         Hence , I think <Position> international tourism leads to both tension and understanding between people from different culture </Position> .#END
#                         ###SEGMENTED ESSAY###
#                         """+essay_segmented 
#             else: #begin_n_end_label_bool == False
#                 # AC AT THE END ONLY_________________________________
#                 prompt= """###ROLE### You are an Argument Annotator AI.
#                     ###OBJECTIVE### Your task is to label each argument component in a segmented essay. The possible labels are:
#                     - Major Claim
#                     - Claim
#                     - Premise
#                     ###ARGUMENT COMPONENTS DEFINITION###
#                     *Major Claim:
#                     -The author’s overall stance on the topic.
#                     -Signaled by opinion markers (e.g. “I believe…,” “In my view…,” “It is clear that…”).
#                     -Appears in the introduction as a broad assertion and reappears in the conclusion to reinforce the position.
#                     *Claim:
#                     -it directly supports or attacks the Major Claim
#                     -A statement that needs support (a reason or evidence).
#                     -Often opens or closes a body paragraph, but may also appear mid-paragraph.
#                     -Each paragraph usually has one main claim; multiple claims may occur if different facets are addressed.
#                     *Premise:
#                     -A reason or justification that supports or refutes a Claim (or another Premise).
#                     -Always linked to a single Claim or Premise (never directly to the Major Claim).
#                     -Can be expressed in one sentence or across clauses.
#                     ###ANNOTATION RULES###
#                     -A Major Claim is never supported by Pemises directly.
#                     -Claims themselves are not Premises; they require premises for support.
#                     -Use logical context to determine the label:
#                         - If it supports the Major Claim, it's a Claim.
#                         - If it supports a Claim, it's a Premise.
#                     ###EXPECTED OUTPUT###
#                     -Replicate the exact essay and replace <AC> at the end of each argument component by the label of this argument component (either <Position>, <Claim>, or <Premise>)
#                     -Starts by: "#OUTPUT:" and ends it with "#END".
#                     ###EXAMPLE###
#                          #OUTPUT: I agree with both opinions that international tourism not only causes tension but also leads to understanding between people from different culture <Position>, 
#                         because most people will be trying to understand each other after they have conflict or debates <Claim> .
#                         There is no doubt that some behaviors of the tourists are not welcome in the local area <Claim> . Firstly , some people leave the rubbish after visiting the attractions <Premise> . 
#                         Therefore ,  those local residents have to clean the place frequently <Premise> so that the new batch of tourists will have a tidy and neat environment <Premise> . 
#                         Moreover , tourists may offend the local people due to their different culture background <Premise> . For example , Indians don ' t eat beef <Premise> since they worship cows <Premise> .
#                         Thus , if tourists want to respect the tradition , they will not order any beef in the local restaurant <Premise> .
#                         On the other hand , in order to avoid the conflicts between foreigners and locals , people are trying to understand different culture and find solutions <Claim> . 
#                         For instance ,  tourists are given the brochures about the local traditions and customs before they visit the place <Premise> .
#                         Furthermore , the tour guide are willing to help tourists to understand the culture from other countries <Premise> .
#                         Thus , the possibility of the conflicts is reduced because the understanding between both parties <Premise> . 
#                         Obviously , people are looking for the solution such as understanding each other while they encounter the conflicts caused by international tourism <Claim> .
#                         Hence , I think international tourism leads to both tension and understanding between people from different culture <Position> .#END
#                         ###SEGMENTED ESSAY###
#                     """+essay_segmented 
#         else: 
            
#             raise ValueError('name_dataset not recognized')
#     #end if name_dataset =='aaec':

#     #POST PROC#######################################################################################
#     #remove extra spaces
#     prompt= ' '.join(prompt.split())
#     prompt= prompt.strip()
#     from UTILS.util_data import remove_extra_spaces
#     prompt = remove_extra_spaces(prompt)
#     if idx_essay ==0 and idx_repetition==0 and log is not None:
#         log('\nPrompt AM T____________________________________________________________________________________________________________________________\n'+prompt)
    
#     return prompt   

# def prompt_comp_Q( essay_segmented,nb_shot,eg_list,name_dataset = 'aaec',task_ft_bool= False,log=None,idx_essay=None, perform_seg_bool = False,
#                            idx_repetition=None):
#     eg_prompt = prompt_compo_eg(nb_shot, eg_list)
#     if perform_seg_bool: #perform segmentation
#         pass
#         # if name_dataset =='aaec' or name_dataset =='own':
#         #     prompt= """#ROLE: You are an Argument Annotator AI.
#         #           #OBJECTIVE: Given an essay, segmente it into argument assess their quality.
#         #             #QUALITY RATINGS:
#         #             Each component should be rated as <Ineffective>, or <Effective>.
#         #             #EXPECTED OUTPUT:
#         #             - replicate the exact essay and add at the beginning of each argument its quality (either Ineffective, or Effective)
#         #             - Start by: "#OUTPUT:" and end it with "#END".
#         #             #EXAMPLE:
#         #             #ESSAY: through cooperation, children can learn about interpersonal skills which are significant in the future life of all students 
#         #             What we acquired from team work is not only how to achieve the same goal with others but more importantly, how to get along with others
#         #             During the process of cooperation, children can learn about how to listen to opinions of others, how to communicate with others, how to think comprehensively, and even how to compromise with other team members when conflicts occurred 
#         #              All of these skills help them to get on well with other people and will benefit them for the whole life #END
#         #             #OUTPUT: <Effective> through cooperation, children can learn about interpersonal skills which are significant in the future life of all students 
#         #             # <Ineffective>  What we acquired from team work is not only how to achieve the same goal with others but more importantly, how to get along with others 
#         #             # <Effective> During the process of cooperation, children can learn about how to listen to opinions of others, how to communicate with others, how to think comprehensively, and even how to compromise with other team members when conflicts occurred 
#         #             # <Ineffective> All of these skills help them to get on well with other people and will benefit them for the whole life #END
#         #             """+essay_segmented 
#         # else: 
#         #     raise ValueError('name_dataset not recognized')
#         #end if name_dataset =='aaec' or name_dataset =='own':
#         #         1. Logical Cogency:
#         # - Local Acceptability: Are the premises rationally credible to the intended audience?
#         # - Local Relevance: Does the component contribute meaningfully to supporting its conclusion?
#         # - Local Sufficiency: Do the premises, together, provide enough support to draw the conclusion?

#         # 2. Rhetorical Effectiveness:
#         # - Clarity: Is the argument expressed clearly and understandably?
#         # - Appropriateness: Is the tone suitable for the topic and audience?
#         # - Arrangement: Are ideas presented in a logically ordered structure?
#         # - Credibility: Does the component enhance the author’s reliability?
#         # - Emotional Appeal: Does it appropriately engage emotions to increase persuasion?

#         # 3. Dialectical Reasonableness:
#         # - Global Acceptability: Is the argument as a whole likely to be accepted by the audience?
#         # - Global Relevance: Does it contribute to resolving the broader issue?
#         # - Global Sufficiency: Does it address or pre-empt counterarguments adequately?

#         # 4. Overall Assessment: This is not a simple average of dimensions, but a holistic judgment. Components that perform well across most of the dimensions above should be rated <Effective>. Otherwise, rate them <Ineffective>.

#         # Each category gets its own "Effective" or "Ineffective" label, based on a reasoned synthesis of its subcriteria.

#     else: #segmentation is given        
#         if name_dataset =='aaec' or name_dataset =='own':
#             prompt= """####ROLE### You are an Argument Annotator AI.
#                     ###OBJECTIVE### Given a segmented essay with labeled argument components (Major Claim, Claims, and Premises), assess the quality of each argument component.
#                     ###QUALITY RATINGS###
#                     For each argument component (Major Claim, Claims, Premises), assign a quality rating of either <Effective> or <Ineffective>.
#                     ###EXPECTED OUTPUT###
#                     - Replicate the exact essay.
#                     - At the beginning of each argument component, prepend its quality rating (either <Effective> or <Ineffective>).
#                     - Format the output by starting with "#OUTPUT:" and ending with "#END."
#                     ###EXAMPLE###
#                     EXAMPLE ESSAY: <Claim> through cooperation, children can learn about interpersonal skills which are significant in the future life of all students <Premise>
#                     What we acquired from team work is not only how to achieve the same goal with others but more importantly, how to get along with others <Premise> 
#                     During the process of cooperation, children can learn about how to listen to opinions of others, how to communicate with others, how to think comprehensively, and even how to compromise with other team members when conflicts occurred 
#                     <Premise> All of these skills help them to get on well with other people and will benefit them for the whole life.
#                     #OUTPUT: <Effective> through cooperation, children can learn about interpersonal skills which are significant in the future life of all students 
#                     <Ineffective>  What we acquired from team work is not only how to achieve the same goal with others but more importantly, how to get along with others 
#                     <Effective> During the process of cooperation, children can learn about how to listen to opinions of others, how to communicate with others, how to think comprehensively, and even how to compromise with other team members when conflicts occurred 
#                     <Ineffective> All of these skills help them to get on well with other people and will benefit them for the whole life #END
#                     ##ESSAY###"""+essay_segmented 
#         else: 
#             raise ValueError('name_dataset not recognized')
#     #end if name_dataset =='aaec':

#     #POST PROC
#     #remove extra spaces
#     prompt= ' '.join(prompt.split())
#     from UTILS.util_data import remove_extra_spaces
#     prompt = remove_extra_spaces(prompt)
#     if idx_essay ==0 and idx_repetition==0 and log is not None:
#         log('\nPrompt AM Q____________________________________________________________________________________________________________________________\n'+prompt)
    
#     return prompt   

# def prompt_comp_T_Q( essay_segmented,nb_shot,eg_list,name_dataset = 'aaec',perform_seg_bool = False,task_ft_bool= False,log=None,idx_essay=None, 
#                            idx_repetition=None):
#     eg_prompt = prompt_compo_eg(nb_shot, eg_list)
#     if perform_seg_bool: #perform segmentation also
#         if name_dataset =='aaec' or name_dataset =='own':
#             prompt= """#ROLE: You are an Argument Annotator AI.
#                     #OBJECTIVE: Given an essay, segmente it into argument, identify each type of argument: Major Claim, Claims, and Premises and assess their quality.
#                     *Major Claim:
#                     -The author’s overarching stance on the topic.
#                     -Signaled by opinion markers (e.g. “I believe…,” “In my view…,” “It is clear that…”).
#                     -Appears in the introduction as a broad assertion and reappears in the conclusion to reinforce the position.
#                     *Claim:
#                     -it directly supports or attacks the Major Claim
#                     -A statement that needs support (a reason or evidence).
#                     -Often opens or closes a body paragraph, but may also appear mid-paragraph.
#                     -Each paragraph usually has one main claim; multiple claims may occur if different facets are addressed.
#                     *Premise:
#                     -A reason or justification that supports or refutes a claim (or another premise).
#                     -Always linked to a single claim or premise (never directly to the major claim).
#                     -Can be expressed in one sentence or across clauses.
#                     #ANNOTATION RULES:
#                     -Major Claim is never supported by premises directly.
#                     -Claims themselves are not premises; they require premises for support.
#                     -Use logical context to decide whether a segment is advancing the Major Claim (→ Claim) or backing up a Claim (→ Premise).
#                     #QUALITY RATINGS:
#                     Each component should be rated as <Ineffective>, or <Effective>.
#                     #EXPECTED OUTPUT:
#                     - give your advice on the qualilty of the essay and how to improve it
#                     - replicate the exact essay and add at the beginning of each argument its type (either Position, Claim, or Premise) and its quality (either Ineffective, or Effective)
#                     - Start your advice by: #ADIVCE the annotated text by: "#OUTPUT:" and end it with "#END".
#                     #EXAMPLE:
#                     #ADVICE: The essay would benefit from more specific examples and elaboration on how cooperation builds interpersonal skills. Consider replacing general statements with vivid scenarios or research-based evidence to make the argument more convincing.
#                     #OUTPUT <Claim, Effective> through cooperation, children can learn about interpersonal skills which are significant in the future life of all students <Premise, Inefficient>  What we acquired from team work is not only how to achieve the same goal with others but more importantly, how to get along with others <Premise, Effective> During the process of cooperation, children can learn about how to listen to opinions of others, how to communicate with others, how to think comprehensively, and even how to compromise with other team members when conflicts occurred <Premise, Ineffective> All of these skills help them to get on well with other people and will benefit them for the whole life #END
#                     #ESSAY: 
#                     """+essay_segmented 
#         else: 
#             raise ValueError('name_dataset not recognized')
            
#     else:  
#         if name_dataset =='aaec' or name_dataset =='own':
#             prompt= """#ROLE: You are an Argument Annotator AI.
#                     #OBJECTIVE: Given a segmented essay, identify its type of argument: Major Claim, Claims, and Premises and assess their quality.
#                     *Major Claim:
#                     -The author’s overarching stance on the topic.
#                     -Signaled by opinion markers (e.g. “I believe…,” “In my view…,” “It is clear that…”).
#                     -Appears in the introduction as a broad assertion and reappears in the conclusion to reinforce the position.
#                     *Claim:
#                     -it directly supports or attacks the Major Claim
#                     -A statement that needs support (a reason or evidence).
#                     -Often opens or closes a body paragraph, but may also appear mid-paragraph.
#                     -Each paragraph usually has one main claim; multiple claims may occur if different facets are addressed.
#                     *Premise:
#                     -A reason or justification that supports or refutes a claim (or another premise).
#                     -Always linked to a single claim or premise (never directly to the major claim).
#                     -Can be expressed in one sentence or across clauses.
#                     #ANNOTATION RULES:
#                     -Major Claim is never supported by premises directly.
#                     -Claims themselves are not premises; they require premises for support.
#                     -Use logical context to decide whether a segment is advancing the Major Claim (→ Claim) or backing up a Claim (→ Premise).
#                     #QUALITY RATINGS:
#                     Each component should be rated as <Ineffective>, or <Effective>.
#                     #EXPECTED OUTPUT:
#                     - give your advice on the qualilty of the essay and how to improve it
#                     - replicate the exact essay and just replace <AC>  by its type (either Position, Claim, or Premise) and its quality (either Ineffective, or Effective)
#                     - Start your advice by: #ADIVCE the annotated text by: "#OUTPUT:" and end it with "#END".
#                     #EXAMPLE:
#                     #ADVICE: The essay would benefit from more specific examples and elaboration on how cooperation builds interpersonal skills. Consider replacing general statements with vivid scenarios or research-based evidence to make the argument more convincing.
#                     #OUTPUT <Claim, Effective> through cooperation, children can learn about interpersonal skills which are significant in the future life of all students <Premise, Inefficient>  What we acquired from team work is not only how to achieve the same goal with others but more importantly, how to get along with others <Premise, Effective> During the process of cooperation, children can learn about how to listen to opinions of others, how to communicate with others, how to think comprehensively, and even how to compromise with other team members when conflicts occurred <Premise, Ineffective> All of these skills help them to get on well with other people and will benefit them for the whole life #END
#                     #ESSAY: 
#                     """+essay_segmented 
#                     #without advice
#             prompt= """#ROLE: You are an Argument Annotator AI.
#                     #OBJECTIVE: Given a segmented essay, identify its type of argument: Major Claim, Claims, and Premises and assess their quality.
#                     *Major Claim:
#                     -The author’s overarching stance on the topic.
#                     -Signaled by opinion markers (e.g. “I believe…,” “In my view…,” “It is clear that…”).
#                     -Appears in the introduction as a broad assertion and reappears in the conclusion to reinforce the position.
#                     *Claim:
#                     -it directly supports or attacks the Major Claim
#                     -A statement that needs support (a reason or evidence).
#                     -Often opens or closes a body paragraph, but may also appear mid-paragraph.
#                     -Each paragraph usually has one main claim; multiple claims may occur if different facets are addressed.
#                     *Premise:
#                     -A reason or justification that supports or refutes a claim (or another premise).
#                     -Always linked to a single claim or premise (never directly to the major claim).
#                     -Can be expressed in one sentence or across clauses.
#                     #ANNOTATION RULES:
#                     -Major Claim is never supported by premises directly.
#                     -Claims themselves are not premises; they require premises for support.
#                     -Use logical context to decide whether a segment is advancing the Major Claim (→ Claim) or backing up a Claim (→ Premise).
#                     #QUALITY RATINGS:
#                     Each component should be rated as <Ineffective>, or <Effective>.
#                     #EXPECTED OUTPUT:
#                     - replicate the exact essay and just replace <AC>  by its type (either Position, Claim, or Premise) and its quality (either Ineffective, or Effective)
#                     - Start by: "#OUTPUT:" and end with "#END".
#                     #EXAMPLE:
#                     #OUTPUT <Claim, Effective> through cooperation, children can learn about interpersonal skills which are significant in the future life of all students <Premise, Inefficient>  What we acquired from team work is not only how to achieve the same goal with others but more importantly, how to get along with others <Premise, Effective> During the process of cooperation, children can learn about how to listen to opinions of others, how to communicate with others, how to think comprehensively, and even how to compromise with other team members when conflicts occurred <Premise, Ineffective> All of these skills help them to get on well with other people and will benefit them for the whole life #END
#                     #ESSAY: 
#                     """+essay_segmented 
#         else: 
#             raise ValueError('name_dataset not recognized')
#     #end if name_dataset =='aaec':

#     #POST PROC#
#     #remove extra spaces
#     prompt= ' '.join(prompt.split())
#     from UTILS.util_data import remove_extra_spaces
#     prompt = remove_extra_spaces(prompt)
#     if idx_essay ==0 and idx_repetition==0 and log is not None:
#         log('\nPrompt AM T Q____________________________________________________________________________________________________________________________\n'+prompt)

#     return prompt 
    
# def prompt_comp_L( essay_segmented,nb_shot,eg_list,name_dataset = 'aaec',task_ft_bool= False,log=None,idx_essay=None, 
#                            idx_repetition=None):
#     eg_prompt = prompt_compo_eg(nb_shot, eg_list)
    
#     if name_dataset =='aaec':
    
#         prompt= """#ROLE: You are an Argument Annotator AI.  OBJECTIVE: Analyze a segmented essay and determine the most direct support relationships among its argument components. 
#             #INPUT: The essay text, in which:
#             -The subject of the essay is wrapped in <prompt> </prompt>. 
#             -Major claims are wrapped in <Position> </Position>.
#             -Supporting arguments components are wrapped in <AC> </AC>
#             #TASK: For each <AC> component, identify which unique other component it supports. Starts your final response by : "#OUTPUT:" and ends it with "#END".
#             # #EXAMPLE:
#             # #OUTPUT:  <AC>through cooperation, children can learn about interpersonal skills which are significant in the future life of all students </AC> <Support> we should attach more importance to cooperation during primary education
#             # <AC>What we acquired from team work is not only how to achieve the same goal with others but more importantly , how to get along with others </AC> <Support> through cooperation, children can learn about interpersonal skills which are significant in the future life of all students.
#             # <AC>During the process of cooperation , children can learn about how to listen to opinions of others , how to communicate with others , how to think comprehensively , and even how to compromise with other team members when conflicts occurred </AC> <Support> through cooperation, children can learn about interpersonal skills which are significant in the future life of all students
#             # <AC>All of these skills help them to get on well with other people and will benefit them for the whole life</AC> <Support> through cooperation, children can learn about interpersonal skills which are significant in the future life of all students
#             # <AC>the significance of competition is that how to become more excellence to gain the victory </AC> <Support> competition makes the society more effective
#             # <AC>competition makes the society more effective</AC> <Support> we should attach more importance to cooperation during primary education
#             # <AC>when we consider about the question that how to win the game , we always find that we need the cooperation</AC> <Support> without the cooperation , there would be no victory of competition
#             # <AC>Take Olympic games which is a form of competition for instance , it is hard to imagine how an athlete could win the game without the training of his or her coach , and the help of other professional staffs such as the people who take care of his diet , and those who are in charge of the medical care</AC> <Support> without the cooperation , there would be no victory of competition
#             # <AC>without the cooperation , there would be no victory of competition </AC> <Support> we should attach more importance to cooperation during primary education" #END
#             # #ESSAY """+essay_segmented 
#     else: 
#         raise ValueError('name_dataset not recognized')
#     #end if name_dataset =='aaec':

#     #POST PROC
#     #remove extra spaces
#     prompt= ' '.join(prompt.split())
#     from UTILS.util_data import remove_extra_spaces
#     prompt = remove_extra_spaces(prompt)
#     if idx_essay ==0 and idx_repetition==0 and log is not None:
#         log('\nPrompt AM L____________________________________________________________________________________________________________________________\n'+prompt)

#     return prompt   

    
# ############################################################################ SQ QUESTION GENERATION #######################################################################################
# ###########################################################################################################################################################################################

# def prompt_compo_G(essay_segmented,nb_questions, nb_shot=0, eg_list=[],topic = None,log=None,idx_essay=None, idx_repetition=None):
#     eg_prompt = prompt_compo_eg(nb_shot, eg_list)
#     prompt_query =f"""

# #QUERY:
#     You are a very strict critical and sceptical judge. List {nb_questions} critical questions that should be raised before accepting the arguments in the given essay. Critical questions are the set of enquiries that should be asked in order to judge if an argument is good or fallacious by unmasking the assumptions held by the premises of the argument.
#             Give one question per line. Make the questions simple, and do not give any explanation regarding why the question is relevant.""" 

#     prompt = eg_prompt +\
#         """\n#ESSAY:\n""" + essay_segmented + """\n""" + prompt_query #+ outputrequirement
        
#     #remove extra spaces
#     prompt.replace('\n', ' ') 
#     prompt= ' '.join(prompt.split())
#     from UTILS.util_data import remove_extra_spaces
#     prompt = remove_extra_spaces(prompt)
#     if idx_essay ==0 and idx_repetition==0 and log is not None:
#         log('\nPrompt quest____________________________________________________________________________________________________________________________\n'+prompt)
        
#     return prompt 

# def prompt_compo_C(essay_segmented,questions,select_best = True, nb_shot=0, eg_list=[],task = None,topic = None,log=None,idx_essay=None, idx_repetition=None,sch_list =None):
        
#     #set few shot
#     eg_prompt = prompt_compo_eg(nb_shot, eg_list)

#     sch_def = pd.read_csv('./DATA/proc/sq/sch_def.csv')
#     if 'H' in  task and 'E' in  task:
#         template_type = 'papercq_template'
#     elif 'H' in  task:
#         template_type = 'cq_template'
#     elif 'E' in  task:
#         template_type = 'paper_template'
        
#     if 'G_C' in task:
#         # set query: ask for 3 best, or 3 random/ less good
#         prompt_query =f""" You are a critical judge.  Critical questions are the set of enquiries that should be asked in order to judge if an argument is good or fallacious by unmasking the assumptions held by the premises of the argument.
#         I gave you an essay segmented into arguments, along with the type of each argument (major claim, claim, premise) and the quality of each argument.  Select the best critical question among this list that should be raised before accepting the arguments in the essay. Give one question per line, and do not give any explanation regarding why the question is relevant."""
#         prompt = eg_prompt +\
#             """\n#SEGMENTED ESSAY:\n""" + essay_segmented +"""\n #QUESTIONS\n"""+ questions + """ \n#QUERY: \n""" + prompt_query #+ outputrequirement 
#     else:    
#         sch_prompt = ''
#         for i_sch in range(len(sch_list)):
#             sch_raw = sch_def.loc[sch_def['sch_id'] == sch_list[i_sch]]
#             sch_prompt += f"{sch_raw['name'].values[0]}: {sch_raw['def'].values[0]} TEMPLATES OF CRITICAL QUESTIONS: {sch_raw[f'{template_type}'].values[0]}"
    
#         prompt_query =f""" You are a critical judge. #ARGUMENTATION SCHEMES: Argumentation schemes are stereotypical patterns of inference that capture common types of defeasible arguments, i.e. arguments that are plausible but open to rebuttal. Each scheme represents a form of reasoning with typical premises and a conclusion. Here are the argumentation schemes present in the essay along with their definitions and template of critical questions:
#         {sch_prompt}  Critical questions are the set of enquiries that should be asked in order to judge if an argument is good or fallacious by unmasking the assumptions held by the premises of the argument.
#         """
#         prompt =  prompt_query +"""\n#ESSAY:\n""" + essay_segmented +"""\n #QUESTIONS\n"""+ questions +   """#QUERY: Select the 3 best critical questions among this list that should be raised before accepting the arguments in the essay.
#         If some questions are redundant, theses questions must be important: select the most relevant one.
#         Give one question per line, and do not give any explanation regarding why the question is relevant. """#+ outputrequirement

    
#         # prompt="""\n#ESSAY:\n""" + essay_segmented +"""\n #QUESTIONS\n"""+ questions +   """#QUERY: Select the 3 best critical questions among this list that should be raised before accepting the arguments in the essay.
#         #     If some questions are redundant, theses questions must be important: select the most relevant one.
#         #     Give one question per line, and do not give any explanation regarding why the question is relevant."""
#         #remove extra spaces
#         prompt.replace('\n', ' ') 
#         prompt= ' '.join(prompt.split())
#         prompt = remove_extra_spaces(prompt)
#         if idx_essay ==0 and idx_repetition==0 and log is not None:
#             log('\n selec quest:\n'+prompt)
            
#         return prompt 
    

# def prompt_question_sch(essay_segmented,nb_questions,sch_list =None, nb_shot=0, eg_list=[],topic = None,log=None,idx_essay=None, idx_repetition=None,task ='H'):
#     eg_prompt = prompt_compo_eg(nb_shot, eg_list)
#     sch_def = pd.read_csv('./DATA/proc/sq/sch_def.csv')
#     if 'H' in  task and 'E' in  task:
#         template_type = 'papercq_template'
#     elif 'H' in  task:
#         template_type = 'cq_template'
#     elif 'E' in  task:
#         template_type = 'paper_template'
        
#     sch_prompt = ''
#     for i_sch in range(len(sch_list)):
#         sch_raw = sch_def.loc[sch_def['sch_id'] == sch_list[i_sch]]
#         sch_prompt += f"{sch_raw['name'].values[0]}: {sch_raw['def'].values[0]} TEMPLATES OF CRITICAL QUESTIONS: {sch_raw[f'{template_type}'].values[0]}"
#     prompt_query =f""" You are a very strict critical and sceptical judge.
#     # ARGUMENTATION SCHEMES: Argumentation schemes are stereotypical patterns of inference that capture common types of defeasible arguments, i.e. arguments that are plausible but open to rebuttal. Each scheme represents a form of reasoning with typical premises and a conclusion. Here are the argumentation schemes present in the essay along with their definitions and template of critical questions:
#     {sch_prompt}
#     #QUERY: 
#     Use the provided scheme and their template of critical questions to generate {nb_questions} critical questions to evaluate the arguments in the given essay. Critical questions are inquiries designed to assess the strength or fallibility of an argument by revealing assumptions in its premises.
#     List one question per line. Keep questions simple and direct, without explaining their relevance""" 
    
#     # prompt_query =f""" You are a very strict critical and sceptical judge.
#     # # ARGUMENTATION SCHEMES: Argumentation schemes are stereotypical patterns of inference that capture common types of defeasible arguments, i.e. arguments that are plausible but open to rebuttal. Each scheme represents a form of reasoning with typical premises and a conclusion. Here is the argumentation scheme present in the essay along with its definition and template of critical questions:
#     # {sch_prompt}
#     # #QUERY: 
#     # Use the provided scheme and its template of critical questions to generate {nb_questions} critical questions to evaluate the arguments in the given essay. Critical questions are inquiries designed to assess the strength or fallibility of an argument by revealing assumptions in its premises.
#     # List one question per line. Keep questions simple and direct, without explaining their relevance""" 

#     prompt = eg_prompt +\
#         """\n#ESSAY:\n""" + essay_segmented + """\n""" + prompt_query #+ outputrequirement
        
#     #remove extra spaces
#     prompt.replace('\n', ' ') 
#     prompt= ' '.join(prompt.split())

#     if idx_essay ==0 and idx_repetition==0 and log is not None:
#         log('\nPrompt quest____________________________________________________________________________________________________________________________\n'+prompt)
        
#     return prompt 
    

# ############################################################################ FINAL  #######################################################################################
# ###########################################################################################################################################################################################
# def prompt_final_output(essay_segmented,idx_essay,
#                                  idx_repetition,log,sq, input,kind_convo):
#     if input.chat_history == {}:
#         history = ''
#     else:   
#         history = pprint.pformat(input.chat_history)
    
#     if kind_convo =="F":
#         prompt =f"""t
#         ###ROLE### You are a strict Socratic philosopher.
#         ###QUERY### Your goal is to help the student by asking critical questions that will help them to improve their essay.
#         ###ESSAY SUBJECT###""" + input.question_essay + \
#         """ ### Here is the essay that has been annotated with the type of argument component, Major Claim, Claims, and Premises, defined as follows:
#                     *Major Claim:
#                     -The author’s overarching stance on the topic.
#                     -Signaled by opinion markers (e.g. “I believe…,” “In my view…,” “It is clear that…”).
#                     -Appears in the introduction as a broad assertion and reappears in the conclusion to reinforce the position.
#                     *Claim:
#                     -it directly supports or attacks the Major Claim
#                     -A statement that needs support (a reason or evidence).
#                     -Often opens or closes a body paragraph, but may also appear mid-paragraph.
#                     -Each paragraph usually has one main claim; multiple claims may occur if different facets are addressed.
#                     *Premise:
#                     -A reason or justification that supports or refutes a claim (or another premise).
#                     -Always linked to a single claim or premise (never directly to the major claim).
#                     -Can be expressed in one sentence or across clauses.
#                     and its their quality: effective, or ineffective
#         \n ANNOTATED ESSAY###\n""" + essay_segmented + """\n""" + "###CONVERSATION HISTORY###"+history +\
#         " ###POTENTIAL CRITICAL QUESTIONS###" +sq + \
#         """###TASK: (1) Give the student a feedback on the quality of their essay (clarity, accuracy, precision, significance, relevance, logical validity,completeness).
#                     (2) Ask the student the most relevant question, be helpful. Start with #OUTPUT: and ends with #END."""
#     else:   #U
#         prompt_query =f"""
#         #QUERY:
#         You are a strict Socratic philosopher. Your goal is to help the student improving their essay.  """

#         prompt = prompt_query + """\n #ANNOTATED ESSAY:\n""" + essay_segmented + """\n""" + "#CONVERSATION HISTORY:"+history + \
#             """ #TASK: Answer the response of the student: (1) give them a very short feedback on the quality of their response ( eg clarity, accuracy, precision, significance, relevance, logical validity,completeness). 
#              (2) guide them to integrate their response in their essay. 
#             #INSTRUCTION:You must follow up with the conversation to guide them toward improving the essay: be coherent.
#             Use the socratic method. Be short and specific. Start with #OUTPUT: and ends with #END.""" #+ outputrequirement
                 
#     #remove extra spaces
#     prompt.replace('\n', ' ') 
#     prompt= ' '.join(prompt.split())

#     if idx_essay ==0 and idx_repetition==0 and log is not None:
#         log('\nPrompt final output____________________________________________________________________________________________________________________________\n'+prompt)
        
#     return prompt     
