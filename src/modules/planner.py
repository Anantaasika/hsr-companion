class ResourcePlanner:
    # Average drops per 10 Trailblaze Power (TP) at maximum Equinox level (Equinox 6 / TL 60+)
    # Stagnant Shadow: 5 boss mats per 30 TP = 1.67 boss mats per 10 TP
    BOSS_MATS_PER_10_TP = 5.0 / 3.0 
    
    # Calyx Golden (EXP): ~45,000 Character EXP per 10 TP (equivalent to 2.25 Traveler's Guides)
    EXP_PER_10_TP = 45000.0
    TRAVELERS_GUIDE_EXP = 20000.0
    
    # Calyx Golden (Credits): 24,000 Credits per 10 TP
    CREDITS_PER_10_TP = 24000.0
    
    # Calyx Crimson (Traces):
    # Average drops per 10 TP: 1.25 Green, 0.65 Blue, 0.08 Purple
    # 1 Purple = 3 Blue = 9 Green.
    # Total green equivalent per 10 TP = 1.25 + (0.65 * 3) + (0.08 * 9) = 3.92 green mats
    GREEN_TRACE_MATS_PER_10_TP = 1.25 + (0.65 * 3.0) + (0.08 * 9.0) # 3.92

    # Level thresholds and total EXP from level 1
    # Approximation of cumulative XP needed for character leveling
    EXP_LEVELS = {
        1: 0,
        20: 112900,
        30: 353000,
        40: 825300,
        50: 1608300,
        60: 2907800,
        70: 4897300,
        80: 5797920
    }

    # Boss materials required per ascension step
    # Tuple represents: (stagnant_shadow_mats, green_mob, blue_mob, purple_mob, credits)
    ASCENSION_COSTS_5STAR = {
        0: (0, 0, 0, 0, 0),         # Lvl 1 - 20
        1: (0, 5, 0, 0, 4000),      # Lvl 20 - 30 (requires 0 boss mats, only mob mats and credits)
        2: (3, 10, 0, 0, 8000),     # Lvl 30 - 40
        3: (7, 0, 5, 0, 16000),     # Lvl 40 - 50
        4: (10, 0, 10, 0, 20000),   # Lvl 50 - 60
        5: (15, 0, 0, 5, 35000),    # Lvl 60 - 70
        6: (20, 0, 0, 8, 45000)     # Lvl 70 - 80
    }

    ASCENSION_COSTS_4STAR = {
        0: (0, 0, 0, 0, 0),
        1: (0, 4, 0, 0, 3200),
        2: (2, 8, 0, 0, 6400),
        3: (4, 0, 4, 0, 12800),
        4: (6, 0, 8, 0, 16000),
        5: (9, 0, 0, 4, 28000),
        6: (12, 0, 0, 6, 36000)
    }

    # Full trace material requirements (Basic, Skill, Talent, Ultimate maxed)
    # Green, Blue, Purple equivalents
    TRACE_MAX_5STAR = {"green": 18, "blue": 69, "purple": 139}
    TRACE_MAX_4STAR = {"green": 12, "blue": 54, "purple": 105}

    def calculate(
        self,
        is_5star: bool,
        start_lvl: int,
        target_lvl: int,
        ascend_char: bool = True,
        max_traces_pct: float = 0.0 # 0.0 to 1.0 representing trace completion target
    ) -> dict:
        """
        Calculates character development requirements.
        - is_5star: True for 5-star, False for 4-star.
        - start_lvl: Starting level (1, 20, 30, 40, 50, 60, 70).
        - target_lvl: Target level (20, 30, 40, 50, 60, 70, 80).
        - ascend_char: Whether to include ascension costs to cross level caps.
        - max_traces_pct: Target percentage of trace completion (e.g. 1.0 for fully maxed).
        """
        # Ensure bounds
        start_lvl = max(1, min(start_lvl, 80))
        target_lvl = max(start_lvl, min(target_lvl, 80))

        # 1. Calculate EXP needed
        # Interpolate XP if inputs aren't exact milestones
        milestones = sorted(self.EXP_LEVELS.keys())
        
        def get_cumulative_xp(lvl):
            if lvl in self.EXP_LEVELS:
                return self.EXP_LEVELS[lvl]
            # Linear interpolation between nearest milestones
            for i in range(len(milestones) - 1):
                m1, m2 = milestones[i], milestones[i+1]
                if m1 <= lvl <= m2:
                    xp1, xp2 = self.EXP_LEVELS[m1], self.EXP_LEVELS[m2]
                    pct = (lvl - m1) / (m2 - m1)
                    return xp1 + pct * (xp2 - xp1)
            return self.EXP_LEVELS[80]

        xp_needed = max(0.0, get_cumulative_xp(target_lvl) - get_cumulative_xp(start_lvl))
        travelers_guides_needed = math_ceil(xp_needed / self.TRAVELERS_GUIDE_EXP)

        # 2. Calculate Ascension Materials
        boss_mats = 0
        credits_cost = 0
        mob_green = 0
        mob_blue = 0
        mob_purple = 0

        # Estimate credits needed for level-up process itself: ~1 Credit per 10 EXP
        credits_cost += xp_needed * 0.1

        if ascend_char:
            costs_db = self.ASCENSION_COSTS_5STAR if is_5star else self.ASCENSION_COSTS_4STAR
            
            # Map levels to ascension thresholds
            # Thresholds are: A1 (lvl 20), A2 (lvl 30), A3 (lvl 40), A4 (lvl 50), A5 (lvl 60), A6 (lvl 70)
            thresholds = [20, 30, 40, 50, 60, 70]
            for idx, thresh in enumerate(thresholds):
                # If we cross this threshold
                if start_lvl <= thresh < target_lvl:
                    step = idx + 1 # Ascension steps are 1-indexed
                    b, mg, mb, mp, creds = costs_db[step]
                    boss_mats += b
                    mob_green += mg
                    mob_blue += mb
                    mob_purple += mp
                    credits_cost += creds

        # 3. Calculate Trace Materials
        trace_db = self.TRACE_MAX_5STAR if is_5star else self.TRACE_MAX_4STAR
        t_green = math_ceil(trace_db["green"] * max_traces_pct)
        t_blue = math_ceil(trace_db["blue"] * max_traces_pct)
        t_purple = math_ceil(trace_db["purple"] * max_traces_pct)

        # Trace credits cost approximation: ~3,000,000 for 5-star max, ~2,400,000 for 4-star max
        total_trace_credits_max = 3000000 if is_5star else 2400000
        credits_cost += total_trace_credits_max * max_traces_pct

        # Convert traces to green equivalent for farming calculations
        # 1 purple = 9 green, 1 blue = 3 green
        trace_green_equiv = t_green + (t_blue * 3) + (t_purple * 9)

        # 4. Calculate Trailblaze Power (Stamina) Estimates
        tp_for_xp = (xp_needed / self.EXP_PER_10_TP) * 10
        tp_for_boss = (boss_mats / self.BOSS_MATS_PER_10_TP) * 10 if boss_mats > 0 else 0
        tp_for_traces = (trace_green_equiv / self.GREEN_TRACE_MATS_PER_10_TP) * 10 if trace_green_equiv > 0 else 0
        
        # Estimate credits farming: check if credits gained from other activities is enough, 
        # but to be conservative, we show the raw cost in TP if farmed directly from Golden Calyx.
        tp_for_credits = (credits_cost / self.CREDITS_PER_10_TP) * 10
        
        # In practice, about 50% of credits and EXP guides come from events, dailies, and chests.
        # We can apply a realistic "Resource Discount Factor" of 0.7 to credits/XP or present raw requirements.
        # Let's present the raw farm requirements, but also show the total stamina budget.
        total_tp_needed = tp_for_xp + tp_for_boss + tp_for_traces + tp_for_credits
        
        # Trailblaze Power regenerates at 240 TP per day (1 TP every 6 minutes)
        days_needed = total_tp_needed / 240.0

        return {
            "xp_needed": int(xp_needed),
            "travelers_guides": travelers_guides_needed,
            "boss_materials": boss_mats,
            "credits": int(credits_cost),
            "mob_green": mob_green,
            "mob_blue": mob_blue,
            "mob_purple": mob_purple,
            "trace_green": t_green,
            "trace_blue": t_blue,
            "trace_purple": t_purple,
            "trace_green_equiv": trace_green_equiv,
            # Stamina metrics
            "tp_for_xp": round(tp_for_xp, 1),
            "tp_for_boss": round(tp_for_boss, 1),
            "tp_for_traces": round(tp_for_traces, 1),
            "tp_for_credits": round(tp_for_credits, 1),
            "total_tp": round(total_tp_needed, 1),
            "days_needed": round(days_needed, 1)
        }

def math_ceil(val):
    """Simple ceiling function to avoid importing math module."""
    t = int(val)
    return t + 1 if val > t else t
