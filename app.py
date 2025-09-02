import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

@st.cache_data
def load_data():
    df = pd.read_csv("bird_migration_with_country.csv")
    df['date_time'] = pd.to_datetime(df['date_time'], utc=True)
    return df

birddata = load_data()

# Define birds and colors
bird_names = birddata['bird_name'].unique()
bird_colors = {
    'Eric': 'red',
    'Nico': 'blue',
    'Sanne': 'green'
}

st.title("Interactive Bird Migration Trajectory Map")
st.write("Click on a point to see direction, speed, and altitude. Tooltips are large and presentation-ready.")

# Prepare data for Plotly
birddata['color'] = birddata['bird_name'].map(bird_colors)
birddata['Date'] = birddata['date_time'].dt.strftime('%Y-%m-%d')
birddata['Time'] = birddata['date_time'].dt.strftime('%H:%M:%S')
birddata['Altitude (m)'] = birddata['altitude'].astype(str) + " m"
birddata['Speed (m/s)'] = birddata['speed_2d'].round(2).astype(str) + " m/s"

def direction_arrow(deg):
    if pd.isna(deg):
        return 'N/A'
    arrows = ['↑','↗','→','↘','↓','↙','←','↖']
    deg_norm = (deg + 360) % 360
    idx = int((deg_norm + 22.5) // 45) % 8
    return arrows[idx]

birddata['Direction Arrow'] = birddata['direction'].apply(direction_arrow)
birddata['Direction (deg)'] = birddata['direction'].round(1).astype(str) + "°"

hovertemplate = (
    "<span style='font-size:22px'><b>%{customdata[0]}</b></span><br><br>"
    "<span style='font-size:20px'>Date: <b>%{customdata[1]}</b></span><br><br>"
    "<span style='font-size:20px'>Time: <b>%{customdata[2]}</b> UTC</span><br><br>"
    "<span style='font-size:20px'>Altitude: <b>%{customdata[3]}</b></span><br><br>"
    "<span style='font-size:20px'>Speed: <b>%{customdata[4]}</b></span><br><br>"
    "<span style='font-size:20px'>Direction: "
    "<span style='font-size:32px; color:#c00'>%{customdata[5]}</span> "
    "<span style='font-size:22px'>%{customdata[6]}</span></span><br><br>"
    "<extra></extra>"
)

fig = go.Figure()

for bird in bird_names:
    data = birddata[birddata['bird_name'] == bird]
    fig.add_trace(go.Scattermapbox(
        lat=data['latitude'],
        lon=data['longitude'],
        mode='markers+lines',
        marker=dict(size=12, color=bird_colors[bird]),
        line=dict(width=2, color=bird_colors[bird]),
        name=bird,
        customdata=np.stack([
            data['bird_name'],
            data['Date'],
            data['Time'],
            data['Altitude (m)'],
            data['Speed (m/s)'],
            data['Direction Arrow'],
            data['Direction (deg)']
        ], axis=-1),
        hovertemplate=hovertemplate
    ))

fig.update_layout(
    mapbox_style="carto-positron",
    margin={"r":0,"t":0,"l":0,"b":0},
    font=dict(size=20),
    legend=dict(
        x=0.01,
        y=0.99,
        bgcolor='grey',
        bordercolor='black',
        borderwidth=1,
        font=dict(size=16),
        orientation='h',
        xanchor='left',
        yanchor='top'
    )
)

st.plotly_chart(fig, use_container_width=True, height=1000)
















import plotly.graph_objects as go

st.header("Daily Mean Speed")

# Prepare data
# birddata['date'] = birddata['date_time'].dt.date

# Aggregate: daily mean speed, mean altitude, and country (mode or first)
agg = (
    birddata.groupby(['bird_name', 'date'])
    .agg({
        'speed_2d': 'mean',
        'altitude': 'mean',
        'country': lambda x: x.mode().iloc[0] if not x.mode().empty else x.iloc[0]
    })
    .reset_index()
)
# Interactive selection (Eric selected by default)
default_visible = [True, 'legendonly', 'legendonly']

fig = go.Figure()

for idx, bird in enumerate(['Eric', 'Nico', 'Sanne']):
    df = agg[agg['bird_name'] == bird]
    fig.add_trace(go.Scatter(
        x=df['date'],
        y=df['speed_2d'],
        mode='lines+markers',
        name=bird,
        line=dict(color=bird_colors[bird], width=3),
        marker=dict(size=10),
        visible=default_visible[idx],
        hovertemplate=(
            "<b>%{text}</b><br>"
            "Mean Speed: %{y:.2f} m/s<br>"
            "Mean Altitude: %{customdata[0]:.1f} m<br>"
            "Country: %{customdata[1]}<extra></extra>"
        ),
        text=[bird]*len(df),
        customdata=df[['altitude', 'country']].values
    ))

fig.update_layout(
    xaxis_title="Date",
    yaxis_title="Mean Speed (m/s)",
    font=dict(size=18),
    legend=dict(
        x=0.01,
        y=0.99,
        bgcolor='grey',
        bordercolor='black',
        borderwidth=1,
        font=dict(size=16),
        orientation='h',
        xanchor='left',
        yanchor='top'
    ),
    margin={"r":0,"t":30,"l":0,"b":0},
    hovermode="x unified",
)

st.plotly_chart(fig, use_container_width=True, height=600)













import plotly.graph_objects as go
import pandas as pd

# Assume birddata is your DataFrame with 'date_time', 'speed_2d', 'bird_name'
birddata['hour'] = birddata['date_time'].dt.hour
hourly_speed = (
    birddata.groupby(['bird_name', 'hour'])['speed_2d']
    .mean()
    .reset_index()
)

fig = go.Figure()
colors = {'Eric': 'red', 'Nico': 'blue', 'Sanne': 'green'}
for bird in ['Eric', 'Nico', 'Sanne']:
    df = hourly_speed[hourly_speed['bird_name'] == bird]
    fig.add_trace(go.Scatter(
        x=df['hour'],
        y=df['speed_2d'],
        mode='lines+markers',
        name=bird,
        line=dict(color=colors[bird], width=3),
        marker=dict(size=10)
    ))
fig.update_layout(
    title="Average Speed by Hour of Day",
    xaxis_title="Hour (UTC)",
    yaxis_title="Average Speed (m/s)",
    template='plotly_white',
    font=dict(size=18),
    legend=dict(
        x=0.01, y=0.99, bgcolor='grey', bordercolor='black', borderwidth=1,
        font=dict(size=16), orientation='h', xanchor='left', yanchor='top'
    ),
    margin={"r":0,"t":30,"l":0,"b":0},
    hovermode="x unified"
)
st.plotly_chart(fig, use_container_width=True, height=500)






























import plotly.graph_objects as go

birddata['date'] = birddata['date_time'].dt.date
daily_counts = (
    birddata.groupby(['bird_name', 'date'])
    .size()
    .reset_index(name='count')
)

fig2 = go.Figure()
for bird in ['Eric', 'Nico', 'Sanne']:
    df = daily_counts[daily_counts['bird_name'] == bird]
    fig2.add_trace(go.Scatter(
        x=df['date'],
        y=df['count'],
        mode='lines+markers',
        name=bird,
        line=dict(color=colors[bird], width=3),
        marker=dict(size=8)
    ))
fig2.update_layout(
    title="Migration Activity Over the Season",
    xaxis_title="Date",
    yaxis_title="Number of GPS Records",
    template='plotly_white',
    font=dict(size=18),
    legend=dict(
        x=0.01, y=0.99, bgcolor='grey', bordercolor='black', borderwidth=1,
        font=dict(size=16), orientation='h', xanchor='left', yanchor='top'
    ),
    margin={"r":0,"t":30,"l":0,"b":0},
    hovermode="x unified"
)
st.plotly_chart(fig2, use_container_width=True, height=500)

