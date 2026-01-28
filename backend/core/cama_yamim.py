"""
cama_yamim.py - Day/time distribution

Generates the mission schedule structure based on number of days
and distributes missions across time slots.
"""


def cama_yamim(days, timed_missions, input_duration_mission, twelve_night):
    """
    Generate mission schedule structure for the specified number of days.

    Args:
        days: Number of days to schedule
        timed_missions: Dictionary of mission time slots from insert_mission
        input_duration_mission: Duration mapping for each mission
        twelve_night: Night operation flags

    Returns:
        mission_hapash: Dictionary mapping days to list of missions
    """
    range_days = range(1, days + 1)
    keys = [f"mission_hapash_{x:02d}" for x in range_days]
    missions = {}

    # Process each time slot based on mission duration
    # Time slots are processed in chronological order from 08:00

    def add_missions_for_time(missions, timed_missions, input_duration_mission, duration, slot_idx, range_days):
        """Add missions for a specific duration and slot index."""
        for name_mis in timed_missions:
            if input_duration_mission.get(name_mis) == duration:
                if slot_idx < len(timed_missions[name_mis]):
                    slot = timed_missions[name_mis][slot_idx]
                    missions[slot] = [
                        f"{slot[:-10]}_{x:02d}{slot[-10:]}"
                        for x in range_days
                    ]

    # Time progression through the day (starting at 08:00)
    time_schedule = [
        # 08:00
        (2, 0), (3, 0), (4, 0), (6, 0), (8, 0), (12, 0),
        # 10:00
        (2, 1),
        # 11:00
        (3, 1),
        # 12:00
        (2, 2), (4, 1),
        # 14:00
        (2, 3), (3, 2), (6, 1),
        # 16:00
        (2, 4), (4, 2), (8, 1),
        # 17:00
        (3, 3),
        # 18:00
        (2, 5),
        # 20:00
        (2, 6), (3, 4), (4, 3), (6, 2),
        # 22:00
        (2, 7),
        # 23:00
        (3, 5),
        # 00:00 (2400)
        (2, 8), (4, 4), (8, 2),
        # 02:00
        (2, 9), (3, 6), (6, 3),
        # 04:00
        (2, 10), (4, 5),
        # 05:00
        (3, 7),
        # 06:00
        (2, 11),
    ]

    for name_mis in timed_missions:
        duration = input_duration_mission.get(name_mis)
        if duration:
            for slot_idx in range(len(timed_missions[name_mis])):
                slot = timed_missions[name_mis][slot_idx]
                missions[slot] = [
                    f"{slot[:-10]}_{x:02d}{slot[-10:]}"
                    for x in range_days
                ]

    # Handle 12-hour night missions separately
    for name_mis in timed_missions:
        if input_duration_mission.get(name_mis) == 12:
            if twelve_night.get(name_mis) == 'yes' and len(timed_missions[name_mis]) > 1:
                slot = timed_missions[name_mis][1]
                missions[slot] = [
                    f"{slot[:-10]}_{x:02d}{timed_missions[name_mis][0][-10:]}"
                    for x in range_days
                ]

    # Flatten all values into a single list
    values = [item for sublist in list(missions.values()) for item in sublist]

    # Distribute missions across days
    days_int = int(days)
    mission_hapash = {}

    for mis_idx in range(days_int):
        lst = values[mis_idx::days_int]
        mission_hapash[keys[mis_idx]] = lst

    return mission_hapash
