import yfinance as yf
import os
import sqlite3 
import plotly.express as px
import streamlit as st 
import requests
import pandas as pd 

#1- create a database
def create_database():# creating the database
    conn = sqlite3.connect(os.path.join(os.path.dirname(__file__), 'events.db'))## create events.db in the same folder as app.py
    cursor=conn.cursor() #the tool you use to send SQL commands to it
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS events(
            name TEXT,
            date TEXT,
            description TEXT
                   )
                   """)#create a table in SQLite3 using Python
    
    cursor.execute(""" INSERT INTO events(name,date,description)
                   VALUES('Russia invades Ukraine','2022-02-24', 'Russia launches full invasion of Ukraine causing oil prices to spike') """)
    
    cursor.execute(""" INSERT INTO events(name,date,description)
                   VALUES('COVID-19 Oil Crash','2020-04-20', 'WTI crude went negative for first time in history as demand collapsed and storage hit capacity') """)
    
    cursor.execute(""" INSERT INTO events(name,date,description)
                   VALUES('OPEC+ Production Cut','2022-10-05', 'OPEC+ announced 2 million barrel per day production cut sending prices higher') """)
    
    cursor.execute(""" INSERT INTO events(name,date,description)
                   VALUES('Iran Sanctions Reimposed','2018-11-05', 'US reimposed sanctions on Iran restricting oil exports and tightening global supply') """)
    
    cursor.execute(""" INSERT INTO events(name,date,description)
                   VALUES('Suez Canal Blockage','2021-03-23', 'Ever Given container ship blocked Suez Canal disrupting global shipping and energy supply') """)
    
    
    conn.commit()  # saves the changes
    conn.close()   # closes the connection
    
create_database()





#2-reads the events from the database to populate the dropdown


def get_events():
    conn=sqlite3.connect(os.path.join(os.path.dirname(__file__), 'events.db'))# doesnt create from scratch again
    cursor=conn.cursor()#cursor is always the middleman between your Python code and the database
    cursor.execute(""" SELECT * FROM events""")
    events=cursor.fetchall() #It fetches all the rows returned by the previous cursor.execute() query and returns them as a list of tuples.
    conn.close()  # saves the changes
    return events


#3-downloads WTI and Brent prices 30 days before and after a selected event


def get_price_data(date, days=30):
    event_date = pd.to_datetime(date) #It converts the date string (e.g. '2022-02-24') into a pandas datetime object so you can do date arithmetic on it
    start = event_date - pd.Timedelta(days=days) #It subtracts 30 days from the event date to get the start date. So if the event is 2022-02-24, start becomes 2022-01-25 — 30 days before the event.
    end = event_date + pd.Timedelta(days=days)

    wti=yf.download('CL=F', start=start, end=end)
    brent=yf.download('BZ=F', start=start, end=end)

    wti=wti.droplevel(1,axis=1)
    brent=brent.droplevel(1,axis=1)

     # only columns are taken into consideratinon
    wti=wti["Close"]
    brent=brent["Close"]



    df=pd.concat([wti,brent], axis=1)#it joins WTI and Brent side by side into one DataFrame with two columns
    df.columns=['WTI', 'Brent']
    df=df.dropna()

    return df





#4-gets today's live WTI and Brent prices

def get_liveprices():
    wti=yf.download('CL=F', period='1d')
    brent=yf.download('BZ=F', period='1d')

    wti=wti.droplevel(1,axis=1)
    brent=brent.droplevel(1,axis=1)




#5-fetches the latest energy headlines from NewsAPI


def get_news():#the API returns a JSON response with lots of articles.
    api_key='c5b801cb223f40ee9cb06ebccfcbd7f6'
    url=f'https://newsapi.org/v2/everything?q=oil+energy&sortBy=publishedAt&apiKey={api_key}'
    response=requests.get(url)

    data=response.json()#the API returns a JSON response with lots of articles
    articles=data['articles'][:5]# top 5 articles

    return articles



#6-building the Streamlit interface

st.markdown("<h1 style='text-align: center;'>Live Geopolitical Oil Price Impact Explorer</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center;'>Explore how major geopolitical events impact global oil prices in real time.</p>", unsafe_allow_html=True)