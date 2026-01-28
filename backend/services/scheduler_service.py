"""
scheduler_service.py - Service layer for scheduling operations

Wraps the core algorithms and provides a clean interface for the API.
"""

from ..core import (
    insert_mission,
    cama_yamim,
    get_mahzorim_hayalim_mefakdim,
    get_grosse_liste,
    get_unavailable,
    indi_mis,
    assign_name_to_mat,
    auto_complete
)


class SchedulerService:
    """Service for scheduling operations."""

    def __init__(self):
        self.last_progress = 0

    def prepare_mission_data(self, missions):
        """
        Prepare mission data from database models for the algorithm.

        Args:
            missions: List of Mission model instances

        Returns:
            Tuple of lists for algorithm input
        """
        mission_numbers = list(range(1, len(missions) + 1))
        names = [m.name for m in missions]
        durations = [m.duration for m in missions]
        night_ops = ['yes' if m.night_ops else 'no' for m in missions]
        minimum_rest = [m.min_rest for m in missions]
        nb_hapashim = [m.nb_hapashim for m in missions]
        nb_mefakdim = [m.nb_mefakdim for m in missions]
        nb_nahagim = [m.nb_nahagim for m in missions]
        nb_hamalistim = [m.nb_hamalistim for m in missions]
        same_mahzor = ['yes' if m.same_mahzor else 'no' for m in missions]

        return (mission_numbers, names, durations, night_ops, minimum_rest,
                nb_hapashim, nb_mefakdim, nb_nahagim, nb_hamalistim, same_mahzor)

    def prepare_soldier_data(self, mahzorim_with_soldiers):
        """
        Prepare soldier data from database models for the algorithm.

        Args:
            mahzorim_with_soldiers: List of (Mahzor, [Soldiers]) tuples

        Returns:
            Tuple of (nb_mahzor, hapashim, mefakdim, nahagim, hamalistim)
        """
        nb_mahzor = len(mahzorim_with_soldiers)
        hapashim = {}
        mefakdim = {}
        nahagim = {}
        hamalistim = {}

        for idx, (mahzor, soldiers) in enumerate(mahzorim_with_soldiers):
            hapashim[idx] = [s.name for s in soldiers if s.soldier_type == 'hapash']
            mefakdim[idx] = [s.name for s in soldiers if s.soldier_type == 'mefaked']
            nahagim[idx] = [s.name for s in soldiers if s.soldier_type == 'nahag']
            hamalistim[idx] = [s.name for s in soldiers if s.soldier_type == 'hamal']

        return nb_mahzor, hapashim, mefakdim, nahagim, hamalistim

    def prepare_unavailability_data(self, unavailabilities):
        """
        Prepare unavailability data from database models for the algorithm.

        Args:
            unavailabilities: List of Unavailability model instances

        Returns:
            Tuple of lists for algorithm input
        """
        soldier_n = list(range(1, len(unavailabilities) + 1))
        name_soldier = [u.soldier.name for u in unavailabilities]
        pakal = [u.soldier.soldier_type for u in unavailabilities]
        day = [u.day for u in unavailabilities]

        # Convert hours to algorithm format (e.g., '0800_1300')
        hours = []
        for u in unavailabilities:
            start_str = f"{u.start_hour:02d}00"
            end_str = f"{u.end_hour:02d}00"
            hours.append(f"{start_str}_{end_str}")

        # Get mahzor numbers
        mehlaka_n = []
        for u in unavailabilities:
            mahzor_name = u.soldier.mahzor.name if u.soldier.mahzor else 'mahzor_1'
            # Extract number from mahzor name
            try:
                num = int(mahzor_name.split('_')[-1])
            except (ValueError, IndexError):
                num = 1
            mehlaka_n.append(num)

        return soldier_n, name_soldier, pakal, day, hours, mehlaka_n

    def generate_schedule(self, missions, mahzorim_with_soldiers, unavailabilities,
                          nb_days, pre_assigned=None, progress_callback=None):
        """
        Generate a complete schedule.

        Args:
            missions: List of Mission model instances
            mahzorim_with_soldiers: List of (Mahzor, [Soldiers]) tuples
            unavailabilities: List of Unavailability model instances
            nb_days: Number of days to schedule
            pre_assigned: Optional dict of pre-assigned missions {mission_key: soldier_name}
            progress_callback: Optional callback(current, total) for progress updates

        Returns:
            Dict containing:
            - assignments: Dict mapping mission slots to soldier names
            - stats: Statistics about the schedule
            - violations: List of constraint violations
        """
        if pre_assigned is None:
            pre_assigned = {}

        # Prepare mission data
        mission_data = self.prepare_mission_data(missions)

        # Process missions
        (input_duration_mission, input_rest_hours_mission, input_nb_soldiers_mission,
         input_same_mahzor_mission, input_nb_mefakdim_mission, timed_missions,
         twelve_night, input_nb_nahag_mission, input_nb_hamal_mission) = \
            insert_mission(*mission_data)

        # Generate time slots
        mission_hapash = cama_yamim(nb_days, timed_missions, input_duration_mission, twelve_night)

        # Prepare soldier data
        nb_mahzor, hapashim, mefakdim, nahagim, hamalistim = \
            self.prepare_soldier_data(mahzorim_with_soldiers)

        # Get soldier groupings
        all_mahzor, nb_mahzor, name_mehlaka = \
            get_mahzorim_hayalim_mefakdim(nb_mahzor, hapashim, mefakdim, nahagim, hamalistim)

        # Create master list
        grosse_liste = get_grosse_liste(mission_hapash, all_mahzor)

        # Process unavailabilities
        soldier_n, name_soldier, pakal, day, hours, mehlaka_n = \
            self.prepare_unavailability_data(unavailabilities)

        if soldier_n:  # Only if there are unavailabilities
            grosse_liste, chosen_names, un_name, mahzor = \
                get_unavailable(all_mahzor, grosse_liste, soldier_n, name_soldier,
                                pakal, day, hours, mehlaka_n, nb_mahzor)
        else:
            chosen_names = {}
            un_name = {}
            mahzor = {}
            for i in range(1, nb_mahzor + 1):
                key = f'mehlaka_{i}'
                chosen_names[key] = {t: [] for t in ['khapash', 'mefaked', 'nahag', 'hamal']}
                un_name[key] = {t: [] for t in ['khapash', 'mefaked', 'nahag', 'hamal']}
                mahzor[key] = {t: [x for x in all_mahzor if t in x and f'_{i}_' in x]
                               for t in ['khapash', 'mefaked', 'nahag', 'hamal']}

        # Create individual lists
        indi_hapash = indi_mis(all_mahzor, grosse_liste)

        # Create name mappings
        merged = assign_name_to_mat(un_name, chosen_names, name_mehlaka, mahzor, nb_mahzor)

        # Run auto-complete algorithm
        dic_sof_missions, repos, dic_sof_mis_name, dico_names = \
            auto_complete(all_mahzor, pre_assigned, input_same_mahzor_mission,
                          grosse_liste, indi_hapash, mission_hapash,
                          input_nb_mefakdim_mission, input_nb_soldiers_mission,
                          nb_mahzor, input_duration_mission, input_rest_hours_mission,
                          merged, progress_callback)

        # Calculate statistics
        stats = self._calculate_stats(dic_sof_mis_name, dico_names, nb_mahzor)

        # Check for violations
        violations = self._check_violations(dic_sof_mis_name, input_rest_hours_mission,
                                            input_same_mahzor_mission, merged)

        return {
            'assignments': dic_sof_mis_name,
            'assignments_by_id': dic_sof_missions,
            'stats': stats,
            'violations': violations,
            'mission_hapash': mission_hapash
        }

    def _calculate_stats(self, assignments, dico_names, nb_mahzor):
        """Calculate schedule statistics."""
        stats = {
            'total_assignments': len(assignments),
            'by_soldier': {},
            'by_mahzor': {}
        }

        # Count assignments per soldier
        soldier_counts = {}
        for mission, soldier in assignments.items():
            soldier_counts[soldier] = soldier_counts.get(soldier, 0) + 1

        stats['by_soldier'] = soldier_counts

        # Count by mahzor
        for i in range(1, nb_mahzor + 1):
            mahzor_key = f'mahzor_{i}'
            mahzor_total = sum(len([m for m in dico_names.get(k, []) if m])
                               for k in dico_names if mahzor_key in k)
            mahzor_soldiers = len([k for k in dico_names if mahzor_key in k])
            stats['by_mahzor'][mahzor_key] = {
                'total_missions': mahzor_total,
                'soldiers': mahzor_soldiers,
                'average': mahzor_total / mahzor_soldiers if mahzor_soldiers > 0 else 0
            }

        return stats

    def _check_violations(self, assignments, rest_requirements, same_mahzor_requirements, merged):
        """Check for constraint violations in the schedule."""
        violations = []

        # Check rest time violations
        soldier_missions = {}
        for mission_key, soldier_name in assignments.items():
            if soldier_name not in soldier_missions:
                soldier_missions[soldier_name] = []
            soldier_missions[soldier_name].append(mission_key)

        # Sort missions by time for each soldier and check rest
        for soldier, missions in soldier_missions.items():
            # Sort by day and time
            sorted_missions = sorted(missions, key=lambda x: (
                int(x.split('_')[-3]) if len(x.split('_')) > 3 else 0,
                int(x.split('_')[-2][:2]) if len(x.split('_')) > 2 else 0
            ))

            # Check rest between consecutive missions
            # This is a simplified check - full implementation would parse times properly
            if len(sorted_missions) > 1:
                # Could add detailed rest violation checking here
                pass

        # Check same_mahzor violations
        # Group assignments by mission base name and time slot
        mission_groups = {}
        for mission_key, soldier_name in assignments.items():
            # Extract base mission name (before position suffix)
            parts = mission_key.split('_')
            if len(parts) >= 4:
                base_name = parts[0]
                time_slot = '_'.join(parts[-3:])  # day + time
                group_key = f"{base_name}_{time_slot}"

                if group_key not in mission_groups:
                    mission_groups[group_key] = []
                mission_groups[group_key].append((mission_key, soldier_name))

        # Check each group for same_mahzor requirement
        for group_key, soldiers in mission_groups.items():
            base_name = group_key.split('_')[0]
            if same_mahzor_requirements.get(base_name) == 'yes':
                # Check if all soldiers are from the same mahzor
                mahzors = set()
                for _, soldier_name in soldiers:
                    for mahzor_key in merged:
                        for type_sol in merged[mahzor_key]:
                            if soldier_name in merged[mahzor_key][type_sol].values():
                                mahzors.add(mahzor_key)
                                break

                if len(mahzors) > 1:
                    violations.append({
                        'type': 'same_mahzor',
                        'mission': group_key,
                        'soldiers': [s[1] for s in soldiers],
                        'message': f'Soldiers from different mahzorim assigned to {base_name}'
                    })

        return violations

    def parse_schedule_for_timetable(self, schedule_data, missions, nb_days):
        """
        Parse schedule data into a timetable-friendly format.

        Args:
            schedule_data: Schedule data from generate_schedule
            missions: List of Mission models
            nb_days: Number of days

        Returns:
            Dict with timetable structure
        """
        assignments = schedule_data.get('assignments', {})

        # Create timetable structure
        timetable = {
            'days': [],
            'missions': [m.name for m in missions]
        }

        for day in range(1, nb_days + 1):
            day_data = {
                'day': day,
                'slots': {}
            }

            for mission in missions:
                mission_name = mission.name
                day_data['slots'][mission_name] = []

                # Find all assignments for this mission on this day
                for key, soldier in assignments.items():
                    if mission_name in key and f'_{day:02d}_' in key:
                        # Extract time and position
                        parts = key.split('_')
                        position = None
                        time_slot = None

                        for p in ['zero', 'first', 'second', 'third', 'fourth',
                                  'fifth', 'mefaked', 'nahag', 'hamal']:
                            if p in key:
                                position = p
                                break

                        # Get time from key
                        time_slot = '_'.join(parts[-2:]) if len(parts) >= 2 else ''

                        day_data['slots'][mission_name].append({
                            'position': position,
                            'soldier': soldier,
                            'time': time_slot,
                            'key': key
                        })

            timetable['days'].append(day_data)

        return timetable
