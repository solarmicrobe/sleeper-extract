"""Example usage of the Sleeper data extractor."""

from sleeper_extractor import SleeperDataExtractor
from llm_formatter import LLMFormatter
from config import SleeperConfig


def main():
    """Demonstrate various usage patterns."""
    
    print("=== Sleeper Fantasy Football Data Extractor ===\n")
    
    try:
        # Load configuration
        print("1. Loading configuration...")
        config = SleeperConfig.from_env()
        print(f"   League ID: {config.league_id}")
        print(f"   Season: {config.season}")
        
        # Create extractor
        print("\n2. Creating data extractor...")
        extractor = SleeperDataExtractor(config)
        
        # Extract league data
        print("\n3. Extracting league data...")
        league_data = extractor.extract_league_data()
        
        # Display basic league info
        print(f"\n4. League Information:")
        print(f"   Name: {league_data.league_name}")
        print(f"   Teams: {len(league_data.teams)}")
        print(f"   Season: {league_data.season}")
        
        # Show team standings
        print(f"\n5. Team Standings:")
        teams_sorted = sorted(league_data.teams, 
                            key=lambda t: (t.wins, t.total_points), 
                            reverse=True)
        
        for i, team in enumerate(teams_sorted, 1):
            print(f"   {i}. {team.team_name} ({team.owner_name}) - {team.wins}-{team.losses}-{team.ties} ({team.total_points:.2f} pts)")
        
        # Analyze roster composition
        print(f"\n6. Roster Analysis:")
        for team in league_data.teams[:3]:  # Show first 3 teams
            summary = extractor.get_roster_summary(team)
            print(f"   {team.team_name}:")
            print(f"     Active: {len(summary['active'])} | Bench: {len(summary['bench'])} | Taxi: {len(summary['taxi'])} | IR: {len(summary['ir'])}")
        
        # Generate LLM prompts
        print(f"\n7. Generating LLM prompts...")
        formatter = LLMFormatter(league_data)
        
        # Full league analysis
        full_prompt = formatter.export_for_llm("full_league_analysis.txt")
        print(f"   Full league analysis prompt saved")
        
        # Team-focused analysis (if teams exist)
        if league_data.teams:
            first_team = league_data.teams[0]
            team_prompt = formatter.export_for_llm(
                f"team_analysis_{first_team.team_name.replace(' ', '_')}.txt", 
                first_team.team_name
            )
            print(f"   Team-focused analysis for '{first_team.team_name}' saved")
        
        # Show some trade analysis examples
        print(f"\n8. Trade Analysis Examples:")
        
        # Find teams with different positional strengths
        qb_heavy_teams = []
        rb_heavy_teams = []
        wr_heavy_teams = []
        
        for team in league_data.teams:
            qb_count = len([p for p in team.roster if p.player.position == 'QB' and p.roster_position == 'active'])
            rb_count = len([p for p in team.roster if p.player.position == 'RB' and p.roster_position == 'active'])
            wr_count = len([p for p in team.roster if p.player.position == 'WR' and p.roster_position == 'active'])
            
            if qb_count >= 3:
                qb_heavy_teams.append(team.team_name)
            if rb_count >= 4:
                rb_heavy_teams.append(team.team_name)
            if wr_count >= 5:
                wr_heavy_teams.append(team.team_name)
        
        if qb_heavy_teams:
            print(f"   Teams with QB depth: {', '.join(qb_heavy_teams)}")
        if rb_heavy_teams:
            print(f"   Teams with RB depth: {', '.join(rb_heavy_teams)}")
        if wr_heavy_teams:
            print(f"   Teams with WR depth: {', '.join(wr_heavy_teams)}")
        
        # Show injured players
        injured_players = []
        for team in league_data.teams:
            for player in team.roster:
                if player.player.injury_status and player.player.injury_status != 'Questionable':
                    injured_players.append(f"{player.player.name} ({player.player.position}) - {player.player.injury_status}")
        
        if injured_players:
            print(f"\n9. Injured Players:")
            for player in injured_players[:5]:  # Show first 5
                print(f"   {player}")
            if len(injured_players) > 5:
                print(f"   ... and {len(injured_players) - 5} more")
        
        print(f"\n=== Analysis Complete ===")
        print(f"Check the generated .txt files for detailed LLM prompts!")
        
    except Exception as e:
        print(f"Error: {e}")
        print("\nMake sure you have:")
        print("1. Set SLEEPER_LEAGUE_ID in your .env file")
        print("2. Installed all requirements: pip install -r requirements.txt")
        print("3. A valid internet connection")


if __name__ == "__main__":
    main()

