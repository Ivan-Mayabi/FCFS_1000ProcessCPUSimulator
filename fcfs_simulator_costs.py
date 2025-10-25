import pandas as pd
import warnings
import csv

warnings.filterwarnings('ignore')

"""--------------Global Variables--------------"""
system_time = 0
switch_cost = 0.1
previous_renew_time = 0 
lq = pd.DataFrame()
sq = pd.DataFrame()
completed = pd.DataFrame()
started_evaluation = False
item_in_cpu = {"Process":"None"}
no_of_tasks=1000

"""------------------Get data------------------"""
# Get the data
data = pd.read_csv('data1.csv')

# print(data)

"""------------------Functions-----------------"""
# Update the short term queue
def sq_renew():
    """If system time is greater than previous renew time
    * Get all values that are less than the system time and still in the long term queue
    * Concat them to the sq
    * Remove them from the lq
    * Update the sq order
    """
    # Globals
    global system_time
    global lq
    global previous_renew_time
    global sq

    if(system_time>=previous_renew_time):
        #Get all rows that fit the section
        filter = lq['Arrival Time']<=system_time
        added = lq[filter]
        index = added.index

        # Concat to the sq
        sq = pd.concat([added,sq])
        sq.reset_index(drop=True,inplace=True)

        # Drop from the lq
        lq.drop(index,inplace=True)
        lq.reset_index(drop=True,inplace=True)

        # Update the last time it was checked
        previous_renew_time = system_time

    else:
        pass

    # Sort the short term queue
    sq_sort()

#Order the sq
def sq_sort():
    """Update the short term queue
    * Sort the queue by the prioirity
    """
    # Globals 
    global sq
    sq = sq.sort_values(by=['Arrival Time','Priority','Burst Time'])
    sq.reset_index(drop=True,inplace=True)


# Carry out the CPU functions
def cpu():
    """Take the item that is at the top of the sq and evaluate it
    * If it is different from the item that is currently in the cpu, add the switch cost
        - If just starting evaluation, add half the cost
    * Take the item at the top of the queue and evaluate it
    """
    # Globals
    global sq
    global switch_cost
    global started_evaluation
    global item_in_cpu
    global system_time
    global completed

    # Renew the short term queue before evaluation
    sq_renew()

    # Only run if after renew there is something in the sq
    if len(sq) >0:
        # Get item at top
        item_at_top = sq.iloc[0]
        new_in_cpu = item_at_top
        
        # Calculate which switch cost is going to be calculated
        if item_in_cpu['Process']!="None" and new_in_cpu['Process'] != item_in_cpu['Process']:
            system_time = system_time + switch_cost
            item_in_cpu['Process']=new_in_cpu['Process']
        elif item_in_cpu['Process']=="None":
            system_time = system_time + switch_cost*0.5
            item_in_cpu['Process']=new_in_cpu['Process']
        else:
            pass

        # Update the start flag and start time
        if new_in_cpu['Start Flag']=="None":
            new_in_cpu['Start Flag']="Started"
            new_in_cpu['Start Time']=system_time
        else:
            pass

        # Evaluate
        system_time = system_time + new_in_cpu['Burst Time']
        new_in_cpu['Burst Time']=0

        # If completed, update the two fields before placing back in the sq
        if new_in_cpu['Burst Time']==0:
            new_in_cpu['Completed Time']=system_time
            new_in_cpu['Completed Flag']="Completed"
            new_completed = pd.DataFrame(new_in_cpu).T
            completed = pd.concat([completed,new_completed],ignore_index=True)

            # Remove the item from the sq
            filter = sq['Process']==new_in_cpu['Process']
            removed = sq[filter]
            index = removed.index
            sq.drop(index,inplace=True)
            sq.reset_index(drop=True)
        else:
            # Place the evaluated back in the sq
            updated = new_in_cpu
            sq.iloc[0]=updated

        # Pretty cool thing to show
        # print(sq)


"""-----------------Run time:-----------------"""
# Place the data in a long term queue
lq = data

# Add the completed time and the completed flag
lq['Completed Time']="None"
lq['Completed Flag']="None"
lq['Start Time']="None"
lq['Start Flag']="None"
lq['Initial Burst Time']=lq['Burst Time']

# Arrange the list based on arrival times and then priority, finally by burst time
lq = lq.sort_values(by=['Arrival Time','Priority','Burst Time'],ascending=[True,True,True])

# Continue going to the cpu while the sq is not empty
while len(completed)!=no_of_tasks:
    cpu()

print(completed)

"""-----------------Analysis------------------"""
# Get the data that is to be represented
"""
* ATAT (Average Turn Around Time) = mean of (Complete Time - Arrival Time)
* AWT (Average Waiting time) = mean of ((Complete Time - Arrival Time) - Burst Time)
* ART (Response time) = mean of ((Start Time - Arrival Time))
* CPU_Util (CPU Utilisation) = (Burst Time / max(Completed Time)) * 100
* Throughput = Total Tasks/ max(Completed Time)
"""
atat = (completed['Completed Time']-completed['Arrival Time']).mean()
awt = ((completed['Completed Time']-completed['Arrival Time'])-completed['Burst Time']).mean()
art = (completed['Start Time']-completed['Arrival Time']).mean()
sum_of_burst_time = completed['Initial Burst Time'].sum()
end_time = completed['Completed Time'].max()
cpu_util = (sum_of_burst_time/end_time)*100
throughput = len(completed)/completed['Completed Time'].max()

# Get the info and confirm
print(atat)
print(awt)
print(art)
print(cpu_util)
print(throughput)

# Place the info on the new csv file
with open('analysed.csv','a',newline='') as file:
    writer = csv.writer(file)
    writer.writerow(['FCFS(Priority)\nCosts',atat,awt,art,cpu_util,throughput])

data = pd.read_csv('analysed.csv')
print(data)