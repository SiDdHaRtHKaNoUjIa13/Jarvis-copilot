import pygame  #handling audio layback 
import random   #genetaing random choice 
import asyncio  #import asncio for asyncronized opertaion 
import edge_tts    #  text tp s[eech functionality 
import os     
from dotenv import dotenv_values 

env_vars = dotenv_values(".env")
AssistantVoice = env_vars.get("AssistantVoice")

# convet text to audio file 

async def TextToAudioFile(text) -> None:
    file_path = r"Data\speech.mp3"

    if os.path.exists(file_path):  #check if file exixsts 
        os.remove(file_path)  #remove to avoid overwriting wrros

    # creating the commuticate object ot generate speech
    communicate = edge_tts.Communicate(text,AssistantVoice,pitch='+5Hz',rate='+13%')
    await communicate.save(r"Data\speech.mp3")

    # function to manahage text to speech 

def TTS(Text, func=lambda r=None: True):
    while True:
        try:
            asyncio.run(TextToAudioFile(Text))

            pygame.mixer.init()

            pygame.mixer.music.load(r"Data\speech.mp3")
            pygame.mixer.music.play()

            clock = pygame.time.Clock()

            while pygame.mixer.music.get_busy():
                if not func():
                    break
                clock.tick(10)

            return True
        except Exception as e:
            print(f"Error in TTS : {e}")

        finally:
            try:
                func(False)
                pygame.mixer.music.stop()
                pygame.mixer.quit()
            except Exception as e:
                print(f"Error in finally block: {e}")

# function to manage text to speech with additional responses for a long text 
def TextToSpeech(Text,func=lambda r=None:True):

    Data = str(Text).split(".")

    responses = [
        "The rest of the result has been printed to the chat screen, kindly check it out sir.",
        "The rest of the text is now on the chat screen, sir, please check it.",
        "You can see the rest of the text on the chat screen, sir.",
        "The remaining part of the text is now on the chat screen, sir.",
        "Sir, you'll find more text on the chat screen for you to see.",
        "The rest of the answer is now on the chat screen, sir.",
        "Sir, please look at the chat screen, the rest of the answer is there.",
        "You'll find the complete answer on the chat screen, sir.",
        "The next part of the text is on the chat screen, sir.",
        "Sir, please check the chat screen for more information.",
        "There's more text on the chat screen for you, sir.",
        "Sir, take a look at the chat screen for additional text.",
        "You'll find more to read on the chat screen, sir.",
        "Sir, check the chat screen for the rest of the text.",
        "The chat screen has the rest of the text, sir.",
        "There's more to see on the chat screen, sir, please look.",
        "Sir, the chat screen holds the continuation of the text.",
        "You'll find the complete answer on the chat screen, kindly check it out sir.",
        "Please review the chat screen for the rest of the text, sir.",
        "Sir, look at the chat screen for the complete answer."
    ]

    # if text is very long (4 sentences and 250 characters) add a response mesasge 

    if len(Data) >4 and len(Text)>=250:
        TTS(" ".join(Text.split(".")[0:2]) + ". " +random.choice(responses),func)
    else:
        TTS(Text,func)



if __name__ =="__main__":
    while True:
        TextToSpeech(input("Enter the text: "))



    