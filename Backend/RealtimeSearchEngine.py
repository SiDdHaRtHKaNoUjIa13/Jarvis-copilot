from googlesearch import search
from groq import Groq
from json import load,dump
import datetime
from dotenv import dotenv_values

env_vars = dotenv_values(".env")

Username = env_vars.get("Username")
Assistantname = env_vars.get("Assistantname")
GroqAPIKey = env_vars.get("GroqAPIKey")

client =  Groq(api_key = GroqAPIKey)

# define system instructions for the system

System = f"""Hello, I am {Username}, You are a very accurate and advanced AI chatbot named {Assistantname} which has real-time up-to-date information from the internet.
*** Provide Answers In a Professional Way, make sure to add full stops, commas, question marks, and use proper grammar.***
*** Just answer the question from the provided data in a professional way. ***"""


try:
    with open(r"Data\ChatLog.json","r") as f:
        messages = load(f)
except:
    with open(r"Data\ChatLogs.json","w") as f:
        dump([],f)


def GoogleSearch(query):
    results = list(search(query,advanced = True,num_results =5))
    Answer = f"The search results for '{query}' are :\n[start]\n"

    for i in results:
        Answer += f"Title:{i.title}\nDescription:{i.description}\n\n"

    Answer += "[end]"
    return Answer

# function to clean up the answet by removing empty lines 

def AnswerModifier(Answer):
    lines = Answer.split('\n')  #split responses into line
    non_empty_lines = [line for line in lines if line.strip()]  #remove empty lines 
    modified_answer ='\n'.join(non_empty_lines)
    return modified_answer

# predefined chatbot conversation system message and an unital uder message 
SystemChatBot = [
    {"role" : "system", "content" : System},
    {"role" : "user", "content" : "Hi"},
    {"role" : "assistant", "content" : "Hello,how can I help you?"}
]


# real-t ime information as per current time
def Information():
    data=""
    current_date_time =datetime.datetime.now()
    day = current_date_time.strftime("%A")
    date = current_date_time.strftime("%d")
    month = current_date_time.strftime("%B")
    year = current_date_time.strftime("%Y")
    hour = current_date_time.strftime("%H")
    minute = current_date_time.strftime("%M")
    second =  current_date_time.strftime("%S")

    data += f"Use This Real-Time Information if needed :\n"
    data += f"Day:{day}\n"
    data += f"Date:{date}\n"
    data += f"Month:{month}\n"
    data += f"Year:{year}\n"
    data += f"Time:{hour} hours, {minute} minutes,{second} seconds.\n"
    return data

# Function to handle real time search and response generation 

def RealtimeSearchEngine(prompt):
    global SystemChatBot,messages

    # load the chat log from JSON File
    with open(r"Data\ChatLog.json","r") as f:
        messages = load(f)
    messages.append({"role":"user","content": f"{prompt}"})

    # Add google search reslut to the system chatbot messages 

    SystemChatBot.append({"role":"system","content": GoogleSearch(prompt)})
    # generate the response using the groq client 

    completion = client.chat.completions.create(
            model = "llama3-70b-8192", #AI model to use
            messages = SystemChatBot + [{"role":"system","content": Information()}]+messages,
            max_tokens =2048,
            temperature=0.7, #response randomness
            top_p=1,
            stream=True,
            stop=None

        )
    
    Answer =""

    # concatenate the response chinks from the streaming output

    for chunk in completion:
        if chunk.choices[0].delta.content:
            Answer += chunk.choices[0].delta.content

    # clean up the response

    Answer = Answer.strip().replace("</s>","")
    messages.append({"role" : "assistant","content":Answer})

    # save the updated chat log back to the json file 

    with open(r"Data\ChatLog.json","w") as f:
        dump(messages,f,indent=4)

    # remove the most recent system message from the chatbot conversation 

    SystemChatBot.pop()
    return AnswerModifier(Answer=Answer)


if __name__=="__main__":
    while True:
        prompt = input("Enter your query :")
        print(RealtimeSearchEngine(prompt))
