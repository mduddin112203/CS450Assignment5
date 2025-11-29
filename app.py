import dash
from dash import dcc, html, Input, Output, dash_table
import plotly.graph_objs as go
import pandas as pd

df = pd.read_csv('ProcessedTweets.csv')

months = sorted(df['Month'].unique().tolist())
sentiment_min = df['Sentiment'].min()
sentiment_max = df['Sentiment'].max()
subjectivity_min = df['Subjectivity'].min()
subjectivity_max = df['Subjectivity'].max()

app = dash.Dash(__name__)

app.layout = html.Div([
    html.Div([
        html.Div([
            html.Label('Month', style={'marginRight': '10px', 'display': 'inline-block', 'verticalAlign': 'middle'}),
            dcc.Dropdown(
                id='month-dropdown',
                options=[{'label': month, 'value': month} for month in months],
                value=None,
                clearable=True,
                placeholder='Select...',
                style={'width': '200px', 'display': 'inline-block', 'verticalAlign': 'middle'}
            )
        ], style={'display': 'inline-block', 'marginRight': '30px', 'verticalAlign': 'top'}),
        html.Div([
            html.Label('Sentiment Score', style={'marginBottom': '5px', 'display': 'block'}),
            dcc.RangeSlider(
                id='sentiment-slider',
                min=sentiment_min,
                max=sentiment_max,
                step=0.01,
                value=[sentiment_min, sentiment_max],
                marks={
                    sentiment_min: f'{sentiment_min:.2f}',
                    sentiment_max: f'{sentiment_max:.2f}'
                },
                tooltip={"placement": "bottom", "always_visible": False}
            )
        ], style={'display': 'inline-block', 'width': '300px', 'marginRight': '30px', 'verticalAlign': 'top'}),
        html.Div([
            html.Label('Subjectivity Score', style={'marginBottom': '5px', 'display': 'block'}),
            dcc.RangeSlider(
                id='subjectivity-slider',
                min=subjectivity_min,
                max=subjectivity_max,
                step=0.01,
                value=[subjectivity_min, subjectivity_max],
                marks={
                    subjectivity_min: f'{subjectivity_min:.2f}',
                    subjectivity_max: f'{subjectivity_max:.2f}'
                },
                tooltip={"placement": "bottom", "always_visible": False}
            )
        ], style={'display': 'inline-block', 'width': '300px', 'verticalAlign': 'top'})
    ], style={'padding': '20px', 'backgroundColor': 'white', 'textAlign': 'center'}),
    html.Div([
        dcc.Graph(
            id='scatter-plot',
            config={
                'displayModeBar': True,
                'modeBarButtonsToRemove': [],
                'displaylogo': False,
                'modeBarButtonsToAdd': []
            }
        )
    ], style={'padding': '20px'}),
    html.Div([
        html.Div('RawTweet', style={'textAlign': 'center', 'padding': '10px', 'backgroundColor': 'white', 'fontSize': '18px', 'fontWeight': 'bold', 'borderBottom': '1px solid #ddd'}),
        html.Div(id='tweet-table-container')
    ], style={'padding': '20px', 'backgroundColor': 'white'})
])

@app.callback(
    Output('scatter-plot', 'figure'),
    [Input('month-dropdown', 'value'),
     Input('sentiment-slider', 'value'),
     Input('subjectivity-slider', 'value')]
)
def update_scatter_plot(selected_month, sentiment_range, subjectivity_range):
    filtered_df = df.copy()
    
    if selected_month:
        filtered_df = filtered_df[filtered_df['Month'] == selected_month]
    
    filtered_df = filtered_df[
        (filtered_df['Sentiment'] >= sentiment_range[0]) &
        (filtered_df['Sentiment'] <= sentiment_range[1])
    ]
    
    filtered_df = filtered_df[
        (filtered_df['Subjectivity'] >= subjectivity_range[0]) &
        (filtered_df['Subjectivity'] <= subjectivity_range[1])
    ]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=filtered_df['Dimension 1'],
        y=filtered_df['Dimension 2'],
        mode='markers',
        marker=dict(
            size=5,
            color='gray',
            opacity=0.6
        ),
        customdata=filtered_df.index,
        hovertemplate='<extra></extra>',
        selected=dict(marker=dict(color='white', size=5)),
        unselected=dict(marker=dict(opacity=0.6))
    ))
    
    xaxis_config = dict(
        showgrid=True,
        gridcolor='white',
        zeroline=True,
        zerolinecolor='white',
        zerolinewidth=2,
        showticklabels=False,
        title=''
    )
    
    yaxis_config = dict(
        showgrid=True,
        gridcolor='white',
        zeroline=True,
        zerolinecolor='white',
        zerolinewidth=2,
        showticklabels=False,
        title=''
    )
    
    if len(filtered_df) > 0:
        xaxis_config['range'] = [filtered_df['Dimension 1'].min() - 5, filtered_df['Dimension 1'].max() + 5]
        yaxis_config['range'] = [filtered_df['Dimension 2'].min() - 5, filtered_df['Dimension 2'].max() + 5]
    
    fig.update_layout(
        xaxis=xaxis_config,
        yaxis=yaxis_config,
        plot_bgcolor='lightgray',
        paper_bgcolor='white',
        margin=dict(l=0, r=0, t=0, b=0),
        hovermode='closest',
        dragmode='lasso',
        showlegend=False
    )
    
    return fig

@app.callback(
    Output('tweet-table-container', 'children'),
    [Input('scatter-plot', 'selectedData'),
     Input('month-dropdown', 'value'),
     Input('sentiment-slider', 'value'),
     Input('subjectivity-slider', 'value')]
)
def update_table(selected_data, selected_month, sentiment_range, subjectivity_range):
    filtered_df = df.copy()
    
    if selected_month:
        filtered_df = filtered_df[filtered_df['Month'] == selected_month]
    
    filtered_df = filtered_df[
        (filtered_df['Sentiment'] >= sentiment_range[0]) &
        (filtered_df['Sentiment'] <= sentiment_range[1])
    ]
    
    filtered_df = filtered_df[
        (filtered_df['Subjectivity'] >= subjectivity_range[0]) &
        (filtered_df['Subjectivity'] <= subjectivity_range[1])
    ]
    
    if selected_data and 'points' in selected_data and len(selected_data['points']) > 0:
        selected_indices = [point['customdata'] for point in selected_data['points']]
        filtered_df = filtered_df[filtered_df.index.isin(selected_indices)]
    
    if len(filtered_df) > 0:
        def clean_tweet(tweet):
            if isinstance(tweet, str):
                if tweet.startswith("b'") or tweet.startswith('b"'):
                    tweet = tweet[2:-1] if tweet.endswith("'") or tweet.endswith('"') else tweet[2:]
                if tweet.startswith('[') and tweet.endswith(']'):
                    tweet = tweet[1:-1]
                if (tweet.startswith("'") and tweet.endswith("'")) or (tweet.startswith('"') and tweet.endswith('"')):
                    tweet = tweet[1:-1]
            return str(tweet)
        
        filtered_df['CleanedTweet'] = filtered_df['RawTweet'].apply(clean_tweet)
        
        table = dash_table.DataTable(
            id='tweet-table',
            columns=[
                {'name': '', 'id': 'CleanedTweet'}
            ],
            data=filtered_df[['CleanedTweet']].to_dict('records'),
            page_size=10,
            style_cell={
                'textAlign': 'center',
                'padding': '10px',
                'whiteSpace': 'normal',
                'height': 'auto',
                'fontFamily': 'Arial, sans-serif',
                'backgroundColor': 'white'
            },
            style_data={
                'whiteSpace': 'normal',
                'height': 'auto',
                'backgroundColor': 'white'
            },
            style_data_conditional=[
                {
                    'if': {'row_index': 'odd'},
                    'backgroundColor': 'white'
                }
            ],
            style_header={
                'backgroundColor': 'white',
                'fontWeight': 'bold',
                'textAlign': 'center',
                'border': 'none',
                'display': 'none'
            },
            style_cell_conditional=[
                {
                    'if': {'column_id': 'CleanedTweet'},
                    'textAlign': 'center'
                }
            ]
        )
        return table
    else:
        return html.Div('No tweets match the selected filters.', style={'textAlign': 'center', 'padding': '20px'})

if __name__ == '__main__':
    app.run_server(debug=True)

