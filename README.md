# Sleeper Fantasy Football Data Extractor

A Python tool for extracting comprehensive data from the Sleeper Fantasy Football API to enable LLM-powered trade analysis and recommendations.

## Features

- **Complete League Data Extraction**: Downloads all team rosters, player information, and league settings
- **Roster Categorization**: Separates players into active, bench, taxi squad, and IR categories
- **LLM-Ready Formatting**: Formats data into structured prompts for AI analysis
- **Team-Focused Analysis**: Generate targeted trade analysis for specific teams
- **Rate Limiting**: Built-in API rate limiting to respect Sleeper's limits
- **Caching**: Efficient player data caching to minimize API calls

## Installation

1. **Clone or download this repository**

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   Create a `.env` file in the project directory:
   ```bash
   # Required
   SLEEPER_LEAGUE_ID=your_league_id_here
   
   # Optional
   SLEEPER_SEASON=2024
   API_DELAY_SECONDS=0.1
   ```

## Finding Your League ID

1. Go to your Sleeper league in a web browser
2. The league ID is in the URL: `https://sleeper.app/leagues/LEAGUE_ID/...`
3. Or use the Sleeper app and check the league settings

## Usage

### Basic Data Extraction

```python
from sleeper_extractor import SleeperDataExtractor
from config import SleeperConfig

# Load configuration
config = SleeperConfig.from_env()

# Create extractor and get data
extractor = SleeperDataExtractor(config)
league_data = extractor.extract_league_data()

# Access team data
for team in league_data.teams:
    print(f"{team.team_name}: {team.wins}-{team.losses}-{team.ties}")
```

### Generate LLM Prompts

```python
from llm_formatter import LLMFormatter

# Create formatter
formatter = LLMFormatter(league_data)

# Generate full league analysis prompt
full_prompt = formatter.export_for_llm("trade_analysis_prompt.txt")

# Generate team-focused prompt
team_prompt = formatter.export_for_llm("my_team_analysis.txt", "My Team Name")
```

### Command Line Usage

```bash
# Extract data and save to JSON
python sleeper_extractor.py

# Generate LLM prompts
python llm_formatter.py
```

## Data Structure

The extractor provides comprehensive data including:

### League Information
- League name, season, and settings
- Scoring system and roster requirements
- Playoff and trade deadline information

### Team Data
- Team names and owner information
- Win-loss records and total points
- Complete roster breakdowns

### Player Information
- Player names, positions, and NFL teams
- Injury status and fantasy points
- Roster position (active, bench, taxi, IR)
- Keeper values (if applicable)

## Example Output

The tool generates structured prompts like this:

```
# Fantasy Football League Analysis

**League:** My Fantasy League
**Season:** 2024
**Number of Teams:** 12

## League Standings
| Rank | Team | Owner | Record | Points |
|------|------|-------|--------|--------|
| 1 | Team Alpha | John | 8-2-0 | 1250.5 |
| 2 | Team Beta | Jane | 7-3-0 | 1180.2 |

## Detailed Team Rosters

### Team Alpha (John)
**Record:** 8-2-0 | **Points:** 1250.5

**Active Roster:**
  **QB:** Josh Allen - BUF, Patrick Mahomes - KC
  **RB:** Christian McCaffrey - SF, Austin Ekeler - LAC
  **WR:** Tyreek Hill - MIA, Davante Adams - LV
  **TE:** Travis Kelce - KC

**Bench:**
  **RB:** Tony Pollard - DAL, Rhamondre Stevenson - NE
  **WR:** Mike Evans - TB, Amari Cooper - CLE

**Taxi Squad:**
  **RB:** Bijan Robinson - ATL
  **WR:** Ja'Marr Chase - CIN
```

## Trade Analysis Features

The LLM formatter includes instructions for:

1. **Team Needs Analysis**: Identifying positional weaknesses and depth
2. **Player Value Assessment**: Evaluating performance and potential
3. **Trade Scenarios**: Suggesting specific trade opportunities
4. **Risk Factors**: Highlighting injury concerns and timing
5. **Trade Targets**: Recommending specific players to target or trade

## API Rate Limiting

The tool includes built-in rate limiting to respect Sleeper's API limits:
- Configurable delay between API calls
- Player data caching to minimize redundant requests
- Efficient batch processing

## Error Handling

- Validates required configuration
- Handles missing or invalid league IDs
- Graceful handling of API errors
- Comprehensive error messages

## Customization

You can extend the tool by:

1. **Adding new data fields** in the dataclasses
2. **Customizing prompt formats** in `LLMFormatter`
3. **Adding new analysis methods** in `SleeperDataExtractor`
4. **Implementing additional filters** for specific use cases

## Troubleshooting

### Common Issues

1. **"SLEEPER_LEAGUE_ID environment variable is required"**
   - Make sure you've created a `.env` file with your league ID

2. **"League not found"**
   - Verify your league ID is correct
   - Ensure the league is public or you have access

3. **Rate limiting errors**
   - Increase `API_DELAY_SECONDS` in your `.env` file

4. **Missing player data**
   - Some players may not have complete data in Sleeper's API
   - The tool handles missing fields gracefully

## Contributing

Feel free to submit issues, feature requests, or pull requests to improve the tool.

## License

This project is open source and available under the MIT License.

