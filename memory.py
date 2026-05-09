def firstfit(process_list, hole_list):
    for process in process_list:
        placed_segments = []
        all_segments_fit = True
        
        for segment in process['Segments Data']:
            allocated_this_seg = False
            for hole in hole_list:
                if segment['seg size'] <= hole['hole size']:
                    segment['base'] = hole['address']
                    placed_segments.append({'segment_ref': segment,'hole_ref': hole,'size': segment['seg size']})
                    hole['address'] += segment['seg size']
                    hole['hole size'] -= segment['seg size']
                    allocated_this_seg = True
                    break
            
            if not allocated_this_seg:
                all_segments_fit = False
                break
        if not all_segments_fit:
            for item in placed_segments:
                item['hole_ref']['address'] -= item['size']
                item['hole_ref']['hole size'] += item['size']
                item['segment_ref']['base'] = None
            
            print(f"Warning: Process {process['Process Name']} failed. Rolled back memory.")
#================================================================================================================#
def bestfit(process_list, hole_list):
    for process in process_list:
        placed_segments = []
        all_segments_fit = True
        for segment in process['Segments Data']:
            best_hole = None
            best_size = float('inf')
            for hole in hole_list:
                if hole['hole size'] >= segment['seg size']:
                    if hole['hole size'] < best_size:
                        best_size = hole['hole size']
                        best_hole = hole
            if best_hole is not None:
                segment['base'] = best_hole['address']
                placed_segments.append({
                    'segment_ref': segment,
                    'hole_ref': best_hole,
                    'size': segment['seg size']
                })
                best_hole['address'] += segment['seg size']
                best_hole['hole size'] -= segment['seg size']
            else:
                all_segments_fit = False
                break
        if not all_segments_fit:
            for item in placed_segments:
                item['hole_ref']['address'] -= item['size']
                item['hole_ref']['hole size'] += item['size']
                item['segment_ref']['base'] = None
            
            print(f"Warning: Process {process['Process Name']} failed Best-Fit. Memory rolled back.")
#================================================================================================================#
def conchole(hole_list):
    hole_list.sort(key=lambda x: x['address'])

    i = 0
    while i < len(hole_list) - 1:
        current_hole = hole_list[i]
        next_hole = hole_list[i + 1]
        if current_hole['address'] + current_hole['hole size'] >= next_hole['address']:
            new_end = max(current_hole['address'] + current_hole['hole size'],
                          next_hole['address'] + next_hole['hole size'])
            current_hole['hole size'] = new_end - current_hole['address']
            hole_list.pop(i + 1)
                    
        else:
            i += 1
#================================================================================================================#
def deallocate(process_list, hole_list, processname):
    targets = [p for p in process_list if p['Process Name'] == processname]

    if not targets:
        return False, f"Process {processname} not found."

    for process in targets:
        for segment in process['Segments Data']:
            if segment['base'] is not None:
                hole_list.append({'address': segment['base'], 'hole size': segment['seg size']})
                segment['base'] = None
        process_list.remove(process)

    conchole(hole_list)
    return True, f"Process {processname} deallocated and memory merged."
#================================================================================================================#
     


