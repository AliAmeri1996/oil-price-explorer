import yfinance as yf
import sqlite3 as sq
import plotly.express as px
import streamlit as st 
import requests
import pandas as pd 


def create_database():
    conn=sqlite3.connect('events.db') #creates the database file if it doesn't exist
    cursor=conn.cursor() #the tool you use to send SQL commands to it
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS events(
            name TEXT,
            date TEXT,
            description TEXT
                   )
                   """)#create a table in SQLite3 using Python
    
    


