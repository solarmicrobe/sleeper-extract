"""LLM prompt formatter for Sleeper trade analysis."""

from typing import List, Dict, Any
from dataclasses import dataclass
from sleeper_extractor import LeagueData, Team, RosterPlayer, Player


class LLMFormatter:
    """Formats Sleeper data into prompts for LLM trade analysis."""
    
    def __init__(self, league_data: LeagueData):
        self.league_data = league_data
    
    def format_trade_analysis_prompt(self, focus_team: str = None) -> str:
        """Format complete league data into a comprehensive trade analysis prompt."""
        
        prompt_parts = [
            self._format_league_context(),
            self._format_teams_overview(),
            self._format_detailed_rosters(focus_team),
            self._format_trade_analysis_instructions()
        ]
        
        return "\n\n".join(prompt_parts)
    
    def _format_league_context(self) -> str:
        """Format league context information."""
        return f"""# Fantasy Football League Analysis

**League:** {self.league_data.league_name}
**Season:** {self.league_data.season}
**Number of Teams:** {len(self.league_data.teams)}

## League Settings
- **Scoring:** {self.league_data.league_settings.get('scoring_settings', {})}
- **Roster Positions:** {self.league_data.league_settings.get('roster_positions', {})}
- **Playoff Teams:** {self.league_data.league_settings.get('playoff_team_count', 'Unknown')}
- **Trade Deadline:** {self.league_data.league_settings.get('trade_deadline', 'Unknown')}"""
    
    def _format_teams_overview(self) -> str:
        """Format teams overview with standings."""
        teams_sorted = sorted(self.league_data.teams, 
                            key=lambda t: (t.wins, t.total_points), 
                            reverse=True)
        
        overview = "## League Standings\n"
        overview += "| Rank | Team | Owner | Record | Points |\n"
        overview += "|------|------|-------|--------|--------|\n"
        
        for i, team in enumerate(teams_sorted, 1):
            overview += f"| {i} | {team.team_name} | {team.owner_name} | {team.wins}-{team.losses}-{team.ties} | {team.total_points:.2f} |\n"
        
        return overview
    
    def _format_detailed_rosters(self, focus_team: str = None) -> str:
        """Format detailed roster information for all teams."""
        rosters_section = "## Detailed Team Rosters\n"
        
        for team in self.league_data.teams:
            if focus_team and focus_team.lower() not in team.team_name.lower() and focus_team.lower() not in team.owner_name.lower():
                continue
                
            rosters_section += self._format_team_roster(team)
            rosters_section += "\n"
        
        return rosters_section
    
    def _format_team_roster(self, team: Team) -> str:
        """Format individual team roster."""
        roster_summary = self._get_roster_summary(team)
        
        team_section = f"### {team.team_name} ({team.owner_name})\n"
        team_section += f"**Record:** {team.wins}-{team.losses}-{team.ties} | **Points:** {team.total_points:.2f}\n\n"
        
        # Active players
        if roster_summary['active']:
            team_section += "**Active Roster:**\n"
            team_section += self._format_position_group(roster_summary['active'])
            team_section += "\n"
        
        # Bench players
        if roster_summary['bench']:
            team_section += "**Bench:**\n"
            team_section += self._format_position_group(roster_summary['bench'])
            team_section += "\n"
        
        # Taxi squad
        if roster_summary['taxi']:
            team_section += "**Taxi Squad:**\n"
            team_section += self._format_position_group(roster_summary['taxi'])
            team_section += "\n"
        
        # Injured Reserve
        if roster_summary['ir']:
            team_section += "**Injured Reserve:**\n"
            team_section += self._format_position_group(roster_summary['ir'])
            team_section += "\n"
        
        return team_section
    
    def _format_position_group(self, players: List[RosterPlayer]) -> str:
        """Format a group of players by position."""
        if not players:
            return ""
        
        # Group by position
        by_position = {}
        for player in players:
            pos = player.player.position
            if pos not in by_position:
                by_position[pos] = []
            by_position[pos].append(player)
        
        # Format each position group
        formatted = ""
        for position in sorted(by_position.keys()):
            pos_players = by_position[position]
            formatted += f"  **{position}:** "
            
            player_names = []
            for player in pos_players:
                name = player.player.name
                if player.player.injury_status:
                    name += f" ({player.player.injury_status})"
                if player.player.team:
                    name += f" - {player.player.team}"
                player_names.append(name)
            
            formatted += ", ".join(player_names) + "\n"
        
        return formatted
    
    def _get_roster_summary(self, team: Team) -> Dict[str, List[RosterPlayer]]:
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
    
    def _format_trade_analysis_instructions(self) -> str:
        """Format instructions for trade analysis."""
        return """## Trade Analysis Instructions

Based on the league data above, please analyze potential trade opportunities considering:

1. **Team Needs Analysis:**
   - Identify teams with positional weaknesses
   - Look for teams with excess depth at certain positions
   - Consider injury situations and bye weeks

2. **Player Value Assessment:**
   - Evaluate player performance and potential
   - Consider age, injury history, and team situation
   - Look for buy-low and sell-high opportunities

3. **Trade Scenarios:**
   - Suggest specific 1-for-1 trades
   - Identify package deals that could benefit both teams
   - Consider 2-for-1 or 3-for-2 trades for roster consolidation

4. **Risk Factors:**
   - Highlight injury concerns
   - Consider playoff implications
   - Evaluate keeper/dynasty value

5. **Trade Targets:**
   - Identify specific players to target
   - Suggest players to trade away
   - Recommend trade timing

Please provide specific, actionable trade recommendations with reasoning for each suggestion."""
    
    def format_team_focused_prompt(self, team_name: str) -> str:
        """Format a prompt focused on a specific team's trade opportunities."""
        team = self._find_team(team_name)
        if not team:
            return f"Team '{team_name}' not found in league."
        
        prompt_parts = [
            f"# Trade Analysis for {team.team_name} ({team.owner_name})",
            self._format_league_context(),
            self._format_team_roster(team),
            "## Other Teams in League",
            self._format_other_teams_summary(team),
            self._format_trade_analysis_instructions()
        ]
        
        return "\n\n".join(prompt_parts)
    
    def _find_team(self, team_name: str) -> Team:
        """Find team by name or owner name."""
        for team in self.league_data.teams:
            if (team_name.lower() in team.team_name.lower() or 
                team_name.lower() in team.owner_name.lower()):
                return team
        return None
    
    def _format_other_teams_summary(self, exclude_team: Team) -> str:
        """Format summary of other teams for focused analysis."""
        other_teams = [t for t in self.league_data.teams if t.team_id != exclude_team.team_id]
        
        summary = ""
        for team in other_teams:
            roster_summary = self._get_roster_summary(team)
            summary += f"**{team.team_name} ({team.owner_name}):** "
            summary += f"Record: {team.wins}-{team.losses}-{team.ties}, "
            summary += f"Points: {team.total_points:.2f}\n"
            
            # Show key players by position
            key_players = []
            for pos_group in roster_summary.values():
                for player in pos_group[:2]:  # Top 2 players per group
                    key_players.append(f"{player.player.name} ({player.player.position})")
            
            summary += f"  Key Players: {', '.join(key_players[:8])}\n\n"
        
        return summary
    
    def export_for_llm(self, output_file: str = None, focus_team: str = None) -> str:
        """Export formatted data for LLM analysis."""
        if focus_team:
            prompt = self.format_team_focused_prompt(focus_team)
        else:
            prompt = self.format_trade_analysis_prompt()
        
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(prompt)
            print(f"LLM prompt saved to: {output_file}")
        
        return prompt


def main():
    """Example usage of LLM formatter."""
    from sleeper_extractor import SleeperDataExtractor
    from config import SleeperConfig
    
    # Load configuration and extract data
    config = SleeperConfig.from_env()
    extractor = SleeperDataExtractor(config)
    league_data = extractor.extract_league_data()
    
    # Create formatter
    formatter = LLMFormatter(league_data)
    
    # Generate prompts
    full_prompt = formatter.export_for_llm("trade_analysis_prompt.txt")
    print("Full league analysis prompt generated!")
    
    # Example: Generate team-focused prompt
    if league_data.teams:
        team_name = league_data.teams[0].team_name
        team_prompt = formatter.export_for_llm(f"trade_analysis_{team_name.replace(' ', '_')}.txt", team_name)
        print(f"Team-focused prompt for {team_name} generated!")


if __name__ == "__main__":
    main()

