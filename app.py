import yfinance as yf
import os
import sqlite3 
import plotly.express as px
import streamlit as st 
import requests
import pandas as pd 


def create_database():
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


