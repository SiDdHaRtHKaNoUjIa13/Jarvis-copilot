
from groq import Groq
from json import load, dump
import datetime
from dotenv import dotenv_values
import requests 

env_vars = dotenv_values(".env")

# retrive specific environment variables for username , assistant name , and api key. .

Username = env_vars.get('Username')
Assistantname = env_vars.get("Assistantname")
GroqAPIKey = env_vars.get("GroqAPIKey")

# inititalize the groq client using the providede api key 

client = Groq(api_key = GroqAPIKey)

messages = []

System = f"""Hello, I am {Username}, You are a very accurate and advanced AI chatbot named {Assistantname} which also has real-time up-to-date information from the internet.
*** Do not tell time until I ask, do not talk too much, just answer the question.***
*** Reply in only English, even if the question is in Hindi, reply in English.***
*** Do not provide notes in the output, just answer the question and never mention your training data. ***
"""


# a list of system instructions for the chatbot

SystemChatBot = [
    {"role" : "system", "content" : System}
]


# attempt to load the chat log from the JSON File IF EXSISTS 

try:
    with open(r"Data\Chatlog.json","r") as f:
        messages = load(f) #load existing messages from chatlog 
except:
    with open(r"Data\ChatLog.json","w") as f:
        dump([],f)

# the above code will be benfecial for the saving our previosus chat 


# function for realtime data and time information

def RealTimeInformation():
    current_date_time =datetime.datetime.now()
    day = current_date_time.strftime("%A")
    date = current_date_time.strftime("%d")
    month = current_date_time.strftime("%B")
    year = current_date_time.strftime("%Y")
    hour = current_date_time.strftime("%H")
    minute = current_date_time.strftime("%M")
    second =  current_date_time.strftime("%S")

    # format the information into a string 
    data = f"Please use this real-time informatioin if needed,\n"
    data += f"Day: {day}\nDate: {date}\nMonth:{month}\nYear: {year}\n"
    data += f"Time:{hour} hours :{minute} minutes:{second}seconds.\n"
    return data 

# function to modify the chatbot's response for better formatiing 

def AnswerModifier(Answer):
    lines = Answer.split('\n')  #split responses into line
    non_empty_lines = [line for line in lines if line.strip()]  #remove empty lines 
    modified_answer ='\n'.join(non_empty_lines)
    return modified_answer


# main chatbot function to handle user queries 

def ChatBot(Query):
    """This function sends the user's query to the chatbot and returns the AI's response. """

    try: 
        # load existing chat log from json fule 
        with open(r"Data\ChatLog.json","r") as f:
            messages = load(f)
        
        messages.append({"role":"user","content": f"{Query}"})

        # make a request to Groq API for a response 

        completion = client.chat.completions.create(
            model = "llama-3.3-70b-versatile",
            messages = SystemChatBot + [{"role":"system","content": RealTimeInformation()}]+messages,
            max_tokens =1024,
            temperature=0.7, #response randomness
            top_p=1,
            stream=True,
            stop=None

        )

        Answer= "" 

        for chunk in completion:
            if chunk.choices[0].delta.content:
                Answer += chunk.choices[0].delta.content
        Answer = Answer.replace("</s>","")

        messages.append({"role": "assistant","content": Answer})

        # save the updated chatog to the json dile 

        with open(r"Data\ChatLog.json","w") as f:
            dump(messages,f,indent =4)

        # return the formatted response

        return AnswerModifier (Answer = Answer)
    
    except Exception as e:
        print(f"Error:{e}")
        with open(r"Data\ChatLog","w") as f:
            dump([],f,indent=4)
        return ChatBot(Query)   
    

if __name__ =="__main__":
    while True:
        user_input = input("Enter Your Question :")
        print(ChatBot(user_input))
    




    



