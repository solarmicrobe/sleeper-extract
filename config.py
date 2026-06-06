"""Configuration management for Sleeper data extraction."""

import os
from typing import Optional
from pydantic import BaseModel, Field


class SleeperConfig(BaseModel):
    """Configuration for Sleeper API data extraction."""
    
    league_id: str = Field(..., description="Sleeper league ID")
    season: str = Field(default="2024", description="Fantasy season year")
    api_delay: float = Field(default=0.1, description="Delay between API calls in seconds")
    
    @classmethod
    def from_env(cls) -> "SleeperConfig":
        """Load configuration from environment variables."""
        return cls(
            league_id=os.getenv("SLEEPER_LEAGUE_ID", ""),
            season=os.getenv("SLEEPER_SEASON", "2024"),
            api_delay=float(os.getenv("API_DELAY_SECONDS", "0.1"))
        )
    
    def validate_config(self) -> None:
        """Validate that required configuration is present."""
        if not self.league_id:
            raise ValueError("SLEEPER_LEAGUE_ID environment variable is required")

