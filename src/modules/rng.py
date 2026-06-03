import sys
import io
import webbrowser
import random
import datetime

# Mock webbrowser.open before importing antigravity to prevent the XKCD comic from launching in the browser.
_original_open = webbrowser.open
webbrowser.open = lambda *args, **kwargs: None

import antigravity

# Restore the original opening function in case other parts of the app use it.
webbrowser.open = _original_open

class AntigravityRNG:
    # Curated HSR exploration areas grouped by world
    HSR_ZONES = [
        # Herta Space Station
        {"world": "Herta Space Station", "name": "Base Zone"},
        {"world": "Herta Space Station", "name": "Storage Zone"},
        {"world": "Herta Space Station", "name": "Supply Zone"},
        {"world": "Herta Space Station", "name": "Seclusion Zone"},
        # Jarilo-VI
        {"world": "Jarilo-VI", "name": "Outlying Snow Plains"},
        {"world": "Jarilo-VI", "name": "Backwater Pass"},
        {"world": "Jarilo-VI", "name": "Silvermane Guard Restricted Zone"},
        {"world": "Jarilo-VI", "name": "Corridor of Fading Echoes"},
        {"world": "Jarilo-VI", "name": "Everwinter Hill"},
        {"world": "Jarilo-VI", "name": "Boulder Town"},
        {"world": "Jarilo-VI", "name": "Great Mine"},
        {"world": "Jarilo-VI", "name": "Rivet Town"},
        {"world": "Jarilo-VI", "name": "Robot Settlement"},
        {"world": "Jarilo-VI", "name": "Pillars of Creation"},
        {"world": "Jarilo-VI", "name": "Old Weapon Testing Ground"},
        # Xianzhou Luofu
        {"world": "The Xianzhou Luofu", "name": "Central Starskiff Haven"},
        {"world": "The Xianzhou Luofu", "name": "Cloudford"},
        {"world": "The Xianzhou Luofu", "name": "Stargazer Navalia"},
        {"world": "The Xianzhou Luofu", "name": "Exalting Sanctum"},
        {"world": "The Xianzhou Luofu", "name": "Aureum Alley"},
        {"world": "The Xianzhou Luofu", "name": "Divination Commission"},
        {"world": "The Xianzhou Luofu", "name": "Artisanship Commission"},
        {"world": "The Xianzhou Luofu", "name": "Alchemy Commission"},
        {"world": "The Xianzhou Luofu", "name": "Scalegorge Waterscape"},
        {"world": "The Xianzhou Luofu", "name": "Fyxestroll Garden"},
        {"world": "The Xianzhou Luofu", "name": "Shackling Prison"},
        # Penacony
        {"world": "Penacony", "name": "The Reverie (Reality)"},
        {"world": "Penacony", "name": "Golden Hour"},
        {"world": "Penacony", "name": "Dream's Edge"},
        {"world": "Penacony", "name": "The Reverie (Dream)"},
        {"world": "Penacony", "name": "Child's Dream"},
        {"world": "Penacony", "name": "Dewlight Pavilion"},
        {"world": "Penacony", "name": "Clock Studios Theme Park"},
        {"world": "Penacony", "name": "SoulGlad Scorchsand Audition Venue"},
        {"world": "Penacony", "name": "Penacony Grand Theater"},
        {"world": "Penacony", "name": "Radiant Feldspar"}
    ]

    def __init__(self, default_lat: float = 31.1687, default_lon: float = 121.3975):
        """
        Initializes the geohashing coordinate location.
        Defaults to HoYoverse/miHoYo headquarters in Shanghai (31.1687, 121.3975).
        """
        self.latitude = default_lat
        self.longitude = default_lon

    def calculate_geohash_coords(self, date_str: str, dow_value: str = "10458.68") -> str:
        """
        Invokes antigravity.geohash to compute coordinates for the given date.
        - date_str: Date string in 'YYYY-MM-DD' format.
        - dow_value: Dow Jones opening price value (default '10458.68' as in comic).
        """
        datedow = f"{date_str}-{dow_value}".encode('utf-8')
        
        # Redirect sys.stdout to capture the output of antigravity.geohash
        old_stdout = sys.stdout
        sys.stdout = buffer = io.StringIO()
        try:
            antigravity.geohash(self.latitude, self.longitude, datedow)
        finally:
            sys.stdout = old_stdout
            
        return buffer.getvalue().strip()

    def get_daily_zone(self, date_val: datetime.date = None) -> dict:
        """
        Generates a stable, daily exploration zone based on the geohash coordinate seed.
        - date_val: datetime.date object. Defaults to the current local date.
        Returns a dict containing the date, calculated coordinates, world, and zone name.
        """
        if date_val is None:
            date_val = datetime.date.today()
            
        date_str = date_val.strftime("%Y-%m-%d")
        
        # Calculate the daily geohash coordinates
        coords = self.calculate_geohash_coords(date_str)
        
        # Use an isolated random instance to avoid side-effects on global RNG
        local_rng = random.Random()
        local_rng.seed(coords)
        
        selected_zone = local_rng.choice(self.HSR_ZONES)
        
        return {
            "date": date_str,
            "coordinates": coords,
            "world": selected_zone["world"],
            "zone_name": selected_zone["name"]
        }
