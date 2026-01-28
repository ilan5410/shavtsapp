"""
insert_mission.py - Mission validation and expansion

Takes mission parameters and expands them into individual timed slots
with proper personnel assignments (first, second, third, mefaked, nahag, hamal).
"""


def insert_mission(
        mission_numbers,
        names,
        durations,
        night_ops,
        minimum_rest,
        nb_hapashim,
        nb_mefakdim,
        nb_nahagim,
        nb_hamalistim,
        same_mahzor):
    """
    Process mission definitions and expand them into detailed slot assignments.

    Args:
        mission_numbers: List of mission numbers [1, 2, 3, ...]
        names: List of mission names
        durations: List of durations in hours (2, 3, 4, 6, 8, 12)
        night_ops: List of 'yes'/'no' for night operations
        minimum_rest: List of minimum rest hours after each mission
        nb_hapashim: List of regular soldiers needed per mission
        nb_mefakdim: List of commanders needed per mission
        nb_nahagim: List of drivers needed per mission
        nb_hamalistim: List of radio operators needed per mission
        same_mahzor: List of 'yes'/'no' for same unit requirement

    Returns:
        Tuple of dictionaries with processed mission data
    """
    input_duration_mission = {}
    input_rest_hours_mission = {}
    name_mission = []
    input_nb_soldiers_mission = {}
    input_same_mahzor_mission = {}
    input_nb_mefakdim_mission = {}
    input_nb_nahag_mission = {}
    input_nb_hamal_mission = {}
    timed_missions = {}
    twelve_night = {}

    input_nb_mis = mission_numbers[-1] if mission_numbers else 0

    for idx in range(input_nb_mis):
        input_duration_mission[names[idx]] = durations[idx]
        input_rest_hours_mission[names[idx]] = minimum_rest[idx]
        twelve_night[names[idx]] = night_ops[idx]
        input_nb_soldiers_mission[names[idx]] = nb_hapashim[idx]
        input_nb_mefakdim_mission[names[idx]] = nb_mefakdim[idx]
        input_nb_nahag_mission[names[idx]] = nb_nahagim[idx]
        input_nb_hamal_mission[names[idx]] = nb_hamalistim[idx]
        input_same_mahzor_mission[names[idx]] = same_mahzor[idx]

    for name_mis in names:
        # Non-12-hour missions don't have night ops consideration
        if input_duration_mission.get(name_mis, 0) != 12:
            twelve_night[name_mis] = 'no'

        # Handle single soldier missions (zero position)
        if input_nb_soldiers_mission.get(name_mis) == 1:
            zero_name = f'{name_mis}_zero'
            input_nb_soldiers_mission[zero_name] = input_nb_soldiers_mission.pop(name_mis)
            input_nb_mefakdim_mission[zero_name] = input_nb_mefakdim_mission.pop(name_mis)
            input_duration_mission[zero_name] = input_duration_mission.pop(name_mis)
            input_rest_hours_mission[zero_name] = input_rest_hours_mission.pop(name_mis)
            input_nb_nahag_mission[zero_name] = input_nb_nahag_mission.pop(name_mis)
            input_nb_hamal_mission[zero_name] = input_nb_hamal_mission.pop(name_mis)

            if input_duration_mission.get(zero_name) == 12:
                twelve_night[zero_name] = twelve_night.pop(name_mis, 'no')

        if input_nb_soldiers_mission.get(name_mis, 0) in [0, 1]:
            name_mission.append(name_mis)

        # Handle multiple soldiers (first, second, third, etc.)
        if input_nb_soldiers_mission.get(name_mis, 0) > 1:
            save_duration = input_duration_mission.get(name_mis)
            save_twelve = twelve_night.get(name_mis)
            save_rest = input_rest_hours_mission.get(name_mis)

            rank = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth"]
            l_rank = rank[:input_nb_soldiers_mission[name_mis]]
            new_missions = [f'{name_mis}_{x}' for x in l_rank]

            name_mission.extend(new_missions)

            for new_mis in new_missions:
                input_duration_mission[new_mis] = save_duration
                twelve_night[new_mis] = save_twelve
                input_rest_hours_mission[new_mis] = save_rest

        # Handle mefaked position
        if input_nb_mefakdim_mission.get(name_mis) == 1:
            save_duration = input_duration_mission.get(name_mis)
            save_twelve = twelve_night.get(name_mis)
            save_rest = input_rest_hours_mission.get(name_mis)

            new_missions = [f'{name_mis}_mefaked']
            name_mission.extend(new_missions)

            for new_mis in new_missions:
                input_duration_mission[new_mis] = save_duration
                twelve_night[new_mis] = save_twelve
                input_rest_hours_mission[new_mis] = save_rest

        # Handle nahag position
        if input_nb_nahag_mission.get(name_mis) == 1:
            save_duration = input_duration_mission.get(name_mis)
            save_twelve = twelve_night.get(name_mis)
            save_rest = input_rest_hours_mission.get(name_mis)

            new_missions = [f'{name_mis}_nahag']
            name_mission.extend(new_missions)

            for new_mis in new_missions:
                input_duration_mission[new_mis] = save_duration
                twelve_night[new_mis] = save_twelve
                input_rest_hours_mission[new_mis] = save_rest

        # Handle hamal position
        if input_nb_hamal_mission.get(name_mis) == 1:
            save_duration = input_duration_mission.get(name_mis)
            save_twelve = twelve_night.get(name_mis)
            save_rest = input_rest_hours_mission.get(name_mis)

            if input_nb_soldiers_mission.get(name_mis, 0) > 1:
                input_duration_mission.pop(name_mis, None)
                input_rest_hours_mission.pop(name_mis, None)

            new_missions = [f'{name_mis}_hamal']
            name_mission.extend(new_missions)

            for new_mis in new_missions:
                input_duration_mission[new_mis] = save_duration
                twelve_night[new_mis] = save_twelve
                input_rest_hours_mission[new_mis] = save_rest

    # Time slot definitions for different durations
    time_slots = {
        2: ['_0800_1000', '_1000_1200', '_1200_1400', '_1400_1600', '_1600_1800', '_1800_2000',
            '_2000_2200', '_2200_2400', '_2400_0200', '_0200_0400', '_0400_0600', '_0600_0800'],
        3: ['_0800_1100', '_1100_1400', '_1400_1700', '_1700_2000', '_2000_2300', '_2300_0200',
            '_0200_0500', '_0500_0800'],
        4: ['_0800_1200', '_1200_1600', '_1600_2000', '_2000_2400', '_2400_0400', '_0400_0800'],
        6: ['_0800_1400', '_1400_2000', '_2000_0200', '_0200_0800'],
        8: ['_0800_1600', '_1600_2400', '_2400_0800'],
        12: ['_0800_2000', '_2000_0800'],
        '12_day': ['_0800_2000']
    }

    for name_mis in input_duration_mission:
        duration = input_duration_mission[name_mis]
        is_twelve_night = twelve_night.get(name_mis) == 'yes'

        if duration == 12 and not is_twelve_night:
            slots = time_slots['12_day']
        else:
            slots = time_slots.get(duration, [])

        timed_missions[name_mis] = [f'{name_mis}{slot}' for slot in slots]

    # Filter to only include missions with proper positions
    valid_positions = ['_zero', '_first', '_second', '_third', '_fourth', '_fifth',
                       '_mefaked', '_nahag', '_hamal']
    timed_missions = {k: v for k, v in timed_missions.items()
                      if any(pos in k for pos in valid_positions)}

    return (
        input_duration_mission,
        input_rest_hours_mission,
        input_nb_soldiers_mission,
        input_same_mahzor_mission,
        input_nb_mefakdim_mission,
        timed_missions,
        twelve_night,
        input_nb_nahag_mission,
        input_nb_hamal_mission
    )
