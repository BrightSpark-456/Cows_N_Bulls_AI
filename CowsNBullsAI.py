# Guess the word game aks Cows and Bulls
# Computer picks a 4 letter word from a preset list which 
# the player has to guess


import os
import sys
import json
from dotenv import load_dotenv

#Azure AI resourses
from azure.identity import DefaultAzureCredential
#from azure.ai.projects import AIProjectClient
from openai import AzureOpenAI

print(sys.executable)

# function to compare Computers choice and Players choice of words; 
# returns number of Bulls and Cows
def compare(c_choice, p_choice):
    c_choice_list = list(c_choice)
    p_choice_list = list(p_choice)

    bulls = 0
    cows = 0

    for n in range(4):
        #check for Bulls
        
        if p_choice_list[n] == c_choice_list[n]:
            bulls+=1
    from collections import Counter
    c_count = Counter(c_choice) 
    p_count = Counter(p_choice) 

    #print((c_count & p_count).values())     
    #Cows + Bulls = total matches, irrespective of position
    total_matches = sum((c_count & p_count).values())
    cows = total_matches - bulls
    result = {"Bulls" : bulls , "Cows" : cows }
    return result

#function that validates that the player's choice is a 4 lettered word
def get_valid_guess():
    while True:
        guess = input("Guess a four lettered word: ").lower()
        if len(guess) !=4 or not guess.isalpha():
            print("Please enter exactly 4 letters")
        else:
            return guess


# -----------------------------------------
# 1. Initialize the Azure client once
# -----------------------------------------

def create_client(endpoint: str, api_key: str, api_version: str ):
    """
    Creates and returns a ChatCompletionsClient.
    """

    
    #api_version = "2024-12-01-preview"

    client = AzureOpenAI(
        api_version=api_version,
        azure_endpoint=endpoint,
        api_key=api_key,
    )

    return client

   

# -----------------------------------------
# 2. Function to get a word + meaning
# -----------------------------------------

def get_word(client, model_name: str):
    """
    Calls the model and returns (word, meaning).
    """

    prompt = [
        {
            "role": "system",
            "content": (
                """
                You are a word generator and you will help find English words that are of 4 letters and not offensive. The words should not include proper nouns. 
                
                Return the word and it's meaning in a JSON format
                
                Return ONLY valid JSON. No explanation, no prose, no markdown.

                Example:
                {
                    "word" : "fine",
                    "meaning" : "noun: 1. a sum of money exacted as a penalty by a court of law or other authority", 
                    adjective 2. of very high quality; very good of its kind, 
                    verb 3. punish (someone) for an illegal or illicit act by making them pay a sum of money"
                    
                }
                """
            )
        },
        {
            "role": "user",
            "content": "Give me a 4-letter English word and its meaning."
        }
    ]

    # Call the model
    response = client.chat.completions.create(
        model=model_name,
        messages=prompt
    )

    # Extract text
    #text = response.choices[0].message.content.strip()

    # Extract text robustly 
    raw = None 
    if hasattr(response.choices[0].message, "content"): 
        raw = response.choices[0].message.content

    if isinstance(raw, list) and len(raw) > 0 and "text" in raw[0]:
        raw = raw[0]["text"] 
        
    if raw is None and hasattr(response, "output_text"): 
        raw = response.output_text 
        
    if raw is None: 
        return None, f"Could not extract text from model response: {response}"
        
    text = raw.strip() 
    # Remove code fences if present 
    if text.startswith("```"):
        text = text.strip("`") 
        if text.lower().startswith("json"): 
            text = text[4:].strip()

    #print(text)
    # Parse JSON safely
    try:
        data = json.loads(text)
        return data.get("word"), data.get("meaning")
    except json.JSONDecodeError:
        # fallback: return raw text so you can debug
        return None, f"Could not parse JSON: {text}"
    
def main(): 
# Clear the console
    os.system('cls' if os.name=='nt' else 'clear')

    try:
        # Paramerters to create the client
        #endpoint = "<add your endpoint ending with cognitiveservices.azure.com here>/"
        #api_key = "<add your api key here>"

        

        # Model to open the chat completion
        #model_name = "gpt-4o"
        
        print("Let's play 'Cows and Bulls?'")
        print("I will think of a 4 lettered word, which you have to guess and provide me your guess")
        print("For every letter in your guessed word which matches the word I have in  position I will award a 'Bull'")
        print(" and for ever letter in your guessed word which exits in the word I have but in the worng position you'll get a 'Cow'")
        print()
        print("Let's start")

        # Get configuration settings 
        
        load_dotenv()
        endpoint = os.getenv("AZURE_ENDPOINT")
        model_deployment =  os.getenv("MODEL_DEPLOYMENT")
        api_key = os.getenv("API_KEY")
        api_version = os.getenv("API_VERSION")

        #create client for the AI Model
        client = create_client(endpoint, api_key, api_version )
        computer_choice, meaning = get_word(client, model_deployment )

        if computer_choice is None: 
            print("DEBUG: get_word() returned None") 
            raise ValueError("get_word() failed to produce a word")
        
        players_choice = get_valid_guess()

        #for debugging and testing the game, uncomment the line below
        #print("Computers choice is :", computer_choice)

        count = 1
        while True:
            
            if(players_choice == computer_choice):
                print("4 BULLS !!!")
                print("You guessed right!")
                print("The number of attempts you took is :", count)
                break
            
            count+=1    
            score = compare(computer_choice, players_choice)
            print(f"Your word '{players_choice}' scores - Bulls : {score['Bulls']},  Cows : {score['Cows']}")
            choice = input("Do you want to try with another word? (choose 'y' or 'n') :").lower()

            if choice == 'n':
                break
            elif choice == 'y':
                players_choice = get_valid_guess()
                continue
            else:
                print("Assuming you mean yes")   
                players_choice = input("Enter a new 4 lettered guess :")
                continue

        print("It was fun playing with you.")
        bonus = input("Bonus material - Do you want to know the meaning of the word I thought of? (y/n) :").lower()

        if bonus =='y':
            print(f"The meaning of {computer_choice} is {meaning}")

        print("Have a fun day!")
    except Exception as ex:
        print(ex)

if __name__ == '__main__': 
    main() 