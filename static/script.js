const teamSelect = document.querySelector('#team-select');
const opponentSelect = document.querySelector('#opponent-select');
const seasonTypeSelect = document.querySelector('#season-type-select');
const homeGameCheckbox = document.querySelector('#home-game');
const predictBtn = document.querySelector('#predict-btn');
const predictionForm = document.querySelector('#prediction-form');
const resultsCard = document.querySelector('#results-card');

const homeTeamName = document.querySelector('#home-team-name');
const awayTeamName = document.querySelector('#away-team-name');
const resultBadge = document.querySelector('#result-badge');
const predictionText = document.querySelector('#prediction-text');
const winProbabilityBar = document.querySelector('#win-probability-bar');
const winProbability = document.querySelector('#win-probability');
const lossProbability = document.querySelector('#loss-probability');


// Ensure valid form before enabling predict button
function validate() {
    const team = teamSelect.value;
    const opponent = opponentSelect.value;
    const isValid = team && opponent && team !== opponent;
    
    predictBtn.disabled = !isValid;
    return isValid;
}

predictionForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    if (!validate()) {
        return;
    }
    
    const team = teamSelect.value;
    const opponent = opponentSelect.value;
    const isHome = homeGameCheckbox.checked;
    const seasonType = seasonTypeSelect.value;
    
    // Disable button and show loading state
    predictBtn.disabled = true;
    predictBtn.textContent = 'Predicting...';
    
    try {
        await makePrediction(team, opponent, isHome, seasonType);
    } catch (error) {
        console.error('Prediction error:', error);
        alert('Error making prediction. Please try again.');
    } finally {
        predictBtn.disabled = false;
        predictBtn.textContent = 'Predict Match';
    }
});

// Make prediction request to server
async function makePrediction(team, opponent, isHome, season) {
    try {
        const response = await fetch('/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                team: team,
                opponent: opponent,
                is_home: isHome,
                season: season
            })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        displayResults(team, opponent, isHome, data);
    } catch (error) {
        console.error('Error:', error);
        throw error;
    }
}

// Display prediction results
function displayResults(team, opponent, isHome, data) {
  
    resultsCard.style.display = 'block';
    
    if (isHome) {
        homeTeamName.textContent = getTeamFullName(team);
        awayTeamName.textContent = getTeamFullName(opponent);
    } 

    else {
        homeTeamName.textContent = getTeamFullName(opponent);
        awayTeamName.textContent = getTeamFullName(team);
    }
    
    // Update prediction result
    const isWin = data.prediction === 'Win';
    resultBadge.className = `result-badge ${isWin ? 'win' : 'loss'}`;
    predictionText.textContent = data.prediction;
    
    // Update probabilities
    const winProb = parseFloat(data.win_probability || 0);
    const lossProb = parseFloat(data.loss_probability || 0);
    
    winProbability.textContent = `${winProb.toFixed(1)}%`;
    lossProbability.textContent = `${lossProb.toFixed(1)}%`;
    
    // Update probability bar
    winProbabilityBar.style.width = `${winProb}%`;
    
    // Scroll to results
    resultsCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// All abbreviations to full team names
function getTeamFullName(abbrev) {
    const teamNames = {
        'ATL': 'Atlanta Hawks', 'BOS': 'Boston Celtics', 'BKN': 'Brooklyn Nets',
        'CHA': 'Charlotte Hornets', 'CHI': 'Chicago Bulls', 'CLE': 'Cleveland Cavaliers',
        'DAL': 'Dallas Mavericks', 'DEN': 'Denver Nuggets', 'DET': 'Detroit Pistons',
        'GSW': 'Golden State Warriors', 'HOU': 'Houston Rockets', 'IND': 'Indiana Pacers',
        'LAC': 'LA Clippers', 'LAL': 'Los Angeles Lakers', 'MEM': 'Memphis Grizzlies',
        'MIA': 'Miami Heat', 'MIL': 'Milwaukee Bucks', 'MIN': 'Minnesota Timberwolves',
        'NOP': 'New Orleans Pelicans', 'NYK': 'New York Knicks', 'OKC': 'Oklahoma City Thunder',
        'ORL': 'Orlando Magic', 'PHI': 'Philadelphia 76ers', 'PHX': 'Phoenix Suns',
        'POR': 'Portland Trail Blazers', 'SAC': 'Sacramento Kings', 'SAS': 'San Antonio Spurs',
        'TOR': 'Toronto Raptors', 'UTA': 'Utah Jazz', 'WAS': 'Washington Wizards'
    };
    return teamNames[abbrev] || abbrev;
}


// Attach event listeners for validation
teamSelect.addEventListener('change', validate);
opponentSelect.addEventListener('change', validate);
seasonTypeSelect.addEventListener('change', validate);
homeGameCheckbox.addEventListener('change', validate);

validate;
