# Import pandas  
import pandas as pd 
 
# Import Logistic Regression from sklearn  
from sklearn.linear_model import LogisticRegression 

# Import StandardScaler so all features are on the same scale 
from sklearn.preprocessing import StandardScaler 

# Import make_pipeline so features get scaled before going to the model 
from sklearn.pipeline import make_pipeline 

# Load all features 
df = pd.read_csv("Cleaned Data/Box Score Features.csv")  

# Load the DraftKings lines that were matched to NBA.com 
lines = pd.read_csv("Cleaned Data/Sportsbook Lines Matched.csv") 

# The six main stats that will be used  
# Points, Rebounds, Assists, Steals, Blocks, and 3-pointers made 
stats = ["Pts", "Reb", "Ast", "Stl", "Blk", "Fg3M"]

# Empty list to store the names of the columns that the model will use 
features = [] 

# Go through each of the six stats and the minutes played   
for stat in stats + ["Min"]: 
    # Go through the last 3, 5, and 10 games 
    for n in [3, 5, 10]: 
        # Add players average over their last n games 
        features.append(stat + "_Last_" + str(n)) 

# Go through each of the six stats
for stat in stats: 
    # Add the players season average  
    features.append(stat + "_Season_Avg")   

    # Add the players per minute average over their last 10 games
    features.append(stat + "_Per_Min_Last_10")

    # Add how much of the stat the opponent gives up per minute over their last 20 games
    features.append("Opp_" + stat + "_Allowed")

# Include if the game was home or away, days of rest, and if it was a playoff game or not 
features = features + ["Is_Home", "Days_Rest", "Is_Playoffs"] 

# Use all seasons before 2026-27 to train the model 
# The practice lines from BuildFeatures.py are used since there are no real lines for those seasons  
train = df[df["Season"] != "2026-27"]

# Match each DraftKings line to the players features using the player and the game 
# These 2026-27 games are used to test the model  
test = lines[["Player_Id", "Game_Id", "Stat", "Sportsbook_Line", "Sportsbook_Over"]].merge(df, on = ["Player_Id", "Game_Id"])  
     
# Empty list to store the results for each stat and model
results = [] 

# Go through each of the six stats 
for stat in stats:
    # Only keep the DraftKings lines for the stat 
    stat_test = test[test["Stat"] == stat].copy() 

    # Use the DraftKings line in place of the practice line so the model is tested on real lines 
    stat_test[stat + "_Line"] = stat_test["Sportsbook_Line"] 

    # The model uses all of the features and the line to pick over or under 
    columns = features + [stat + "_Line"] 

    # Logistic Regression that scales the features before training 
    logistic = make_pipeline(StandardScaler(), LogisticRegression(max_iter = 1000)) 

    # Train the models using the practice lines and over or under results   
    logistic.fit(train[columns], train[stat + "_Over"]) 

    # Compare the last 10 games average baseline with Logistic Regression 
    # Value of 1 means over and value of 0 means under 
    picks = {"Baseline": (stat_test[stat + "_Last_10"] > stat_test["Sportsbook_Line"]).astype(int),
             "Logistic Regression": logistic.predict(stat_test[columns])}  

    # Empty line between results so each stat is grouped together   
    print() 
    
    # Go through the baseline and Logistic Regression
    for model in picks: 
        # Find the percent of picks that matched the actual over or under result 
        accuracy = (picks[model] == stat_test["Sportsbook_Over"]).mean() * 100 

        # Add the stat, model, accuracy, and number of lines to the results list 
        results.append([stat, model, round(accuracy, 1), len(stat_test)])   
 
        # Print the accuracy for the model
        print(f"The {model} accuracy for {stat} on {len(stat_test)} DraftKings lines is {accuracy:.1f}%")

# Make results list into a dataframe 
results = pd.DataFrame(results, columns = ["Stat", "Model", "Accuracy", "Lines"])   
    
# Save model results 
results.to_csv("Results/Over Under Results.csv", index = False) 