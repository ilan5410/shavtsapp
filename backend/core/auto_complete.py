"""
auto_complete.py - Main scheduling algorithm

The core algorithm that automatically assigns soldiers to missions
based on constraints, fairness, and availability.
"""

import random
import re
import time
from statistics import mean


def auto_complete(all_mahzor, dic_sof_missions_name_incomplete, input_same_mahzor_mission,
                  grosse_liste, indi_hapash, mission_hapash, input_nb_mefakdim_mission,
                  input_nb_soldiers_mission, nb_mahzor, input_duration_mission,
                  input_rest_hours_mission, merged, progress_callback=None):
    """
    Main auto-complete scheduling algorithm.

    Args:
        all_mahzor: List of all soldier identifiers
        dic_sof_missions_name_incomplete: Pre-assigned missions (user input)
        input_same_mahzor_mission: Same-mahzor requirements
        grosse_liste: Master list of available combinations
        indi_hapash: Individual soldier availability
        mission_hapash: Mission structure by day
        input_nb_mefakdim_mission: Commander requirements
        input_nb_soldiers_mission: Soldier requirements
        nb_mahzor: Number of mahzorim
        input_duration_mission: Mission durations
        input_rest_hours_mission: Rest requirements
        merged: Name-to-ID mappings
        progress_callback: Optional callback for progress updates

    Returns:
        dic_sof_missions: Final mission assignments (IDs)
        repos: Rest tracking
        dic_sof_mis_name: Final mission assignments (names)
        dico_names: Tracking of missions per soldier
    """

    def get_last(input_duration_mission, mission_hapash):
        """Identify missions after which rest is needed."""
        durations = list(input_duration_mission.values())
        counts = {
            'deux': durations.count(2),
            'trois': durations.count(3),
            'quatre': durations.count(4),
            'six': durations.count(6),
            'huit': durations.count(8),
            'douze': durations.count(12)
        }

        time_list = []

        if counts['deux'] > 0:
            time_list.extend(['0800_1000', '1600_1800', '2000_2200', '2000_0200', '0400_0600'])
        if counts['trois'] > 0:
            time_list.extend(['0800_1100', '1400_1700', '2000_2300', '0200_0500'])
        if counts['quatre'] > 0:
            time_list.extend(['0800_1200', '2400_0400'])
        elif counts['deux'] > 0:
            time_list.extend(['1000_1200', '0200_0400'])
        if counts['six'] > 0:
            time_list.extend(['0800_1400', '2000_0200'])
        elif counts['trois'] > 0:
            time_list.extend(['1100_1400', '2300_0200'])
        elif counts['deux'] > 0:
            time_list.extend(['1200_1400', '2400_0200'])
        if counts['huit'] > 0:
            time_list.extend(['0800_1600', '1600_2400', '2400_0800'])
        else:
            if counts['quatre'] > 0:
                time_list.extend(['1200_1600', '2000_2400'])
            elif counts['deux'] > 0:
                time_list.extend(['1400_1600', '2200_2400'])
            if counts['six'] > 0:
                time_list.extend(['0200_0800'])
            elif counts['quatre'] > 0:
                time_list.extend(['0400_0800'])
            elif counts['trois'] > 0:
                time_list.extend(['0500_0800'])
            elif counts['deux'] > 0:
                time_list.extend(['0600_0800'])
        if counts['douze'] > 0:
            time_list.extend(['0800_2000'])
        else:
            if counts['six'] > 0:
                time_list.extend(['1400_2000'])
            elif counts['quatre'] > 0:
                time_list.extend(['1600_2000'])
            elif counts['trois'] > 0:
                time_list.extend(['1700_2000'])
            elif counts['deux'] > 0:
                time_list.extend(['1800_2000'])

        last = []
        mission_list = mission_hapash.get('mission_hapash_01', [])
        for x in time_list:
            for i in reversed(range(len(mission_list))):
                if x in mission_list[i]:
                    last.append(mission_list[i])
                    break

        return last

    def impossible_or_not_gen(repos):
        """Get soldiers with maximum rest."""
        if not repos:
            return []
        maxval = max(repos.values())
        if maxval >= 0:
            return [k for k, v in repos.items() if v == maxval]
        return []

    def get_soldier(mesimot, type_mission, grosse_liste, mahzor, indi_hapash, type_compile, nb_mahzor):
        """Get relevant soldiers from grosse_liste."""
        pattern = re.compile(''.join(['.*', mesimot, '.'] + list(type_compile) + ['.*']))
        liste_mission = list(filter(pattern.match, grosse_liste))

        if '_khapash' in type_compile:
            type_compile_0 = (type_compile[0], '_nahag')
            r = re.compile(''.join(['.*', mesimot, '.'] + list(type_compile_0) + ['.*']))
            liste_mission_0 = list(filter(r.match, grosse_liste))

            type_compile_1 = (type_compile[0], '_hamal')
            r = re.compile(''.join(['.*', mesimot, '.'] + list(type_compile_1) + ['.*']))
            liste_mission_1 = list(filter(r.match, grosse_liste))

            li = list(set(liste_mission_0).union(liste_mission_1))
            liste_mission = list(set(liste_mission).union(li))

        return liste_mission

    def adapt_repos(mesimot, chosen, repos, last, input_duration_mission, input_rest_hours_mission):
        """Update rest tracking after each mission."""
        for xxx in last:
            if all(x in mesimot for x in [xxx[:-13], xxx[-9:]]):
                for key in repos:
                    repos[key] += min(input_duration_mission.values())

        # Check various time slots and update rest
        time_slots_by_duration = {
            2: ["0800_1000", "1000_1200", "1200_1400", "1400_1600", "1600_1800",
                "1800_2000", "2000_2200", "2200_2400", "2400_0200", "0200_0400",
                "0400_0600", "0600_0800"],
            3: ["0800_1100", "1100_1400", "1400_1700", "1700_2000", "2000_2300",
                "2300_0200", "0200_0500", "0500_0800"],
            4: ["0800_1200", "1200_1600", "1600_2000", "2000_2400", "2400_0400", "0400_0800"],
            6: ["0800_1400", "1400_2000", "2000_0200", "0200_0800"],
            8: ["0800_1600", "1600_2400", "2400_0800"],
            12: ["0800_2000", "2000_0800"]
        }

        for duration, hours_list in time_slots_by_duration.items():
            for hours in hours_list:
                for name_mis in input_duration_mission:
                    if input_duration_mission[name_mis] == duration:
                        if all(x in mesimot for x in [name_mis, hours]):
                            repos[chosen] = -input_rest_hours_mission.get(name_mis, 4) - duration

        return repos

    def get_available(repos, grosse_liste, indi_hapash):
        """Get available soldiers in each mahzor."""
        available_hapash = {}
        available_mefaked = {}

        if repos:
            rested_soldiers_gen = impossible_or_not_gen(repos)
            if rested_soldiers_gen:
                for key in rested_soldiers_gen:
                    if key in indi_hapash:
                        grosse_liste.extend(indi_hapash[key])
                for elements in rested_soldiers_gen:
                    del repos[elements]

        available = ['m' + x.split('00_m')[1] for x in grosse_liste if '00_m' in x]
        available = list(dict.fromkeys(available))

        for i in range(1, nb_mahzor + 1):
            hapash_list = [x for x in available if f"mahzor_{i}" in x and
                           any(j in x for j in ['khapash', 'nahag', 'hamal'])]
            mefaked_list = [x for x in available if f"mahzor_{i}" in x and 'mefaked' in x]

            available_hapash[f'mahzor_{i}'] = len(hapash_list)
            available_mefaked[f'mahzor_{i}'] = len(mefaked_list)

        return repos, grosse_liste, available_hapash, available_mefaked

    def get_next_mahzor_2(input_same_mahzor_mission, mesimot, repos, grosse_liste,
                          indi_hapash, mahzor, mahzorim, input_nb_mefakdim_mission,
                          input_nb_soldiers_mission):
        """Check which mahzorim can complete the mission."""
        nb_needed_soldiers = 0
        nb_needed_mefakdim = 0

        for mis in input_same_mahzor_mission:
            if mis in mesimot:
                repos, grosse_liste, available_hapash, available_mefaked = \
                    get_available(repos, grosse_liste, indi_hapash)

                for key in input_nb_soldiers_mission:
                    if key in mesimot:
                        nb_needed_soldiers = input_nb_soldiers_mission[key]

                for key in input_nb_mefakdim_mission:
                    if key in mesimot:
                        nb_needed_mefakdim = input_nb_mefakdim_mission[key]

                possible = {}
                for keys in available_hapash:
                    if (available_hapash[keys] >= nb_needed_soldiers and
                            available_mefaked[keys] >= nb_needed_mefakdim):
                        possible[keys] = 1
                    else:
                        possible[keys] = 0

        if 'possible' not in locals():
            return mahzorim

        return [x for x in mahzorim if possible.get(x, 0) == 1]

    def get_mahzor_3(dico_names, mahzorim):
        """Select mahzor with fewest average missions."""
        dico_names_count = {name: len(dico_names[name]) for name in dico_names}
        average = {}

        for xxx in mahzorim:
            dict_mahzor_count = {k: v for k, v in dico_names_count.items()
                                 if (xxx in k and 'mefaked' not in k)}
            if dict_mahzor_count:
                average[xxx] = mean(list(dict_mahzor_count.values()))
            else:
                average[xxx] = 0

        return average

    def get_array_minimum(dico_names, liste_mission):
        """Choose soldier with fewest missions."""
        dico_names_count = {name: len(dico_names[name]) for name in dico_names}
        dico_names_count_pertinent = {}

        for name in liste_mission:
            if any(item in name for item in ['khapash', 'mefaked']):
                key = name[-18:]
                if key in dico_names_count:
                    dico_names_count_pertinent[key] = dico_names_count[key]
            if any(item in name for item in ['nahag', 'hamal']):
                key = name[-16:]
                if key in dico_names_count:
                    dico_names_count_pertinent[key] = dico_names_count[key]

        if not dico_names_count_pertinent:
            return []

        temp = min(dico_names_count_pertinent.values())
        return [key for key in dico_names_count_pertinent
                if dico_names_count_pertinent[key] == temp]

    def get_array_diverse(dico_names, mesimot, divers, liste_mission, dico_names_count):
        """Choose soldier who has done this mission the fewest times."""
        for i in dico_names:
            for iii in dico_names[i]:
                divers[i] = iii.count(mesimot[:6])

        divers_liste_mission = {}
        for name in liste_mission:
            if any(item in name for item in ['khapash', 'mefaked']):
                key = name[-18:]
                if key in dico_names_count:
                    divers_liste_mission[key] = dico_names_count[key]
            if any(item in name for item in ['nahag', 'hamal']):
                key = name[-16:]
                if key in dico_names_count:
                    divers_liste_mission[key] = dico_names_count[key]

        if not divers_liste_mission:
            return []

        temp = min(divers_liste_mission.values())
        return [key for key in divers_liste_mission if divers_liste_mission[key] == temp]

    def get_array_soldiers(input_same_mahzor_mission, mesimot, grosse_liste,
                           mahzor, indi_hapash, nb_mahzor):
        """Get array of relevant soldiers for this mission."""
        liste_mission = []

        for mis in input_same_mahzor_mission:
            if mis in mesimot:
                same_mahzor_req = input_same_mahzor_mission[mis]

                # Khapash for first mission without same mahzor requirement
                if same_mahzor_req == 'no' and any(item in mesimot for item in ['first', 'zero']):
                    type_compile = (mahzor, '_khapash')
                    liste_mission = get_soldier(mesimot, ['first', 'zero'], grosse_liste,
                                                mahzor, indi_hapash, type_compile, nb_mahzor)

                # Khapash for first mission with same mahzor requirement
                if same_mahzor_req == 'yes' and 'first' in mesimot:
                    type_compile = (mahzor, '_khapash')
                    liste_mission = get_soldier(mesimot, ['first', 'zero'], grosse_liste,
                                                mahzor, indi_hapash, type_compile, nb_mahzor)

                # Khapash for subsequent positions with same mahzor
                if same_mahzor_req == 'yes' and not any(item in mesimot for item in ['first', 'nahag', 'hamal']):
                    type_compile = (mahzor, '_khapash')
                    type_mission = ['second', 'third', 'fourth', 'fifth', 'sixth', 'seventh']
                    liste_mission = get_soldier(mesimot, type_mission, grosse_liste,
                                                mahzor, indi_hapash, type_compile, nb_mahzor)

                # Khapash for subsequent positions without same mahzor requirement
                if same_mahzor_req == 'no' and not any(item in mesimot for item in ['first', 'zero']):
                    type_compile = ('.*', '_khapash..$')
                    type_mission = ['second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth']
                    liste_mission = get_soldier(mesimot, type_mission, grosse_liste,
                                                mahzor, indi_hapash, type_compile, nb_mahzor)

                # Hamal
                if 'hamal' in mesimot:
                    type_compile = ('.*', '_hamal..$')
                    liste_mission = get_soldier(mesimot, [''], grosse_liste,
                                                mahzor, indi_hapash, type_compile, nb_mahzor)

                # Nahag
                if 'nahag' in mesimot:
                    type_compile = ('.*', '_nahag..$')
                    liste_mission = get_soldier(mesimot, [''], grosse_liste,
                                                mahzor, indi_hapash, type_compile, nb_mahzor)

        # Mefaked
        if 'mefaked' in mesimot:
            type_compile = (mahzor, '_mefaked')
            liste_mission = get_soldier(mesimot, ['mefaked'], grosse_liste,
                                        mahzor, indi_hapash, type_compile, nb_mahzor)

        return liste_mission

    def get_assigned(grosse_liste, dic_sof_missions_name_incomplete, merged, nb_mahzor):
        """Process pre-assigned missions and remove from grosse_liste."""
        if not dic_sof_missions_name_incomplete:
            return grosse_liste

        # Process pre-assigned missions similar to original logic
        # This is a simplified version that removes assigned combinations
        for mission_key, soldier_name in dic_sof_missions_name_incomplete.items():
            # Remove this mission from available combinations
            grosse_liste = [x for x in grosse_liste if mission_key not in x]

        return grosse_liste

    def get_dic_sof_mis_name(dic_sof_missions, merged):
        """Convert mission IDs to names."""
        dic_sof_mis_name = {}

        for mission_key, soldier_id in dic_sof_missions.items():
            # Find the name from merged using the soldier_id
            for mahzor_key in merged:
                for type_sol in merged[mahzor_key]:
                    if soldier_id in merged[mahzor_key][type_sol]:
                        dic_sof_mis_name[mission_key] = merged[mahzor_key][type_sol][soldier_id]
                        break

        return dic_sof_mis_name

    # Initialize tracking structures
    dico_names = {}
    dico_names_count = {}
    divers = {}
    dic_sof_missions = {}

    for names in all_mahzor:
        dico_names_count[names] = 0
        dico_names[names] = [""]
        divers[names] = [""]

    repos = {}
    mahzorim = [f'mahzor_{x}' for x in range(1, nb_mahzor + 1)]

    last = get_last(input_duration_mission, mission_hapash)

    mahzor = random.choice(mahzorim) if mahzorim else 'mahzor_1'

    # Remove pre-assigned missions from grosse_liste
    grosse_liste = get_assigned(grosse_liste, dic_sof_missions_name_incomplete, merged, nb_mahzor)

    # Main scheduling loop
    total_missions = sum(len(v) for v in mission_hapash.values())
    processed = 0

    for value in mission_hapash.values():
        for mesimot in value:
            processed += 1

            # Report progress
            if progress_callback:
                progress_callback(processed, total_missions)

            # If user has already assigned this mission
            if mesimot in dic_sof_missions_name_incomplete:
                # Find the ID for this name
                name = dic_sof_missions_name_incomplete[mesimot]
                for mahzor_key in merged:
                    for type_sol in merged[mahzor_key]:
                        for sid, sname in merged[mahzor_key][type_sol].items():
                            if sname == name:
                                mahzor = mahzor_key
                                chosen = sid
                                dic_sof_missions[mesimot] = chosen
                                break
            else:
                # Select mahzor
                mahzor_possible = get_next_mahzor_2(
                    input_same_mahzor_mission, mesimot, repos, grosse_liste,
                    indi_hapash, mahzor, mahzorim, input_nb_mefakdim_mission,
                    input_nb_soldiers_mission
                )

                timeout_start = time.time()
                while not mahzor_possible:
                    mahzor_possible = get_next_mahzor_2(
                        input_same_mahzor_mission, mesimot, repos, grosse_liste,
                        indi_hapash, mahzor, mahzorim, input_nb_mefakdim_mission,
                        input_nb_soldiers_mission
                    )
                    if time.time() - timeout_start > 10:
                        # Timeout - use any available mahzor
                        mahzor_possible = mahzorim
                        break

                # Get average missions per mahzor
                average = get_mahzor_3(dico_names, mahzorim)

                # Change mahzor for new missions or if same mahzor not required
                for mis in input_same_mahzor_mission:
                    if mis in mesimot:
                        if any(item in mesimot for item in ['first', 'zero']) or \
                                input_same_mahzor_mission[mis] == 'no':

                            key_dico = list(average.keys())
                            val_dico = list(average.values())

                            if val_dico:
                                mahzor_0 = key_dico[val_dico.index(min(val_dico))]
                                mahzor = mahzor_0[:8]
                                average_0 = {k: v for k, v in average.items() if mahzor not in k}

                                timeout_start = time.time()
                                while mahzor not in mahzor_possible:
                                    average_0 = {k: v for k, v in average_0.items() if mahzor not in k}
                                    if not average_0:
                                        break

                                    key_dico = list(average_0.keys())
                                    val_dico = list(average_0.values())
                                    mahzor_0 = key_dico[val_dico.index(min(val_dico))]
                                    mahzor = mahzor_0[:8]

                                    if time.time() - timeout_start > 10:
                                        break

                # Get array of relevant soldiers
                liste_mission = get_array_soldiers(
                    input_same_mahzor_mission, mesimot, grosse_liste,
                    mahzor, indi_hapash, nb_mahzor
                )

                # Select soldier
                list_less_mis = get_array_minimum(dico_names, liste_mission)
                list_variety = get_array_diverse(dico_names, mesimot, divers,
                                                  liste_mission, dico_names_count)

                final_list = list(set(list_less_mis).intersection(list_variety))
                if not final_list:
                    final_list = list_less_mis

                if final_list:
                    name = random.choice(final_list)
                    chosen = name[-18:] if len(name) >= 18 else name
                elif liste_mission:
                    name = random.choice(liste_mission)
                    chosen = name[-18:] if len(name) >= 18 else name
                else:
                    # No available soldier - skip this mission
                    continue

                dic_sof_missions[mesimot] = chosen

            # Track assignment
            if 'chosen' in locals() and chosen in dico_names:
                dico_names[chosen].append(mesimot)

            # Remove mission from available lists
            grosse_liste = [x for x in grosse_liste if mesimot not in x]

            # Remove soldier from available lists (for this time slot)
            if 'chosen' in locals():
                grosse_liste = [x for x in grosse_liste if chosen not in x]

            # Remove from individual lists
            for key in indi_hapash:
                indi_hapash[key] = [x for x in indi_hapash[key] if mesimot not in x]

            # Update rest tracking
            if 'chosen' in locals():
                repos = adapt_repos(mesimot, chosen, repos, last,
                                    input_duration_mission, input_rest_hours_mission)

    # Convert to names
    dic_sof_mis_name = get_dic_sof_mis_name(dic_sof_missions, merged)

    return dic_sof_missions, repos, dic_sof_mis_name, dico_names
