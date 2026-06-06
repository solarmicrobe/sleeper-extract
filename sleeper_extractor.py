"""Sleeper Fantasy Football Data Extractor for Trade Analysis."""

import time
import json
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from sleeper_wrapper import League, Players
from config import SleeperConfig


@dataclass
class Player:
    """Represents a fantasy football player."""
    player_id: str
    name: str
    position: str
    team: str
    status: str
    injury_status: Optional[str] = None
    fantasy_points: Optional[float] = None
    projected_points: Optional[float] = None


@dataclass
class RosterPlayer:
    """Represents a player on a team's roster."""
    player: Player
    roster_position: str  # 'active', 'bench', 'taxi', 'ir'
    slot_position: Optional[str] = None  # QB, RB, WR, etc.
    keeper_value: Optional[int] = None


@dataclass
class Team:
    """Represents a fantasy team."""
    team_id: str
    owner_id: str
    owner_name: str
    team_name: str
    wins: int
    losses: int
    ties: int
    total_points: float
    roster: List[RosterPlayer]


@dataclass
class LeagueData:
    """Complete league data for trade analysis."""
    league_id: str
    league_name: str
    season: str
    teams: List[Team]
    league_settings: Dict[str, Any]


class SleeperDataExtractor:
    """Extracts comprehensive data from Sleeper API for trade analysis."""
    
    def __init__(self, config: SleeperConfig):
        self.config = config
        self.config.validate_config()
        self.league = League(league_id=config.league_id)
        self.players = Players()
        self._player_cache: Dict[str, Dict] = {}
        
    def _delay_api_call(self) -> None:
        """Add delay between API calls to respect rate limits."""
        if self.config.api_delay > 0:
            time.sleep(self.config.api_delay)
    
    def _get_player_data(self, player_id: str) -> Dict[str, Any]:
        """Get player data with caching."""
        if player_id not in self._player_cache:
            self._delay_api_call()
            player_data = self.players.get_player(player_id)
            self._player_cache[player_id] = player_data
        return self._player_cache[player_id]
    
    def _categorize_roster_position(self, slot_position: str) -> str:
        """Categorize player into active, bench, taxi, or IR."""
        if slot_position in ['QB', 'RB', 'WR', 'TE', 'FLEX', 'K', 'DEF']:
            return 'active'
        elif slot_position == 'BN':
            return 'bench'
        elif slot_position == 'TAXI':
            return 'taxi'
        elif slot_position == 'IR':
            return 'ir'
        else:
            return 'bench'  # Default to bench for unknown positions
    
    def extract_league_data(self) -> LeagueData:
        """Extract complete league data for trade analysis."""
        print(f"Extracting data for league {self.config.league_id}...")
        
        # Get league information
        self._delay_api_call()
        league_info = self.league.get_league()
        print(f"League: {league_info.get('name', 'Unknown')}")
        
        # Get rosters
        self._delay_api_call()
        rosters = self.league.get_rosters()
        print(f"Found {len(rosters)} teams")
        
        # Get users
        self._delay_api_call()
        users = self.league.get_users()
        print(f"Found {len(users)} users")
        
        # Create user lookup
        user_lookup = {user['user_id']: user for user in users}
        
        # Process teams
        teams = []
        for roster in rosters:
            team_id = roster['roster_id']
            owner_id = roster['owner_id']
            
            if not owner_id:  # Skip orphaned rosters
                continue
                
            user = user_lookup.get(owner_id, {})
            team_name = user.get('display_name', f"Team {team_id}")
            
            # Process roster players
            roster_players = []
            for slot_position, player_id in roster.get('players', {}).items():
                if not player_id:
                    continue
                    
                # Get player data
                player_data = self._get_player_data(player_id)
                
                # Create Player object
                player = Player(
                    player_id=player_id,
                    name=player_data.get('full_name', 'Unknown'),
                    position=player_data.get('position', 'Unknown'),
                    team=player_data.get('team', 'Unknown'),
                    status=player_data.get('status', 'Unknown'),
                    injury_status=player_data.get('injury_status'),
                    fantasy_points=roster.get('settings', {}).get('fpts', 0),
                    projected_points=roster.get('settings', {}).get('fpts_decimal', 0)
                )
                
                # Determine roster position
                roster_pos = self._categorize_roster_position(slot_position)
                
                # Create RosterPlayer
                roster_player = RosterPlayer(
                    player=player,
                    roster_position=roster_pos,
                    slot_position=slot_position if slot_position != 'BN' else None,
                    keeper_value=roster.get('settings', {}).get('keeper_value')
                )
                
                roster_players.append(roster_player)
            
            # Create Team object
            team = Team(
                team_id=str(team_id),
                owner_id=owner_id,
                owner_name=user.get('display_name', 'Unknown'),
                team_name=team_name,
                wins=roster.get('settings', {}).get('wins', 0),
                losses=roster.get('settings', {}).get('losses', 0),
                ties=roster.get('settings', {}).get('ties', 0),
                total_points=roster.get('settings', {}).get('fpts', 0),
                roster=roster_players
            )
            
            teams.append(team)
            print(f"Processed team: {team_name} ({len(roster_players)} players)")
        
        # Create LeagueData
        league_data = LeagueData(
            league_id=self.config.league_id,
            league_name=league_info.get('name', 'Unknown League'),
            season=self.config.season,
            teams=teams,
            league_settings=league_info
        )
        
        print(f"Extraction complete! Found {len(teams)} teams with {sum(len(t.roster) for t in teams)} total players")
        return league_data
    
    def get_team_by_owner(self, league_data: LeagueData, owner_name: str) -> Optional[Team]:
        """Get team by owner name."""
        for team in league_data.teams:
            if team.owner_name.lower() == owner_name.lower():
                return team
        return None
    
    def get_players_by_position(self, league_data: LeagueData, position: str) -> List[RosterPlayer]:
        """Get all players at a specific position across all teams."""
        players = []
        for team in league_data.teams:
            for roster_player in team.roster:
                if roster_player.player.position == position:
                    players.append(roster_player)
        return players
    
    def get_roster_summary(self, team: Team) -> Dict[str, List[RosterPlayer]]:
        """Get roster summary by position category."""
        summary = {
            'active': [],
            'bench': [],
            'taxi': [],
            'ir': []
        }
        
        for roster_player in team.roster:
            summary[roster_player.roster_position].append(roster_player)
        
        return summary


def main():
    """Main function to demonstrate usage."""
    try:
        # Load configuration
        config = SleeperConfig.from_env()
        
        # Create extractor
        extractor = SleeperDataExtractor(config)
        
        # Extract data
        league_data = extractor.extract_league_data()
        
        # Print summary
        print(f"\n=== LEAGUE SUMMARY ===")
        print(f"League: {league_data.league_name}")
        print(f"Season: {league_data.season}")
        print(f"Teams: {len(league_data.teams)}")
        
        for team in league_data.teams:
            summary = extractor.get_roster_summary(team)
            print(f"\n{team.team_name} ({team.owner_name})")
            print(f"  Record: {team.wins}-{team.losses}-{team.ties}")
            print(f"  Points: {team.total_points:.2f}")
            print(f"  Active: {len(summary['active'])} | Bench: {len(summary['bench'])} | Taxi: {len(summary['taxi'])} | IR: {len(summary['ir'])}")
        
        # Save to JSON for further analysis
        output_file = f"sleeper_data_{league_data.league_id}_{league_data.season}.json"
        with open(output_file, 'w') as f:
            json.dump(asdict(league_data), f, indent=2, default=str)
        
        print(f"\nData saved to: {output_file}")
        
    except Exception as e:
        print(f"Error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())

