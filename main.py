import memory
import sys
import os
if sys.stdin is None:
    sys.stdin = open(os.devnull, 'r')

memorysize = int(input("Enter Memory size: "))
numProcess = int(input("Hello!, Please enter number of Processes: "))
process_list = []
for x in range(numProcess):
    processname = input(f"enter process{x+1} name: ")
    numsegment = int(input("enter number of segments: "))
    segment_list = []
    for y in range(numsegment):
        segmentname = input(f"Enter segment {y+1}: ")
        segmentsize = int(input("enter size of Segment: "))
        segment_list.append({"name": segmentname, "seg size": segmentsize, "base": None})
        
    processDic = {"Process Name": processname, "Number of Segment": numsegment, "Segments Data": segment_list}
    process_list.append(processDic)
numHoles = int(input("Please enter number of holes: "))
hole_list = []
for x in range(numHoles):
    holeADDr = int(input(f"Enter start address of Hole {x+1}: "))
    holeSize = int(input(f"Enter size of Hole {x+1}: "))
    if holeADDr + holeSize > memorysize:
        holeSize = memorysize - holeADDr
    hole_list.append({"address": holeADDr, "hole size": holeSize})
print("\n======================================================")
print("Choose Allocation Method:")
print("1. First-Fit")
print("2. Best-Fit")
choice = input("Enter 1 or 2: ")

if choice == '1':
    memory.firstfit(process_list, hole_list)
elif choice == '2':
    memory.bestfit(process_list, hole_list)
else:
    print("Invalid choice! Defaulting to First-Fit.")
    memory.firstfit(process_list, hole_list)
def print_memory_state():
    print("\n" + "="*55)
    print("SEGMENT TABLES")
    print("="*55)
    for process in process_list:
        allocated = any(s['base'] is not None for s in p['Segments Data'] if p == process)
        status = " (ALLOCATED)" if allocated else " (FAILED - NO SPACE)"
        print(f"\nProcess: {process['Process Name']}{status}")
        
        for segment in process['Segments Data']:
            base_address = segment['base'] if segment['base'] is not None else "N/A"
            print(f"  Segment: {segment['name']:<10} | Size: {segment['seg size']:<5} | Base: {base_address}")

    print("\n" + "="*55)
    print("MEMORY MAP DRAWING")
    print("="*55)
    memory_blocks = []
    
    for hole in hole_list:
        if hole['hole size'] > 0:
            memory_blocks.append({"name": "FREE HOLE", "base": hole['address'], "size": hole['hole size']})
        
    for process in process_list:
        for seg in process['Segments Data']:
            if seg['base'] is not None:
                memory_blocks.append({"name": f"{process['Process Name']} - {seg['name']}", "base": seg['base'], "size": seg['seg size']})
    
    memory_blocks.sort(key=lambda x: x['base'])
    for block in memory_blocks:
        end_address = block['base'] + block['size']
        print(f"[ Addr {block['base']:>4} to {end_address:>4} ] : {block['name']}")

print_memory_state()
while True:
    print("\n" + "="*55)
    action = input("Do you want to deallocate a process? (y/n): ").lower()
    
    if action == 'y':
        p_name = input("Enter the Process Name to deallocate: ")
        success, message = memory.deallocate(process_list, hole_list, p_name)
        if success:
            print(f"\nSUCCESS: {message}")
            print_memory_state()
        else:
            print(f"\nERROR: {message}")
            
    elif action == 'n':
        print("\nExiting Memory Simulator. Goodbye!")
        break
    else:
        print("Invalid input. Please enter 'y' or 'n'.")