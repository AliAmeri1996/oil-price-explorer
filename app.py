import yfinance as yf
import os
import sqlite3 
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st 
import requests
import pandas as pd 
import time




#1- create a database
def create_database():# creating the database
    conn = sqlite3.connect(os.path.join(os.path.dirname(__file__), 'events.db'))## create events.db in the same folder as app.py
    cursor=conn.cursor() #the tool you use to send SQL commands to it
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS events(
            name TEXT UNIQUE,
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
    
db_path = os.path.join(os.path.dirname(__file__), 'events.db')
if not os.path.exists(db_path):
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

def get_live_prices():
    wti=yf.download('CL=F', period='5d')#period='5d' gets the last 5 trading day
    brent=yf.download('BZ=F', period='5d')

    wti=wti.droplevel(1,axis=1)
    brent=brent.droplevel(1,axis=1)

    wti_price = wti['Close'].iloc[-1]
    wti_prev = wti['Close'].iloc[-2]
    
    brent_price = brent['Close'].iloc[-1]
    brent_prev = brent['Close'].iloc[-2]

    wti_change=((wti_price-wti_prev)/wti_prev) * 100
    brent_change=((brent_price-brent_prev)/brent_prev) * 100

    return {'WTI': wti_price, 'Brent': brent_price, 'WTI_change': wti_change, 'Brent_change': brent_change}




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

#7- showing the live prices of Brent and WTI
# event dropdown
st.markdown("---") #draws a horizontal dividing line across the page. Just for visual separation.
col1, col2 = st.columns(2) #splits the page into two equal columns side by side.
prices = get_live_prices()#calls your function to get today's live WTI and Brent prices and stores them in a dictionary.
with col1:# everthing indented under this goes in the left column
    st.metric(label="WTI Crude Oil (Live)",value=f"${prices['WTI']:.2f}",delta=f"{prices['WTI_change']:.2f}%")

with col2:
    st.metric(label="Brent Crude Oil (Live)", value=f"${prices['Brent']:.2f}", delta=f"{prices['Brent_change']:.2f}%")#displays a metric box with a label and value. The :.2f formats the number to 2 decimal places so you get $72.45 not $72.4523847.

st.markdown("---")#same but for the right column, showing Brent price.



events=get_events()#calls your function to fetch all events from the SQLite database
event_names=[event[0] for event in events]#loops through that list and extracts just the name (index 0) from each tuple, giving you a clean list of names like
selected_event=st.selectbox("Select a geoplitical event:", event_names)#creates a dropdown menu in the app showing all the event names. Whatever the user selects gets stored in selected_event.






#8-add the price chart

# get the date of the selected event
selected_date=[event[1] for event in events if event[0]== selected_event][0]#loops through all events and finds the date (index 1) of whichever event the user selected from the dropdown.
selected_description= [event[2] for event in events if event[0]==selected_event][0]#same but gets the description (index 2) of the selected event.

st.markdown(f"**Event:** {selected_description}")#displays the event description on the page so the user can read what happened.

# get price data
df = get_price_data(selected_date)#calls your function to download WTI and Brent prices 30 days before and after the selected event date.


#9-Plotly chart

fig=go.Figure() #creates an empty Plotly chart that you'll add lines to.
fig.add_trace(go.Scatter(x=df.index, y=df['WTI'], name='WTI', line=dict(color='blue'))) #adds the WTI price line to the chart. x is the dates, y is the prices, name is the legend label, color is the line colour.
fig.add_trace(go.Scatter(x=df.index, y=df['Brent'], name='Brent', line=dict(color='orange')))#adds the Brent price line to the chart. x is the dates, y is the prices, name is the legend label, color is the line colour.

fig.add_vline(
    x=pd.to_datetime(selected_date).timestamp() * 1000,
    line_dash="dash",
    line_color="red",
    annotation_text=f"{selected_event}<br>{selected_date}",
    annotation_position="top"
)#adds a vertical red dashed line at the exact event date with the event name as a label. This is the key visual — it shows exactly when the event happened on the chart.

fig.update_layout(
    title=f"Oil Prices Around: {selected_event}",
    xaxis_title="Date",
    yaxis_title="Price (USD)",
    height=500
)

st.plotly_chart(fig, use_container_width=True)



#10-add the stats panel below the chart — price change %, volatility spike.


st.markdown("### Key Statistics")

col1, col2,col3= st.columns(3)

price_before = df['WTI'].iloc[0]
price_after = df['WTI'].iloc[-1]
price_change = ((price_after - price_before) / price_before) * 100
volatility = df['WTI'].std()
spread_avg = (df['Brent'] - df['WTI']).mean()

with col1:
    st.metric("WTI Price Change (30 days)", f"{price_change:.2f}%")
with col2:
    st.metric("WTI Volatility (Std)", f"${volatility:.2f}")
with col3:
    st.metric("Avg Spread (Brent-WTI)", f"${spread_avg:.2f}")



#11-news section,showing live energy headlines from NewsAPI

st.markdown("---")
st.markdown("### Latest Energy News")

articles=get_news()

for article in articles:
    st.markdown(f"**{article ['title']}**")#It displays the article title in bold text. The f"..." is an f-string that inserts the actual title from the article dictionary, and the **...** is markdown syntax for bold.
    st.markdown(f"{article['description']}")
    st.markdown(f"[Read More]({article ['url']})")
    st.markdown("---")


#12-Add the "add event" form so you can add new events without touching the code


st.markdown("---")
st.markdown("### Add a New Event")


with st.form("add_event_form"):
    new_name = st.text_input("Event Name")#a text box for the event name
    new_date = st.date_input("Event Date")#a date picker for the event date
    new_description = st.text_area("Event Description")#a larger text box for the description
    submitted = st.form_submit_button("Add Event")#the submit button that triggers the save when clicked


if submitted:
    conn=sqlite3.connect(os.path.join(os.path.dirname(__file__), 'events.db'))
    cursor=conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO events (name, date, description) VALUES (?, ?, ?)",
                      (new_name, str(new_date), new_description))

    conn.commit()
    conn.close()
    st.success(f"Event '{new_name}' added successfully!")
    st.rerun()