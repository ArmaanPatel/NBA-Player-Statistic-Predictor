# NBA Player Statistic Predictor

By: Armaan Patel (amp692) and Jash Patel (jap684)

GitHub: https://github.com/ArmaanPatel/NBA-Player-Statistic-Predictor

Code: All of our code and results are in the Code folder of our submission, and our full project with all of the data is on our GitHub.

## How to Run Our Code in Codebench

Our data files are too big to submit on Codebench since it only allows 50 MB, so the Code folder does not have the three biggest data files. These steps download our full project from our public GitHub and then run it.

### Step 1: Open a terminal and go into our submission folder

In Codebench, click Filebrowser on the left side, then click the green + button at the top, and then click Terminal under Other. The terminal will start in your home folder, so use cd to go into the folder that has this README file in it. For example, if it is in the Final Project Submission folder:

cd "assignments/Final Project Submission"

### Step 2: Download and unzip our project

Run these three lines one at a time. The first line downloads our full project from our GitHub, the second line unzips it, and the third line goes into the project folder:

python -c "import urllib.request; urllib.request.urlretrieve('https://github.com/ArmaanPatel/NBA-Player-Statistic-Predictor/archive/refs/heads/main.zip', 'NBA-Player-Statistic-Predictor-main.zip')"  
python -m zipfile -e NBA-Player-Statistic-Predictor-main.zip .  
cd NBA-Player-Statistic-Predictor-main

We use Python to unzip it since Codebench does not have the unzip command.

### Step 3: Install the packages

Codebench already has most of the packages that we used, but this line will install the ones that are missing:

pip install -r requirements.txt

This installs pandas, numpy, scikit-learn, matplotlib, and nba_api so you don't need to install anything else or get an API key.

### Step 4: Run the program

python Predict.py

All of our data and results are already inside the project folder, so you can just run Predict.py on its own right away. It takes about 1-2 minutes to start since it trains the models first.

## How to Use the Program

When it asks for a player name, type in the full name of any current NBA player, like LeBron James.

When it asks for the opponent, type in the team name of who they are playing against, like the Heat.

When it asks if the game is home or away, type in Home if the player's team is playing at their own arena or Away if they are playing at the other team's arena. In the example below it is Away.

It will then output a list of the six main stats with a number next to each one. Type in the numbers of the stats you want predictions for with commas in between, like 1,2,3 to get points, rebounds, and assists.

It will then ask for the sportsbook line for each stat that you picked. The sportsbook line is the number that a sports betting app like DraftKings/FanDuel sets for the player, where you bet on if they will go over/under it. You can find it in the player props section on any of those apps. For example, if DraftKings has LeBron's points at 18.5, type in 18.5 for the points line.

The program will then show the predicted stat, his average over his last 10 games, the chance of him going over the line, as well as a recommendation to either take the over, take the under, or skip the bet since it is too close.

It will then ask for another player's name, so you can type in another player to keep going or type in quit to stop the program.

### Example  

Player name (e.g. Stephen Curry) or quit to stop: LeBron James  
Opponent (e.g. Celtics or Lakers): Heat  
Home or away (e.g. Home or Away): Away

Which stats do you want predictions for?  
1: Points  
2: Rebounds  
3: Assists  
4: Steals  
5: Blocks  
6: 3-Pointers Made  
Enter the numbers separated by commas (e.g. 1,2,6): 1,2,3

Enter the sportsbook line for each stat (e.g. 24.5)  
Points line: 18.5  
Rebounds line: 7.5  
Assists line: 6.5


Here are the predictions for LeBron James against the Heat (Away)

Points  
The line is 18.5 and he is predicted to have 19.5  
His average over his last 10 games is 20.8  
The chance of him going over the line is 55.9%  
Recommendation: Take the over

Rebounds  
The line is 7.5 and he is predicted to have 6.5  
His average over his last 10 games is 6.3  
The chance of him going over the line is 30.1%  
Recommendation: Take the under

Assists  
The line is 6.5 and he is predicted to have 6.5  
His average over his last 10 games is 6.5  
The chance of him going over the line is 51.1%  
Recommendation: Skip this bet since it is too close


Player name (e.g. Stephen Curry) or quit to stop: quit


Thank you for using the NBA Player Statistic Predictor!

## Running Everything From the Start (Optional)

You do not need to do this to use the program, but if you want to make all of the data and results again yourself, run these one at a time in this exact order from inside the project folder:

python DownloadData.py  
python CleanData.py  
python BuildFeatures.py  
python CleanLines.py  
python LinearModels.py  
python OverUnder.py  
python Charts.py  
python Predict.py

DownloadData.py gets all of the box scores from NBA.com so it takes around 5-10 minutes. The DraftKings lines came from a website called Apify, so we could not make that part run again and we just put the lines in the Raw Data folder.

