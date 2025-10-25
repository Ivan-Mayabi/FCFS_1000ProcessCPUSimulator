import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import warnings
import csv

warnings.filterwarnings("ignore")
matplotlib.use('TkAgg')

with open('analysed.csv','w',newline='') as file:
    writer = csv.writer(file)
    writer.writerow(['Algorithm','Average Turn Around Time','Average Waiting Time','Average Response Time','CPU Utilisation','Throughput'])

import fcfs_simulator_costs
import fcfs_simulator_no_costs

data = pd.read_csv('analysed.csv')

data[['Algorithm','Average Turn Around Time','Average Waiting Time','Average Response Time']].plot(kind="bar",x="Algorithm",title="Analysis of FCFS with and without costs",legend=True,ylim=(2000,3000))
plt.xlabel("Algorithm")
plt.ylabel("Time in Milliseconds")
plt.xticks(rotation=45)
plt.show()

data[['Algorithm','CPU Utilisation']].plot(kind="bar",x="Algorithm",title='FCFS CPU Utilisation based on costs and no costs',legend=True,ylim=(98,100))
plt.xlabel("Algorithm")
plt.ylabel("Percentage")
plt.xticks(rotation=45)
plt.show()

data[['Algorithm','Throughput']].plot(kind="bar",x="Algorithm",title='FCFS Throughput with costs and without costs',legend=True)
plt.xlabel("Algorithm")
plt.ylabel("Throughput")
plt.xticks(rotation=45)
plt.show()