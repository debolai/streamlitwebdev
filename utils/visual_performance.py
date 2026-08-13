import plotly.graph_objects as go
import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import polars as pl
import numpy as np
from error import handle_errors
from utils.agg import *
from utils.sql import *

@handle_errors
@st.fragment()
def pe_visuals(df, view_by, round_name, round_name_str):

    col1_pe, col2_pe = st.columns(2)

    review = col1_pe.pills("Review", ['Manager Review', 'Self Evaluation'],
                      default='Manager Review', selection_mode="single")
    metric = col2_pe.pills("Metric", ['Overall Rating', "'What' Rating", "'How' Rating"],
                      default='Overall Rating', selection_mode="single")

    column_mapping = {
        ("Manager Review", "Overall Rating"): "Manager Overall",
        ("Manager Review", "'What' Rating"): "Manager What",
        ("Manager Review", "'How' Rating"): "Manager How",
        ("Self Evaluation", "Overall Rating"): "Self Eval Overall",
        ("Self Evaluation", "'What' Rating"): "Self Eval What",
        ("Self Evaluation", "'How' Rating"): "Self Eval How",
    }

    column = column_mapping.get((review, metric), None)

    df = df.filter(pl.col("SLT") != "All")

    pe_df_agg = df.group_by("ROUND_NAME").agg([
        (pl.col("Employee ID").filter(pl.col(column) == 1).n_unique()).alias("1"),
        (pl.col("Employee ID").filter(pl.col(column) == 2).n_unique()).alias("2"),
        (pl.col("Employee ID").filter(pl.col(column) == 3).n_unique()).alias("3"),
        (pl.col("Employee ID").filter(pl.col(column) == 4).n_unique()).alias("4"),
        (pl.col("Employee ID").filter(pl.col(column) == 5).n_unique()).alias("5"),
    ]).melt(id_vars=["ROUND_NAME"], variable_name=column, value_name="count")
    
    pe_df_agg = pe_df_agg.sort(["ROUND_NAME", column], descending=False)
    pe_df_agg = pe_df_agg.filter(pl.col(column).is_not_null())
    total_counts = pe_df_agg.group_by("ROUND_NAME").agg(pl.col("count").sum().alias("total_count"))
    pe_df_agg = pe_df_agg.join(total_counts, on="ROUND_NAME")
    pe_df_agg = pe_df_agg.with_columns((pl.col("count") / pl.col("total_count")).alias("percent"))


    pe_line_fig_count = go.Figure()
    pe_line_fig_percent = go.Figure()

    figs =[pe_line_fig_count, pe_line_fig_percent]

    colors_line = ['#282459', '#801024', '#fca788', '#337eb8', '#f77f5b',]
    text_pos_line = ['top center', 'bottom center', 'top left', 'bottom right']

    for fig in figs:
        if fig == pe_line_fig_count:
            display = "count"
            format = ".d"
        else:
            display = "percent"
            format = ".1%"
        for i, round in enumerate(pe_df_agg["ROUND_NAME"].unique()):
            fig.add_trace(
                go.Scatter(
                    x=pe_df_agg.filter(pl.col("ROUND_NAME") == round)[column],
                    y=pe_df_agg.filter(pl.col("ROUND_NAME") == round)[display],
                    text=pe_df_agg.filter(pl.col("ROUND_NAME") == round)[display],
                    texttemplate=f'%{{text:{format}}}',
                    textposition=text_pos_line[i],
                    mode='lines+markers+text',
                    line_shape="spline",
                    name=round,
                    hovertemplate=f'<b>%{{text:{format}}}</b><br>Rating: %{{x}}<br>Round: {round}',
                    line=dict(color=colors_line[i])
                )
            )


        fig.update_layout(
            yaxis_tickformat=format,
            title={
                'text': "PE Rating Distribution",
                'x': 0.5,  # Center the title
                'xanchor': 'center',
                'yanchor': 'top'
            },
            xaxis=dict(
                tickfont=dict(
                    size=14,
                    color="black",  # Adjust the color if needed
                    family="Arial, sans-serif",
                ),
                type="category",
                title="Ratings",
                titlefont=dict(
                    size=18,
                    color="black",  # Adjust the color if needed
                    family="Arial, sans-serif",
                ),
                showgrid=False,
            ),
            yaxis=dict(
                tickfont=dict(
                    size=14,
                    color="black",  # Adjust the color if needed
                    family="Arial, sans-serif",
                ),
                title="Employee Count",
                titlefont=dict(
                    size=18,
                    color="black",  # Adjust the color if needed
                    family="Arial, sans-serif",
                ),
                showgrid=False,
            ))

    tab1_pe_line, tab2_pe_line = st.tabs(["Percent", "Count"])

    tab1_pe_line.plotly_chart(pe_line_fig_percent)
    tab2_pe_line.plotly_chart(pe_line_fig_count)

    pe_agg_vb = df.group_by(view_by, "ROUND_NAME", column).agg(pl.col("Employee ID").n_unique().alias("count"))
    pe_agg_vb = pe_agg_vb.sort(["ROUND_NAME", view_by, column], descending=False)
    pe_agg_vb = pe_agg_vb.filter(pl.col(column).is_not_null())
    total_counts_vb = pe_agg_vb.group_by("ROUND_NAME", view_by).agg(pl.col("count").sum().alias("total_count"))
    pe_agg_vb = pe_agg_vb.join(total_counts_vb, on=["ROUND_NAME", view_by])
    pe_agg_vb = pe_agg_vb.with_columns((pl.col("count") / pl.col("total_count")).alias("percent"))

    #st.dataframe(pe_agg_vb)

    tabs_bc = st.tabs(round_name)

    colors_bar_pe_dict = {1: '#982123',
                     2:'#D03F2E',
                     3:'#94C280',
                     4:'#0C9CB4',
                     5:'#025189'}

    pe_agg_vb = pe_agg_vb.with_columns(
        pl.col(column).map_dict(colors_bar_pe_dict).alias("color")
    )

    for i, round in enumerate(round_name):
        pe_agg_vb_round = pe_agg_vb.filter(pl.col("ROUND_NAME") == round)
        #tabs_bc[i].dataframe(pe_agg_vb_round)

        vb_fig = go.Figure()
        for rating in df[column].unique():
            vb_fig.add_trace(go.Bar(
                y=pe_agg_vb_round.filter(pl.col(column) == rating)[view_by],
                x=pe_agg_vb_round.filter(pl.col(column) == rating)["percent"],
                name=rating,
                orientation='h',
                text=pe_agg_vb_round.filter(pl.col(column) == rating)["percent"],
                texttemplate=f'%{{text:.1%}}',
                customdata=pe_agg_vb_round.filter(pl.col(column) == rating)["count"],
                hovertemplate=f'<b>%{{text:.1%}}</b>'
                              f'<br>Count: %{{customdata}}'
                              f'<br>Rating: {rating}'
                              f'<br>Round: {round}',
                marker_color=pe_agg_vb_round.filter(pl.col(column) == rating)["color"]

            ))

        vb_fig.update_layout(
            barmode='stack',
            height=750,
            xaxis_tickformat='.1%',
            title={
                'text': "PE Rating Distribution by " + view_by,
                'x': 0.5,  # Center the title
                'xanchor': 'center',
                'yanchor': 'top'
            },
            xaxis=dict(
                tickfont=dict(
                    size=14,
                    color="black",  # Adjust the color if needed
                    family="Arial, sans-serif",
                ),
                title="Rating Distribution",
                titlefont=dict(
                    size=18,
                    color="black",  # Adjust the color if needed
                    family="Arial, sans-serif",
            ),
                showgrid=False,
            ),
            yaxis=dict(
                tickfont=dict(
                    size=14,
                    color="black",  # Adjust the color if needed
                    family="Arial, sans-serif",
                ),
                title=view_by,
                titlefont=dict(
                    size=18,
                    color="black",  # Adjust the color if needed
                    family="Arial, sans-serif",
                ),
                showgrid=False,
            ))

        tabs_bc[i].plotly_chart(vb_fig, key=round)
