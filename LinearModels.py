# Import pandas  
import pandas as pd 
      
# Import Ridge and Lasso from sklearn  
from sklearn.linear_model import Ridge, Lasso   

# Import StandardScaler so all of the features are on the same scale 
from sklearn.preprocessing import StandardScaler 

# Import make_pipeline so features get scaled before going to the model 
from sklearn.pipeline import make_pipeline  

# Import MAE and RMSE to see how far off each of the models are
from sklearn.metrics import mean_absolute_error, root_mean_squared_error   

# Load all features
df = pd.read_csv("Cleaned Data/Box Score Features.csv")     

# The six main stats that will be used  
# Points, Rebounds, Assists, Steals, Blocks, and 3-pointers made 
stats = ["Pts", "Reb", "Ast", "Stl", "Blk", "Fg3M"]

# Empty list to store the names of the columns that the models will use 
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
 
# Use all seasons before 2026-27 to train the models 
train = df[df["Season"] != "2026-27"]   
    
# Keep the 2026-27 season separate to test how the models perform on unseen games   
test = df[df["Season"] == "2026-27"]    

# Empty list to store the results for each stat and model  
results = []    

# Go through each of the six stats 
for stat in stats:  
    # Ridge with alpha of 1 and Lasso with alpha of 0.01 that scale the features before training
    ridge = make_pipeline(StandardScaler(), Ridge(alpha = 1.0)) 
    lasso = make_pipeline(StandardScaler(), Lasso(alpha = 0.01))  

    # Train both models on the training games
    ridge.fit(train[features], train[stat]) 
    lasso.fit(train[features], train[stat])

    # Compare both models against using the players last 10 games average 
    predictions = {"Baseline": test[stat + "_Last_10"],
                   "Ridge": ridge.predict(test[features]),
                   "Lasso": lasso.predict(test[features])}  
 
    # Empty line between results so each stat is grouped together
    print() 

    # Go through the baseline, Ridge, and Lasso     
    for model in predictions:
        # Find the MAE which shows how far off the predictions are on average 
        mae = mean_absolute_error(test[stat], predictions[model]) 
    
        # Find the RMSE which is like the MAE but the bigger misses count more  
        rmse = root_mean_squared_error(test[stat], predictions[model])  
    
        # Add the stat, model, MAE, and RMSE to the results list    
        results.append([stat, model, round(mae, 3), round(rmse, 3)]) 
 
        # Print the MAE and RMSE for the model 
        print(f"The {model} MAE for {stat} is {mae:.3f} and the RMSE is {rmse:.3f}")    
 
# Make results list into a dataframe 
results = pd.DataFrame(results, columns = ["Stat", "Model", "MAE", "RMSE"])     

# Save model results 
results.to_csv("Results/Linear Model Results.csv", index = False)