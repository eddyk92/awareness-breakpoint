"""
Configuration for the Awareness Breakpoint Simulation
All parameters that control the simulation behavior
"""

from datetime import datetime


class config:
    
    # ===========================
    # TIME PARAMETERS
    # ===========================
    # How long does the campaign run?
    Num_Days = 90
    
    # When does it start?
    Start_Date = datetime(2024, 1, 1)
    
    
    # ===========================
    # POPULATION PARAMETERS
    # ===========================
    # How many people are we simulating?
    Num_Users = 5000
    
    # How many competing brands?
    Num_Brands = 3
    
    # How many user segments? (behavioral groups)
    Num_Segments = 4
    
    # How many different cities? (Market environments)
    Num_Cities = 2
    
    # How many creative variations for each brand?
    Num_Creatives_Per_Brand = 5
    
    
    # ===========================
    # CHANNEL CONFIGS
    # ===========================
    # What marketing channels exist?
    Channels = [
        'social_feed',  # Facebook/Instagram
        'ooh',          # Out-of-home (billboards, transit)
        'video',        # YouTube/streaming ads
        'search',       # Google/Bing
        'display'       # Banner ads
    ]
    
    
    # ===========================   
    # MEMORY & FATIGUE DYNAMICS
    # ===========================
    # Memory_Decay_Rate = how fast people forget
    # 0.15 = 15% decay per day (~5 day half-life)
    Memory_Decay_Rate = 0.15
    
    # Fatigue_Decay_Rate = how fast ad fatigue fades
    # 0.10 = 10% decay per day (slower than memory)
    Fatigue_Decay_Rate = 0.10
    
    # Memory_Ceiling = maximum possible memory stock
    # 1.0 = 100% (saturation point)
    Memory_Ceiling = 1.0
    
    # Fatigue_Ceiling = maximum possible fatigue
    # 1.0 = 100%
    Fatigue_Ceiling = 1.0
    
    # Memory_Gain_Scale = how fast memory builds from signals
    # 0.3 = moderate pace with diminishing returns
    Memory_Gain_Scale = 0.3
    
    # Fatigue_Gain_Base_Rate = how fast fatigue builds from exposures
    # 0.15 = moderate pace
    Fatigue_Gain_Base_Rate = 0.15
    
    
    # ===========================
    # BREAKPOINT DETECTION THRESHOLDS
    # ===========================
    # Recall breakpoint: marginal lift falls below this
    Recall_Breakpoint_Epsilon = 0.001
    
    # Conversion breakpoint: same logic for conversions
    Conversion_Breakpoint_Epsilon = 0.0005
    
    # Minimum viable Signal-to-Noise Ratio
    Min_SNR_Threshold = 0.5