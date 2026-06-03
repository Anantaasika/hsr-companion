import datetime

class TimeTracker:
    # Server UTC offsets (HSR reset times are fixed UTC offsets and do not observe DST)
    SERVER_OFFSETS = {
        "Asia": datetime.timedelta(hours=8),
        "America": datetime.timedelta(hours=-5),
        "Europe": datetime.timedelta(hours=1)
    }

    # Rotation order of end-game modes
    # Anchor date: 2024-06-17 04:00 AM (Monday) when the first Apocalyptic Shadow launched.
    ROTATION_MODES = ["Apocalyptic Shadow", "Memory of Chaos", "Pure Fiction"]
    ANCHOR_ROTATION = datetime.datetime(2024, 6, 17, 4, 0, 0)
    
    # HSR Patch schedule: Releases every 6 weeks (42 days) on Wednesday at 11:00 AM UTC+8.
    # Anchor patch: v2.3 release on June 19, 2024, at 11:00 AM UTC+8 (03:00 AM UTC)
    ANCHOR_PATCH_UTC = datetime.datetime(2024, 6, 19, 3, 0, 0, tzinfo=datetime.timezone.utc)

    def __init__(self, server: str = "Asia"):
        if server not in self.SERVER_OFFSETS:
            raise ValueError(f"Unknown server: {server}. Choose from {list(self.SERVER_OFFSETS.keys())}")
        self.server = server
        self.offset = self.SERVER_OFFSETS[server]

    def set_server(self, server: str):
        if server not in self.SERVER_OFFSETS:
            raise ValueError(f"Unknown server: {server}")
        self.server = server
        self.offset = self.SERVER_OFFSETS[server]

    def get_server_now(self) -> datetime.datetime:
        """Returns the current date and time in the server's timezone (offset-naive)."""
        now_utc = datetime.datetime.now(datetime.timezone.utc)
        server_time = now_utc + self.offset
        return server_time.replace(tzinfo=None)

    def get_daily_reset_countdown(self) -> datetime.timedelta:
        """Calculates time remaining until the next daily reset (04:00 AM server time)."""
        server_now = self.get_server_now()
        reset_today = server_now.replace(hour=4, minute=0, second=0, microsecond=0)
        
        if server_now >= reset_today:
            next_reset = reset_today + datetime.timedelta(days=1)
        else:
            next_reset = reset_today
            
        return next_reset - server_now

    def get_weekly_reset_countdown(self) -> datetime.timedelta:
        """Calculates time remaining until the next weekly reset (Monday at 04:00 AM server time)."""
        server_now = self.get_server_now()
        days_to_monday = server_now.weekday() # Monday = 0
        monday_reset = server_now - datetime.timedelta(days=days_to_monday)
        monday_reset = monday_reset.replace(hour=4, minute=0, second=0, microsecond=0)
        
        if server_now >= monday_reset:
            next_weekly_reset = monday_reset + datetime.timedelta(weeks=1)
        else:
            next_weekly_reset = monday_reset
            
        return next_weekly_reset - server_now

    def get_patch_countdown(self) -> tuple[datetime.datetime, datetime.timedelta]:
        """
        Calculates the release date of the next major patch and the remaining time.
        Patches run on a strict 42-day cycle.
        """
        now_utc = datetime.datetime.now(datetime.timezone.utc)
        delta = now_utc - self.ANCHOR_PATCH_UTC
        
        # Calculate how many 6-week cycles have elapsed
        cycles_elapsed = delta.days // 42
        
        last_patch_utc = self.ANCHOR_PATCH_UTC + datetime.timedelta(days=cycles_elapsed * 42)
        next_patch_utc = last_patch_utc + datetime.timedelta(days=42)
        
        # Convert next patch release time to user's local timezone for convenience
        next_patch_local = next_patch_utc.astimezone()
        
        return next_patch_local, next_patch_utc - now_utc

    def get_active_endgame_rotations(self) -> list[dict]:
        """
        Computes the active end-game rotations (MoC, PF, AS).
        A new cycle starts every 14 days, and each cycle lasts 42 days (6 weeks).
        Therefore, there are up to 3 cycles active concurrently.
        """
        server_now = self.get_server_now()
        
        # Calculate days elapsed since the anchor date
        delta_days = (server_now - self.ANCHOR_ROTATION).days
        latest_cycle_index = delta_days // 14
        
        active_cycles = []
        # Check the 3 most recently started cycles (which are active for 42 days)
        for i in range(3):
            cycle_index = latest_cycle_index - i
            start_date = self.ANCHOR_ROTATION + datetime.timedelta(days=cycle_index * 14)
            end_date = start_date + datetime.timedelta(days=42)
            
            # If the cycle is currently active
            if start_date <= server_now < end_date:
                mode_name = self.ROTATION_MODES[cycle_index % 3]
                remaining_time = end_date - server_now
                # Display name format: Mode Name (Cycle ID from anchor or a mock number)
                # Let's count cycles from the anchor as "Phase X"
                phase_num = cycle_index + 1
                active_cycles.append({
                    "name": f"{mode_name} (Phase {phase_num})",
                    "mode": mode_name,
                    "phase": phase_num,
                    "start": start_date,
                    "end": end_date,
                    "remaining": remaining_time
                })
                
        # Sort so that the cycle ending earliest comes first
        active_cycles.sort(key=lambda x: x["remaining"])
        return active_cycles
