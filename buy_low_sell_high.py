"""Cyrus Buckman
21/12/2026
Simple Trading Algorithm to 'buy low, sell high'. Uses yfinance data to generate a signal, visualise it, and backtest it"""

import pandas as pd
import yfinance as yf
import numpy as np
import matplotlib.pyplot as plt

#First day
start_date='2021-12-01'
#Last day
end_date='2026-12-01'

#Import the data
nvda_data=yf.download('NVDA',start_date,end_date) #Close is auto adjusted for corporate actions - takes into account splits and dividends
nvda_data.columns=nvda_data.columns.get_level_values('Price')
nvda_data.columns.name=None

#Prepare the data - Generate Signal
nvda_data_signal=pd.DataFrame(index=nvda_data.index)#Same dimensions as nvda data
nvda_data_signal['price']=nvda_data['Close']
nvda_data_signal['daily_difference']=nvda_data_signal['price'].diff() #Difference in close price between consecutive days
nvda_data_signal['signal']=np.where(nvda_data_signal['daily_difference']>0,1.0,0.0) #If the difference is positive, the signal is given a value of 1
#When signal==1, market trending up, sell, signal=0 market trending down, buy

nvda_data_signal['positions']=nvda_data_signal['signal'].diff() #Position of 1 tell us we buy, -1 tells us we sell-otherwise do nothing. This limits us to one position on the market

#Signal Visualisation
fig = plt.figure()
ax1 = fig.add_subplot(111, ylabel='NVDA Price ($)')
ax1.plot(nvda_data_signal['price'], color='r', lw=2.) #Plot price within the range of days we chose
ax1.plot(nvda_data_signal.loc[nvda_data_signal.positions==1.0].index,
nvda_data_signal.loc[nvda_data_signal.positions==1.0].price,
'^', markersize=5, color='m') #Plots up arrow for buy

ax1.plot(nvda_data_signal.loc[nvda_data_signal.positions==-1.0].index,
nvda_data_signal.loc[nvda_data_signal.positions==-1.0].price,'v', markersize=5, color='k') #Plots down arrow for sell
plt.show()


#Backtesting
#Calculate PnL and plot

#Portfolio composed only of NVDA stock
initial_capital=float(1000.0)
positions=pd.DataFrame(index=nvda_data_signal.index).fillna(0.0)
portfolio=pd.DataFrame(index=nvda_data_signal.index).fillna(0.0)
positions['NVDA']=nvda_data_signal['signal']
portfolio['positions']=(positions.mul(nvda_data_signal['price'],axis=0))#Find the total invested in the market
portfolio['cash']=initial_capital-(positions.diff().mul(nvda_data_signal['price'],axis=0)).cumsum()#Find cash held - On buy days we decrease cash - On sells we increase - On do nothing the value holds - cumsum does not increase
portfolio['total']=portfolio['cash']+portfolio['positions']

fig = plt.figure()
ax2 = fig.add_subplot(111, ylabel='Value ($)',xlabel='Date')
ax2.stackplot(portfolio.index, portfolio['positions'], portfolio['cash'], labels=['positions', 'cash'], colors=['b', 'orange']) #Stacks the cash and investment holdings

ax2.plot(portfolio.index, portfolio['total'], color='g', lw=2., label='total')

ax2.legend(loc='upper left')


plt.show()
print(portfolio['total'].iat[-1])#Our final total - This strategy makes a gain of only $6.65