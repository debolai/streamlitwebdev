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


urg_color = "#C74289"
maj_color = "#237EA3"
unknown_color = "#9288EE"
urm_color = "#E0A961"
total_color = "#003A9B"
bt4_7_dc_color = "#FF4500"
gt7_dc_color = "#800080"
lte3_dc_color = "#FFEBEB"
amer = "#DF7838"
emea = "#6792F0"
apac = "#74234E"
lt3month = "#3498db"
lt1year = "#e74c3c"
lt3year = "#2ecc71"
lt5year = "#f39c12"
gt5year = "#9b59b6"

gender_color_list = [urg_color, maj_color, unknown_color]
eth_color_list = [urm_color, maj_color, unknown_color]
direct_report_color_list = [lte3_dc_color, bt4_7_dc_color, gt7_dc_color]
ws_color_list = [lte3_dc_color, bt4_7_dc_color, gt7_dc_color]
tenure_cat_color_list = [lt3month, lt1year, lt3year, lt5year, gt5year]

gender_name_list = ["URG", "Majority", "Omitted"]
ethnicity_name_list = ["URM", "Majority", "Omitted"]
direct_report_name_list = ["3 or less", "4-7", "7+"]
ws_name_list = ["Flex", "Remote", "Office"]
tenure_cat_list = [
    "Less Than 3 Months",
    "3 Months to 1 Year",
    "1 - 3 Years",
    "3-5 Years",
    "5+ Years",
]


@handle_errors
def total_trend_bar(title, x_time, y_dim, hoov, format_type):

    format_dict = {
        "count": [f"Time Period: %{{x}} <br>Count: %{{y}}", ".d", ".d"],
        "rate": [
            f"Time Period: %{{x}} <br>Rate: %{{y}} <br>Count: %{{customdata}}",
            ".2%",
            ".2%",
        ],
        "avg_year": [f"Time Period: %{{x}} <br>Years: %{{y}}", ".1f", ".1f"],
        "avg_soc": [
            f"Time Period: %{{x}} <br>Avg Span of Control: %{{y}}",
            ".1f",
            ".1f",
        ],
        "avg_compa": [f"Time Period: %{{x}} <br>Avg Compa Ratio: %{{y}}", ".2f", ".2f"],
        "dollar": [
            f"Time Period: %{{x}} <br>Avg Base Salary ($): %{{y}}",
            "$,",
            "$,.0f",
        ],
        "job_lvl": [f"Job Level: %{{x}} <br>Count: %{{y}}", ".d", ".d"],
        "tenure_dist": [f"Tenure Category: %{{x}} <br>Count: %{{y}}", ".d", ".d"],
    }

    fig = go.Figure(
        go.Bar(
            name="Total",
            x=x_time,
            y=y_dim,
            marker_color=total_color,
            text=y_dim,
            customdata=hoov,
            hovertemplate=format_dict[format_type][0],
        )
    )
    fig.update_xaxes(type="category")

    fig.update_layout(
        yaxis_tickformat=format_dict[format_type][1],
        xaxis=dict(
            tickfont=dict(
                size=14,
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
            showgrid=False,
        ),
        title={"text": title, "x": 0.5, "xanchor": "center", "yanchor": "top"},
        showlegend=False,
    )

    fig.update_traces(
        texttemplate=f"%{{text:{format_dict[format_type][2]}}}",
        textposition="outside",
        textfont=dict(family="Arial, sans-serif", size=12, color="black"),
    )

    return fig


@handle_errors
def grouped_trend_bar(
    title, x_time, bar_names, ydims, marker_colors, custom_datas, format_type
):

    format_dict = {
        "dist": [
            f'Time Period: %{{x}} <br>Count: %{{y}} <br>"Distribution": %{{customdata:.2%}} <br>',
            ".d",
            ".d",
            "stack",
        ],
        "rate": [
            f"Time Period: %{{x}} <br>Rate: %{{y}} <br>Count: %{{customdata:.d}} <br>",
            ".2%",
            ".2%",
            "group",
        ],
        "year": [
            f"Time Period: %{{x}} <br>Avg Years - Selected : %{{y}}",
            ".1f",
            ".1f",
            "group",
        ],
        "ratio": [
            f"Time Period: %{{x}} <br>Avg Compa Ratio : %{{y}}",
            ".2f",
            ".2f",
            "group",
        ],
        "dollar": [
            f"Time Period: %{{x}} <br>Avg Base Salary ($) : %{{y:.0f}}",
            "$,",
            "$,.0f",
            "group",
        ],
        "lvl": [
            f"Job Level: %{{customdata}} <br>Count: %{{y}} <br>",
            ".d",
            ".d",
            "stack",
        ],
    }

    fig = go.Figure()

    for ydim, marker_color, custom, name in zip(
        ydims, marker_colors, custom_datas, bar_names
    ):
        fig.add_trace(
            go.Bar(
                name=name,
                x=x_time,
                y=ydim,
                marker_color=marker_color,
                text=ydim,
                customdata=custom,
                hovertemplate=format_dict[format_type][0],
            )
        )
    # Change the bar mode
    fig.update_layout(
        barmode=format_dict[format_type][3],
        yaxis_tickformat=format_dict[format_type][1],
        xaxis=dict(
            tickfont=dict(
                size=14,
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
            showgrid=False,
        ),
        title={"text": title, "x": 0.5, "xanchor": "center", "yanchor": "top"},
        showlegend=False,
    )

    fig.update_xaxes(type="category")

    fig.update_traces(
        texttemplate=f"%{{text:{format_dict[format_type][2]}}}",
        textposition="outside",
        textfont=dict(family="Arial, sans-serif", size=12, color="black"),
    )

    return fig


@handle_errors
@st.fragment
def viz_ohp(df_agg, df_agg_total, df_term, view_by, s_text, e_text, start_date, end_date, df_invest):

    df_agg = df_agg.sort("end_count", descending=False)
    def total_bar_chart_ohp(x_data, colors, names, text_temp, view=None, base=None):
        fig = go.Figure()
        if view == "Promotion Rate":
            fig.add_trace(
                go.Bar(
                    name="Promotion Rate",
                    orientation="h",
                    y=["Total"],
                    x=df_agg_total["promo_rate"],
                    marker_color="#A16C17",
                    text=df_agg_total["promo_rate"],
                    texttemplate=f"%{{text:.1%}}",
                    hovertemplate=f"Promotion Rate : %{{x:.1%}}",
                )
            )
        for x, color, name in zip(x_data, colors, names):
            fig.add_trace(
                go.Bar(
                    name=name,
                    orientation="h",
                    y=["Total"],
                    x=x,
                    marker_color=color,
                    text=x,
                    texttemplate=f"%{{text:{text_temp}}}",
                    hovertemplate=f"{name} : %{{x:{text_temp}}}",
                    base=base,
                )
            )
        return fig

    def bar_chart_ohp(y_data, x_data, cd_data, colors, names, view, text_temp, base=None):
        fig = go.Figure()
        if view == "Normalized Count":
            for x, color, cd, name in zip(x_data, colors, cd_data, names):
                fig.add_trace(
                    go.Bar(
                        name=name,
                        orientation="h",
                        y=y_data,
                        x=cd,
                        customdata=x,
                        marker_color=color,
                        text=x,
                        hovertemplate=f"{name} : %{{customdata:{text_temp}}}",
                        base=base,
                    )
                )
        elif view == "Percent":
            for cd, color, name in zip(cd_data, colors, names):
                fig.add_trace(
                    go.Bar(
                        name=name,
                        orientation="h",
                        y=y_data,
                        x=cd,
                        marker_color=color,
                        text=cd,
                        texttemplate=f"%{{text:.1%}}",
                        hovertemplate=f"{name} : %{{customdata:{text_temp}}}",
                        base=base,
                    )
                )
        elif view == "Promotion Rate":
            fig.add_trace(
                go.Bar(
                    name="Promo Rate",
                    orientation="h",
                    y=y_data,
                    x=df_agg["promo_rate"],
                    marker_color="#A16C17",
                    text=df_agg["promo_rate"],
                    texttemplate=f"%{{text:.1%}}",
                    hovertemplate=f"Promotion Rate: %{{x:.1%}}",
                )
            )
        else:
            for x, color, name in zip(x_data, colors, names):
                fig.add_trace(
                    go.Bar(
                        name=name,
                        orientation="h",
                        y=y_data,
                        x=x,
                        marker_color=color,
                        text=x,
                        texttemplate=f"%{{text:{text_temp}}}",
                        hovertemplate=f"{name} : %{{x:{text_temp}}}",
                        base=base,
                    )
                )

        return fig

    specs = [
        [
            {"type": "xy"},
            {"type": "xy"},
            {"type": "xy"},
            {"type": "xy"},
            {"type": "xy"},
            {"type": "xy"},
        ],
        [
            {"type": "xy"},
            {"type": "xy"},
            {"type": "xy"},
            {"type": "xy"},
            {"type": "xy"},
            {"type": "xy"},
        ],
    ]

    specs_additional = [
        [{"type": "xy"}, {"type": "xy"}, {"type": "xy"}, {"type": "xy"}],
        [{"type": "xy"}, {"type": "xy"}, {"type": "xy"}, {"type": "xy"}],
    ]

    st.markdown(
    f"""<div style='text-align: right;'>
<span style='margin-right: 20px;'>Effective Start Date: <span style='display:inline-block; margin-left: 5px;'><b>{s_text}</b></span></span>
<span style='margin-right: 20px;'>Effective End Date: <span style='display:inline-block; margin-left: 5px;'><b>{e_text}</b></span></span>
</div>
""",
    unsafe_allow_html=True,
)
    specs_additional2 = [
        [{"type": "xy"}, {"type": "xy"}, {"type": "xy"}, {"type": "xy"}, {"type": "xy"}, {"type": "xy"}],
        [{"type": "xy"}, {"type": "xy"}, {"type": "xy"}, {"type": "xy"}, {"type": "xy"}, {"type": "xy"}],
    ]

    tab1, tab2, tab3, tab4 = st.tabs(["Org Health", "Additional Metrics", "Attrition Insights", "Sanctions"])

    columns_layout = [0.08, 0.17, 0.08, 0.17, 0.08, 0.17, 0.08, 0.17]
    _, col2, _, col4, _, col6, _, _ = tab1.columns(columns_layout)
    _, col2_2, _, col4_2, _, col6_2, _, col8_2 = tab2.columns(columns_layout)

    hc_view = col2.radio("", ("Count", "Normalized Count"), key="hc_view", index=1)
    promo_view = col4.radio(
        "", ("Promotion Rate", "Count", "Normalized Count"), key="promo_view", index=0
    ) 
    hire_view = col6.radio("", ("Count", "Normalized Count"), key="hire_view", index=1)

    soc_view = col2_2.radio(
        "", ("Average", "Median", "Maximum"), key="soc_view", index=0
    )
    dc_view = col4_2.radio(
        "",
        ("Direct Report Count", "Direct Report Distribution"),
        key="dc_view",
        index=0,
    )
    cc_view = col6_2.radio(
        "", ("Code Committer Count", "Code Committer Percent"), key="cc_view", index=0
    )
    comp_view = col8_2.radio(
        "",
        ("Avg Compa Ratio", "Avg Base Salary (USD)", "Total Base Salary (USD)"),
        key="comp_view",
        index=0,
    )

    if promo_view == "Promotion Rate":
        promo_title = "Promotion Rate"
    else:
        promo_title = "Promotions"

    fig = make_subplots(
        rows=2,
        cols=6,
        shared_yaxes=True,
        vertical_spacing=0.07,
        column_widths=[0.25, 0.25, 0.25, 0.08, 0.08, 0.09],
        row_heights=[0.15, 0.9],
        specs=specs,
        subplot_titles=(
            "Headcount",
            promo_title,
            "Terminations and Hires",
            "Attrit Rates",
            "Vol <br> Attrition <br> Rates",
            "Invol <br> Attrition <br> Rates",
        ),
    )

    for i in range(6):
        fig.layout.annotations[i].update(font=dict(size=20, color="black"))

    fig_additional = make_subplots(
        rows=2,
        cols=4,
        shared_yaxes=True,
        column_widths=[0.25, 0.25, 0.25, 0.25],
        row_heights=[0.15, 0.9],
        vertical_spacing=0.07,
        specs=specs_additional,
        subplot_titles=(
            "Span of Control",
            "Direct Report Counts",
            "Code Committer",
            comp_view,
        ),
    )

    for i in range(4):
        fig_additional.layout.annotations[i].update(font=dict(size=20, color="black"))


    fig_sanction = make_subplots(
        rows=2,
        cols=6,
        shared_yaxes=True,
        column_widths=[0.25, 0.25, 0.08, 0.08, 0.09, 0.25],
        row_heights=[0.15, 0.9],
        vertical_spacing=0.07,
        specs=specs_additional2,
        subplot_titles=(
            "Active Sanctions",
            "Active Sanction Rate",
            "Success",
            "Vol <br> Terminations",
            "Invol <br> Terminations",
            "Total Sanctions",
        ),
    )

    for i in range(6):
        fig_sanction.layout.annotations[i].update(font=dict(size=20, color="black"))




    fig_sanction.update_xaxes(visible=False)
    fig_additional.update_xaxes(visible=False)
    fig.update_xaxes(visible=False)

    # Define the data for the bar charts
    hc_datas = [df_agg["end_count_manager"], df_agg["end_count_ic"]]
    hc_datas_norm = [df_agg["end_count_manager_norm"], df_agg["end_count_ic_norm"]]
    marker_colors = ["#144084", "#508DF0"]
    hc_names = ["Manager HC", "IC HC"]

    promo_datas = [
        df_agg["in_seat_promo"],
        df_agg["comp_promo_count"],
        df_agg["comp_or_in_seat_lat"],
    ]

    promo_datas_norm = [
        df_agg["in_seat_promo_norm"],
        df_agg["comp_promo_count_norm"],
        df_agg["comp_or_in_seat_lat_norm"],
    ]

    promo_marker_colors = ["#A16C17", "#E15759", "#F28E2B"]

    promo_names = ["In Seat Promos", "Comp Promos", "Lateral Move"]

    term_datas = [df_agg["term_count_viz"], df_agg["hire_count"]]
    term_datas_norm = [df_agg["term_count_viz_norm"], df_agg["hire_count_norm"]]
    term_marker_colors = ["#358271", "#7BC0AE"]
    term_names = ["Terms", "Hires"]

    attrit_data = [df_agg["term_rate"]]
    attrit_marker_colors = ["#B4B4B4"]
    attrit_names = ["Total Attrits"]

    attrit_data_vol = [df_agg["term_rate_vol"]]
    attrit_marker_colors_vol = ["#969696"]
    attrit_names_vol = ["Vol Attrits"]

    attrit_data_invol = [df_agg["term_rate_invol"]]
    attrit_marker_colors_invol = ["#787878"]
    attrit_names_invol = ["Invol Attrits"]

    soc_dict = {
        "Average": df_agg["avg_soc"],
        "Median": df_agg["median_soc"],
        "Maximum": df_agg["max_soc"],
    }

    soc_dict_ttl = {
        "Average": df_agg_total["avg_soc"],
        "Median": df_agg_total["median_soc"],
        "Maximum": df_agg_total["max_soc"],
    }

    dc_dict = {
        "Direct Report Count": "Normalized Count",
        "Direct Report Distribution": "Percent",
    }

    dc_dict_ttl = {
        "Direct Report Count": [
            df_agg_total["LT3_DC"],
            df_agg_total["LT7_DC"],
            df_agg_total["GT7_DC"],
        ],
        "Direct Report Distribution": [
            df_agg_total["LT3_DC_DIST"],
            df_agg_total["LT7_DC_DIST"],
            df_agg_total["GT7_DC_DIST"],
        ],
    }

    dc_dict_ttl_format = {
        "Direct Report Count": ".d",
        "Direct Report Distribution": ".1%",
    }

    cc_dict = {"Code Committer Count": "", "Code Committer Percent": "Percent"}

    cc_dict_ttl = {
        "Code Committer Count": [df_agg_total["git_commit_count"]],
        "Code Committer Percent": [df_agg_total["git_commit_percent"]],
    }

    cc_dict_ttl_format = {"Code Committer Count": ".d", "Code Committer Percent": ".1%"}

    comp_dict = {
        "Avg Compa Ratio": [[df_agg["avg_compa_ratio"]], ["Compa Ratio"], ".2f"],
        "Avg Base Salary (USD)": [
            [df_agg["avg_base_usd"]],
            ["Avg Base Salary USD"],
            "$,.0f",
        ],
        "Total Base Salary (USD)": [
            [df_agg["ttl_base_usd"]],
            ["Total Base Salary USD"],
            "$,.0f",
        ],
    }

    comp_dict_ttl = {
        "Avg Compa Ratio": [df_agg_total["avg_compa_ratio"]],
        "Avg Base Salary (USD)": [df_agg_total["avg_base_usd"]],
        "Total Base Salary (USD)": [df_agg_total["ttl_base_usd"]],
    }

    hc_fig = bar_chart_ohp(
        df_agg[view_by], hc_datas, hc_datas_norm, marker_colors, hc_names, hc_view, ".d"
    )
    hc_fig_ttl = total_bar_chart_ohp(
        [df_agg_total["end_count_manager"], df_agg_total["end_count_ic"]],
        marker_colors,
        hc_names,
        ".d",
    )

    fig.add_trace(hc_fig.data[0], row=2, col=1)
    fig.add_trace(hc_fig.data[1], row=2, col=1)
    fig.add_trace(hc_fig_ttl.data[0], row=1, col=1)
    fig.add_trace(hc_fig_ttl.data[1], row=1, col=1)

    promo_fig = bar_chart_ohp(
        df_agg[view_by],
        promo_datas,
        promo_datas_norm,
        promo_marker_colors,
        promo_names,
        promo_view,
        ".d",
    )

    promo_fig_ttl = total_bar_chart_ohp(
        [
            df_agg_total["in_seat_promo"],
            df_agg_total["comp_promo_count"],
            df_agg_total["comp_or_in_seat_lat"],
        ],
        promo_marker_colors,
        promo_names,
        ".d",
        promo_view,
    )

    if promo_view == "Promotion Rate":
        fig.add_trace(promo_fig.data[0], row=2, col=2)
        fig.add_trace(promo_fig_ttl.data[0], row=1, col=2)
    else:
        fig.add_trace(promo_fig.data[0], row=2, col=2)
        fig.add_trace(promo_fig.data[1], row=2, col=2)
        fig.add_trace(promo_fig.data[2], row=2, col=2)
        fig.add_trace(promo_fig_ttl.data[0], row=1, col=2)
        fig.add_trace(promo_fig_ttl.data[1], row=1, col=2)
        fig.add_trace(promo_fig_ttl.data[2], row=1, col=2)

    term_fig = bar_chart_ohp(
        df_agg[view_by],
        term_datas,
        term_datas_norm,
        term_marker_colors,
        term_names,
        hire_view,
        ".d",
        base=0,
    )
    term_fig_ttl = total_bar_chart_ohp(
        [df_agg_total["term_count_viz"], df_agg_total["hire_count"]],
        term_marker_colors,
        term_names,
        ".d",
        base=0,
    )

    fig.add_trace(term_fig.data[0], row=2, col=3)
    fig.add_trace(term_fig.data[1], row=2, col=3)
    fig.add_trace(term_fig_ttl.data[0], row=1, col=3)
    fig.add_trace(term_fig_ttl.data[1], row=1, col=3)

    total_attrit_fig = bar_chart_ohp(
        df_agg[view_by], attrit_data, attrit_data, attrit_marker_colors, attrit_names, "", ".1%"
    )
    total_attrit_fig_ttl = total_bar_chart_ohp(
        [df_agg_total["term_rate"]], attrit_marker_colors, attrit_names, ".1%"
    )

    fig.add_trace(total_attrit_fig.data[0], row=2, col=4)
    fig.add_trace(total_attrit_fig_ttl.data[0], row=1, col=4)

    vol_attrit_fig = bar_chart_ohp(
        df_agg[view_by],
        attrit_data_vol,
        attrit_data_vol,
        attrit_marker_colors_vol,
        attrit_names_vol,
        "",
        ".1%",
    )
    vol_attrit_fig_ttl = total_bar_chart_ohp(
        [df_agg_total["term_rate_vol"]],
        attrit_marker_colors_vol,
        attrit_names_vol,
        ".1%",
    )

    fig.add_trace(vol_attrit_fig.data[0], row=2, col=5)
    fig.add_trace(vol_attrit_fig_ttl.data[0], row=1, col=5)

    invol_attrit_fig = bar_chart_ohp(
        df_agg[view_by],
        attrit_data_invol,
        attrit_data_invol,
        attrit_marker_colors_invol,
        attrit_names_invol,
        "",
        ".1%",
    )
    invol_attrit_fig_ttl = total_bar_chart_ohp(
        [df_agg_total["term_rate_invol"]],
        attrit_marker_colors_invol,
        attrit_names_invol,
        ".1%",
    )

    fig.add_trace(invol_attrit_fig.data[0], row=2, col=6)
    fig.add_trace(invol_attrit_fig_ttl.data[0], row=1, col=6)

    soc_fig = bar_chart_ohp(
        df_agg[view_by],
        [soc_dict[soc_view]],
        [df_agg["avg_soc"]],
        ["#F4BBC9"],
        ["Span of Control"],
        soc_view,
        ".1f",
    )
    fig_additional.add_trace(soc_fig.data[0], row=2, col=1)

    soc_fig_ttl = total_bar_chart_ohp(
        [soc_dict_ttl[soc_view]], ["#F4BBC9"], ["Span of Control"], ".1f"
    )
    fig_additional.add_trace(soc_fig_ttl.data[0], row=1, col=1)

    dc_fig = bar_chart_ohp(
        df_agg[view_by],
        [df_agg["LT3_DC"], df_agg["LT7_DC"], df_agg["GT7_DC"]],
        [df_agg["LT3_DC_dist"], df_agg["LT7_DC_dist"], df_agg["GT7_DC_dist"]],
        direct_report_color_list,
        direct_report_name_list,
        dc_dict[dc_view],
        ".d",
    )

    dc_fig_ttl = total_bar_chart_ohp(
        dc_dict_ttl[dc_view],
        direct_report_color_list,
        direct_report_name_list,
        dc_dict_ttl_format[dc_view],
    )

    fig_additional.add_trace(dc_fig.data[0], row=2, col=2)
    fig_additional.add_trace(dc_fig.data[1], row=2, col=2)
    fig_additional.add_trace(dc_fig.data[2], row=2, col=2)

    fig_additional.add_trace(dc_fig_ttl.data[0], row=1, col=2)
    fig_additional.add_trace(dc_fig_ttl.data[1], row=1, col=2)
    fig_additional.add_trace(dc_fig_ttl.data[2], row=1, col=2)
    # Update layout as needed
    cc_fig = bar_chart_ohp(
        df_agg[view_by],
        [df_agg["git_commit_count"]],
        [df_agg["git_commit_percent"]],
        ["#C0AFE2"],
        ["Code Committer"],
        cc_dict[cc_view],
        ".1f",
    )

    cc_fig_ttl = total_bar_chart_ohp(
        cc_dict_ttl[cc_view],
        ["#C0AFE2"],
        ["Code Committer"],
        cc_dict_ttl_format[cc_view],
    )

    fig_additional.add_trace(cc_fig.data[0], row=2, col=3)
    fig_additional.add_trace(cc_fig_ttl.data[0], row=1, col=3)

    comp_fig = bar_chart_ohp(
        df_agg[view_by],
        comp_dict[comp_view][0],
        comp_dict[comp_view][0],
        ["#8BCA84"],
        comp_dict[comp_view][1],
        "",
        comp_dict[comp_view][2],
    )
    comp_fig_ttl = total_bar_chart_ohp(
        comp_dict_ttl[comp_view],
        ["#8BCA84"],
        comp_dict[comp_view][1],
        comp_dict[comp_view][2],
    )
    fig_additional.add_trace(comp_fig_ttl.data[0], row=1, col=4)
    fig_additional.add_trace(comp_fig.data[0], row=2, col=4)

    fig.update_layout(barmode="stack", showlegend=False, height=900)

    steps = 0.80 / (len(df_agg[view_by]))
    ends = [0 + steps * e for e in np.arange(0, len(df_agg[view_by]) + 1)]
    shapes = []
    colors = ["grey", "rgba(0,0,0,0)"] * len(df_agg[view_by])

    text_list = comp_dict[comp_view][0]
    text_list = text_list[0]
    text_list = text_list.to_list()

    if 0 in text_list:
        positions_of_zero = [
            index for index, value in enumerate(text_list) if value == 0
        ]
        end_values_zero_positions = [ends[index] for index in positions_of_zero]
        end_values_zero_positions = [x + steps / 2 for x in end_values_zero_positions]

        for end_value in end_values_zero_positions:
            fig_additional.add_annotation(
                xref="paper",
                yref="paper",
                x=0.94,
                y=end_value,
                text="Fewer then 20 Employees",
                showarrow=False,
                font=dict(family="Arial, sans-serif", size=10, color="#000000"),
            )

    # set up shapes for alternating background colors
    for i, e in enumerate(ends):
        shapes.append(
            dict(
                type="rect",
                xref="paper",
                yref="paper",
                x0=0,
                y0=e - steps,
                x1=1,
                y1=e,
                fillcolor=colors[i],
                opacity=0.35,
                layer="below",
                line_width=0,
            )
        )

    ts_x_coords = [[0,0.21], [0.23,0.46], [0.48,0.70], [0.72,1]]
    ts_colors = ["#508DF0", "#A16C17", "#7BC0AE", "#B4B4B4"]
    ts_x_coords_add = [[0, 0.22], [0.24, 0.49], [0.51, 0.75], [0.77, 1]]
    ts_colors_add = ["#F4BBC9", "#A16C17", "#B4B4B4", "#7BC0AE"]
    ts_x_coords_sanction = [[0, 0.205], [0.215, 0.45], [0.47, 0.77], [0.785, 1]]
    ts_colors_sanction = ["#144084", "#508DF0", "#F4BBC9", "#C0AFE2"]

    fig.update_layout(xaxis=dict(showgrid=False), shapes=shapes)
    fig_additional.update_layout(xaxis=dict(showgrid=False), shapes=shapes)
    fig_sanction.update_layout(xaxis=dict(showgrid=False), shapes=shapes)

    for cord, color in zip(ts_x_coords, ts_colors):
        fig.add_shape(
            type="rect",
            xref="paper",
            yref="paper",
            x0=cord[0],
            y0=0.81,
            x1=cord[1],
            y1=1,
            fillcolor=color,
            opacity=0.15,
            layer="below",
            line_width=0,
        )

    for cord, color in zip(ts_x_coords_add, ts_colors_add):
        fig_additional.add_shape(
            type="rect",
            xref="paper",
            yref="paper",
            x0=cord[0],
            y0=0.81,
            x1=cord[1],
            y1=1,
            fillcolor=color,
            opacity=0.15,
            layer="below",
            line_width=0,
        )

    for cord, color in zip(ts_x_coords_sanction, ts_colors_sanction):
        fig_sanction.add_shape(
            type="rect",
            xref="paper",
            yref="paper",
            x0=cord[0],
            y0=0.81,
            x1=cord[1],
            y1=1,
            fillcolor=color,
            opacity=0.15,
            layer="below",
            line_width=0,
        )
        
    promo_text_colors = ["#A16C17", "#E15759", "#F28E2B"]
    promo_text_pos = [0.25, 0.3, 0.4]
    promo_text_names = ["In Seat<br> Promos", "Comp<br> Promos", "Lateral<br> Move"]
    promo_font_colors = ["#FFFFFF", "#FFFFFF", "#FFFFFF"]

    text_colors = [
        "#144084",
        "#508DF0",
        "#358271",
        "#7BC0AE",
    ]
    text_pos = [0.005, 0.15, 0.53, 0.64]
    text_names = [
        "Manager",
        "IC",
        "Terms",
        "Hires"
    ]
    font_colors = [
        "#FFFFFF",
        "#FFFFFF",
        "#FFFFFF",
        "#000000",
    ]

    if promo_view != "Promotion Rate":
        text_colors.extend(promo_text_colors)
        text_pos.extend(promo_text_pos)
        text_names.extend(promo_text_names)
        font_colors.extend(promo_font_colors)

    text_colors_add = ["#FFEBEB", "#FF4500", "#800080"]
    text_pos_add = [0.26, 0.31, 0.44]
    text_names_add = [
        "< 3",
        ">=4 & <=7",
        "> 7",
    ]
    font_colors_add = ["#000000", "#FFFFFF", "#FFFFFF"]

    for text, color, pos, font_color in zip(
        text_names, text_colors, text_pos, font_colors
    ):
        fig.add_annotation(
            xref="paper",
            yref="paper",
            # The arrow head will be 25% along the x axis, starting from the left
            x=pos,
            # The arrow head will be 40% along the y axis, starting from the bottom
            y=0.87,
            text=text,
            showarrow=False,
            font=dict(family="Arial, sans-serif", size=14, color=font_color),
            bgcolor=color,
        )

    for text, color, pos, font_color in zip(
        text_names_add, text_colors_add, text_pos_add, font_colors_add
    ):
        fig_additional.add_annotation(
            xref="paper",
            yref="paper",
            # The arrow head will be 25% along the x axis, starting from the left
            x=pos,
            # The arrow head will be 40% along the y axis, starting from the bottom
            y=0.87,
            text=text,
            showarrow=False,
            font=dict(family="Arial, sans-serif", size=14, color=font_color),
            bgcolor=color,
        )

        figs = [fig, fig_additional, fig_sanction]
        for fig_ind in figs:

            fig_ind.update_yaxes(
                    tickfont=dict(
                        family="Arial",
                        size=14,
                        color="black"

                )
            )

            fig_ind.update_layout(
                yaxis=dict(
                    tickfont=dict(
                        family="Arial",
                        size=20,
                        color="black"
                    )
                )
            )

    fig_additional.update_layout(barmode="stack", showlegend=False, height=900)

    #Term Reasons dictionary
    term_reason_dict = {
        "TERM_REASON": "Termination Reason",
        "TERM_VOL": "Voluntary Termination"
    }

    display_term_names = list(term_reason_dict.values())


    tab1.plotly_chart(fig, use_container_width=True)
    tab2.plotly_chart(fig_additional, use_container_width=True)
    col1_tab3, col2_tab3 = tab3.columns([1, 6])
    term_select_label = col1_tab3.selectbox("Chart View By", display_term_names, index=1)

    term_select = {v: k for k, v in term_reason_dict.items()}.get(term_select_label)
    selected_term_label = term_reason_dict.get(term_select)

    df_agg_term = (
        df_term
        .groupby(term_select)
        .agg(pl.count().alias("Number of Employees"))
        .sort("Number of Employees", descending=False)
    )

    mapping = {
        True: "#99deac",
        False: "#de99a1",
    }

    if term_select_label == "Termination Reason":
        df_term1 = df_term.unique(subset=["TERM_VOL", "TERM_REASON"])
        df_term1 = df_term1.select(["TERM_VOL", "TERM_REASON"])

        df_agg_term = df_agg_term.join(df_term1, on="TERM_REASON",
                                         how="left")

        df_agg_term = df_agg_term.with_columns(
            pl.col("TERM_VOL").map_dict(mapping, default="#b50c20").alias("color")
        )

    else:
        df_agg_term = df_agg_term.with_columns(
            pl.col("TERM_VOL").map_dict(mapping).alias("color")
        )

    df_agg_term = df_agg_term.with_columns(
        pl.col("TERM_VOL").map_dict({True: "Voluntary", False: "Involuntary"}).alias("TERM_VOL")
    )

    fig_attrit = go.Figure(
        go.Bar(
            x=df_agg_term["Number of Employees"],
            y=df_agg_term[term_select],
            orientation="h",
            text=df_agg_term["Number of Employees"],
            textposition="outside",
            marker=dict(
                color=df_agg_term["color"],  # Use color coding
                line=dict(
                    color=None,
                    width=1.5
                )
            )
        )
    )

    fig_attrit.update_layout(
        title=f"{selected_term_label} Chart",
        xaxis_title="Number of Employees",
        yaxis_title=selected_term_label,
        height=750,
        showlegend=False,
    )

    tab4_col1, tab4_col2 = tab4.columns([1, 3.5])

    selected_reason = tab4_col1.multiselect("Select a Sanction Reason",
                                            ["Performance", "Conduct"],
                                            default=["Performance", "Conduct"])

    df_agg_investigation = ohp_sanction_aggregation(df_invest, view_by, start_date, end_date, selected_reason)
    df_agg_investigation = df_agg_investigation.sort("end_count", descending=False)
    df_total_agg_investigation = ohp_total_sanction_aggregation(df_invest, start_date, end_date, selected_reason)

    sanction_fig_ttl1 = total_bar_chart_ohp(
        [df_total_agg_investigation["iso_active_count"]],
        ["#144084"],
        ["Active Sanctions"],
        ".d",
    )
    fig_sanction.add_trace(sanction_fig_ttl1.data[0], row=1, col=1)

    sanction_fig_ttl2 = total_bar_chart_ohp(
        [df_total_agg_investigation["active_sanction_rate"]],
        ["#508DF0"],
        ["Active Sanction Rate"],
        ".2%",
    )
    fig_sanction.add_trace(sanction_fig_ttl2.data[0], row=1, col=2)

    sanction_fig_ttl3 = total_bar_chart_ohp(
        [df_total_agg_investigation["iso_success_count"]],
        ["#F4BBC9"],
        ["Successfully Passed Sanction"],
        ".d",
    )
    fig_sanction.add_trace(sanction_fig_ttl3.data[0], row=1, col=3)

    sanction_fig_ttl4 = total_bar_chart_ohp(
        [df_total_agg_investigation["iso_voluntary_count"]],
        ["#99deac"],
        ["Voluntary Termination"],
        ".d",
    )
    fig_sanction.add_trace(sanction_fig_ttl4.data[0], row=1, col=4)

    sanction_fig_ttl5 = total_bar_chart_ohp(
        [df_total_agg_investigation["iso_involuntary_count"]],
        ["#de99a1"],
        ["Involuntary Terminations"],
        ".d",
    )
    fig_sanction.add_trace(sanction_fig_ttl5.data[0], row=1, col=5)

    sanction_fig_ttl6 = total_bar_chart_ohp(
        [df_total_agg_investigation["sanction_count"]],
        ["#C0AFE2"],
        ["Total Sanctions"],
        ".d",
    )
    fig_sanction.add_trace(sanction_fig_ttl6.data[0], row=1, col=6)

    # Bar Chart Visuals

    sanction_fig_active_count = bar_chart_ohp(
        df_agg_investigation[view_by],
        [df_agg_investigation["iso_active_count"]],
        [df_agg_investigation["iso_active_count"]],
        ["#144084"],
        ["Sanction Count Active "],
        '',
        ".f",
    )
    fig_sanction.add_trace(sanction_fig_active_count.data[0], row=2, col=1)

    sanction_fig_sanction_rate = bar_chart_ohp(
        df_agg_investigation[view_by],
        [df_agg_investigation["active_sanction_rate"]],
        [df_agg_investigation["active_sanction_rate"]],
        ["#508DF0"],
        ["Sanction Count Active Rate "],
        '',
        ".2%",
    )

    fig_sanction.add_trace(sanction_fig_sanction_rate.data[0], row=2, col=2)

    sanction_fig_sucess = bar_chart_ohp(
        df_agg_investigation[view_by],
        [df_agg_investigation["iso_success_count"]],
        [df_agg_investigation["iso_success_count"]],
        ["#F4BBC9"],
        ["Successfully Passed Sanction"],
        '',
        ".f",
    )

    fig_sanction.add_trace(sanction_fig_sucess.data[0], row=2, col=3)

    sanction_fig_vol = bar_chart_ohp(
        df_agg_investigation[view_by],
        [df_agg_investigation["iso_voluntary_count"]],
        [df_agg_investigation["iso_voluntary_count"]],
        ["#99deac"],
        ["Voluntary Terminations"],
        '',
        ".f",
    )

    fig_sanction.add_trace(sanction_fig_vol.data[0], row=2, col=4)

    sanction_fig_invol = bar_chart_ohp(
        df_agg_investigation[view_by],
        [df_agg_investigation["iso_involuntary_count"]],
        [df_agg_investigation["iso_involuntary_count"]],
        ["#de99a1"],
        ["Involuntary Terminations"],
        '',
        ".f",
    )

    fig_sanction.add_trace(sanction_fig_invol.data[0], row=2, col=5)

    sanction_fig_sanction_count = bar_chart_ohp(
        df_agg_investigation[view_by],
        [df_agg_investigation["sanction_count"]],
        [df_agg_investigation["sanction_count"]],
        ["#C0AFE2"],
        ["Total Sanctions"],
        '',
        ".f",
    )

    fig_sanction.add_trace(sanction_fig_sanction_count.data[0], row=2, col=6)

    fig_sanction.update_layout(barmode="stack", showlegend=False, height=900)

    tab4.plotly_chart(fig_sanction, use_container_width=True)

    with tab3.container():

        col_chart, col_legend = tab3.columns([4, 1],)

        with col_chart:
            tab3.plotly_chart(fig_attrit, use_container_width=True)

        with col_legend:

            st.write("### Legend")

            st.markdown(
                """
                <div style="display: flex; align-items: center; margin-bottom: 8px;">
                    <div style="width: 20px; height: 20px; background-color: #99deac; margin-right: 10px;"></div>
                    <span>Voluntary</span>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.markdown(
                """
                <div style="display: flex; align-items: center;">
                    <div style="width: 20px; height: 20px; background-color: #de99a1; margin-right: 10px;"></div>
                    <span>Involuntary</span>
                </div>
                """,
                unsafe_allow_html=True
            )

    _, col2_help, _, col4_help, _, col6_help, _, col8_help = tab1.columns(
        columns_layout
    )

    _, col2_2_help, _, col4_2_help, _, col6_2_help, _, col8_2_help = tab2.columns(
        columns_layout
    )

    with col2_help.expander("Definition of Headcount"):
        st.markdown(
            """
                    <b>Headcount</b> : Active and On-Leave employees<br>
                            Ending HC is employees that are active at the end of the day and people who left Indeed on that day are not included in Ending HC.<br>
                            Worker Status = Active, On Leave. <br>
                            Includes employee types of: Regular, Expat, Seconded, Recruit and Fixed Terms (Excludes Interns)<br>
                    <br>
                    <b>Counts</b> : Number of distinct employees<br>
                    <b>Normalized Counts</b> : Full-scaled headcount         <br>
                    <br>
                    <b>Manager</b> : All People managers up to and including the CEO.<br>
                    <b>IC</b> : Individual Contributors
                    """,
            unsafe_allow_html=True,
        )

    with col4_help.expander("Definition of Promotions"):
        st.markdown(
            """
                    <b>Promotion Rate</b> : Percentage of employees who promoted. (= Promoted headcount / Average of starting and ending headcount)<br>
                    <b>Counts</b> : Number of distinct employees.<br>
                    <b>Normalized Counts</b> : Full-scaled view.<br>
                    <br>
                    <b>Promotion</b> : Employees who promoted within the given time period.<br>
                    <b>Lateral Move</b> : Employees who moved into a new role without promotion.<br>
                    <b>Other</b> : Change of work location, change of manager and other data change.
                    """,
            unsafe_allow_html=True,
        )

    with col6_help.expander("Definition of Termination and Hires"):
        st.markdown(
            """
                    <b>Counts</b> : Number of distinct employees.<br>
                    <b>Normalized Count</b> : Log-scaled view.<br>
                    <br>
                    <b>Termination</b>: Terminated employees. Includes employee types of: Regular, Expat, Seconded, Recruit and Fixed Terms (Excludes Interns). Does not Include No Show employees whose hire date is same as termination date.<br>
                    <br>
                    <b>Hire</b>: Externally hired employees. Includes employee types of: Regular, Expat, Seconded, Recruit and Fixed Terms. Include Rehires. Does not Include Interns, and No Show employees whose hire date is the same as termination date.
                    """,
            unsafe_allow_html=True,
        )

    with col8_help.expander("Definition of Attrition Rates"):
        st.markdown(
            """
                    <b>Attrition Rate</b> : Percentage of employees who left Indeed. (= Term headcount / Average of starting and ending headcount)<br>                    
                    <b>Voluntary</b>: Employees who left Indeed voluntarily.<br>
                    <b>Involuntary</b>: Employees who left Indeed involuntarily.<br>
                    <b>Total</b>: Both voluntary and involuntary termination.<br>
                    <br>
                    """,
            unsafe_allow_html=True,
        )

    with col2_2_help.expander("Definition of Span of Control"):
        st.markdown(
            """
                    <b>Span of Control</b><br>
                    <br>
                    Toggle between average, median, and maximum for number of direct reports people managers manage. 
                    """,
            unsafe_allow_html=True,
        )
    with col4_2_help.expander("Definition of Span of Control"):
        st.markdown(
            """
                        <b>Direct Report Counts</b><br>
                        <br>
                        Distribution of People Managers by how many direct reports a manager has. This will not include Contractors.
                        """,
            unsafe_allow_html=True,
        )
    with col6_2_help.expander("Definition of Code Committer"):
        st.markdown(
            """
                            <b>Code Committer</b><br>
                            Indeedians with a GitLab code commit on the last day in the selected date range, or within 13 weeks before that date.                            
                            <br>
                            <br>
                            <b>Code Committer %</b><br>
                            Code Committer count / Ending headcount<br>
                            <br>
                            <br>
                            Caveat: The count is only directionally correct and does not capture solely "writing code", since some code commits are done via tools or are merely configuration updates (e.g. translation, segment management activities).


                            """,
            unsafe_allow_html=True,
        )
    with col8_2_help.expander("Definition of Base Salary"):
        st.markdown(
            """
                        <b>Compa-ratio</b><br>
                        Base salary / Salary range mid point<br>
                        <br>
                        Compa-ratio of 1.0 means an employee is paid at midpoint of the salary range.<br>
                        <br>
                        An employee paid within Compa-ratio of 0.9 to 1.1 is within the middle part of their salary range.<br>
                        <br>
                        If Compa-ratio is lower than 1.0, that means the employee is paid lower than midpoint.
                        """,
            unsafe_allow_html=True,
        )

    _, col2_3_help, _, col4_3_help, _, col6_3_help, _, col8_3_help = tab4.columns(
        columns_layout
    )

    with col2_3_help.expander("Definition of Active Sanction"):
        st.markdown(
            """
                    <b>Active Sanction</b> : Number Employees who have a current active Sanction or Sanctions.
                    <br>
                            Sanctions include Performance and Conduct related sanctions. 
                            <br>
                            If a employee has 2 or more sanctions, they are only counted once.
                    """,
            unsafe_allow_html=True,
        )

    with col4_3_help.expander("Definition of Active Sanction Rate"):
        st.markdown(
            """
                    <b>Active Sanction Rate</b> : Percentage of employees who have a active sanction.
                    <br>
                            (Active Sanctions/Ending HC of the time period)
                    """,
            unsafe_allow_html=True,
        )

    with col6_3_help.expander("Definition of Sanction Outcomes"):
        st.markdown(
            """
                    <b>Success</b> : Number of employees who have successfully passed their sanction (During the time period selected) and remain employed at Indeed.
                    <br>
                    <b>Voluntary Termination</b> : A employee who voluntarily left their role at Indeed (During the time period selected) while on a Sanction.
                    <br>
                    <b>In_voluntary Termination</b>:A employee who was terminated by Indeed (During the time period selected) while on a Sanction.
                     """,
            unsafe_allow_html=True,
        )

        with col8_3_help.expander("Definition of Total Sanction "):
            st.markdown(
                """
                        <b>Total Sanctions</b> : All Sanctions that are active or the outcome has been decided (Success, Voluntarily or In-Voluntarily Terminated)
                        """,
                unsafe_allow_html=True,
            )


@handle_errors
def pie_visualisation(df):

    specs = [
        [{"type": "domain"}, {"type": "domain"}],
        [{"type": "domain"}, {"type": "domain"}],
        [{"type": "domain"}, {"type": "domain"}],
    ]

    fig = make_subplots(
        rows=3,
        cols=2,
        specs=specs,
        subplot_titles=[
            "Total Headcount Gender",
            "Total Headcount Ethnicity",
            "IC Headcount Gender",
            "IC Headcount Ethnicity",
            "Manager Headcount Gender",
            "Manager Headcount Ethnicity",
        ],
    )

    fig.add_trace(
        go.Pie(
            labels=gender_name_list,
            values=[
                df.select(pl.col("end_count_urg")).item(),
                df.select(pl.col("end_count_gender_maj")).item(),
                df.select(pl.col("end_count_gender_un")).item(),
            ],
            name="Total",
            marker_colors=gender_color_list,
        ),
        1,
        1,
    )
    fig.add_trace(
        go.Pie(
            labels=gender_name_list,
            values=[
                df.select(pl.col("end_count_urg_ic")).item(),
                df.select(pl.col("end_count_gender_maj_ic")).item(),
                df.select(pl.col("end_count_gender_un_ic")).item(),
            ],
            name="IC",
            marker_colors=gender_color_list,
        ),
        2,
        1,
    )
    fig.add_trace(
        go.Pie(
            labels=gender_name_list,
            values=[
                df.select(pl.col("end_count_urg_manager")).item(),
                df.select(pl.col("end_count_gender_maj_manager")).item(),
                df.select(pl.col("end_count_gender_un_manager")).item(),
            ],
            name="Manager",
            marker_colors=gender_color_list,
        ),
        3,
        1,
    )
    fig.add_trace(
        go.Pie(
            labels=ethnicity_name_list,
            values=[
                df.select(pl.col("end_count_urm")).item(),
                df.select(pl.col("end_count_eth_maj")).item(),
                df.select(pl.col("end_count_eth_un")).item(),
            ],
            name="Total",
            marker_colors=eth_color_list,
        ),
        1,
        2,
    )
    fig.add_trace(
        go.Pie(
            labels=ethnicity_name_list,
            values=[
                df.select(pl.col("end_count_urm_ic")).item(),
                df.select(pl.col("end_count_eth_maj_ic")).item(),
                df.select(pl.col("end_count_eth_un_ic")).item(),
            ],
            name="IC",
            marker_colors=eth_color_list,
        ),
        2,
        2,
    )
    fig.add_trace(
        go.Pie(
            labels=ethnicity_name_list,
            values=[
                df.select(pl.col("end_count_urm_manager")).item(),
                df.select(pl.col("end_count_eth_maj_manager")).item(),
                df.select(pl.col("end_count_eth_un_manager")).item(),
            ],
            name="Manager",
            marker_colors=eth_color_list,
        ),
        3,
        2,
    )

    fig.update_layout(margin={"l": 0, "b": 5, "r": 0, "t": 80})

    return fig


@handle_errors
def bar_visualisation_summary(df):

    specs = [[{"type": "xy"}, {"type": "xy"}], [{"type": "xy"}, {"type": "xy"}]]

    fig = make_subplots(
        rows=2,
        cols=2,
        specs=specs,
        subplot_titles=[
            "Gender Attrition Rate",
            "Gender Promotion Rate",
            "US Ethnicity Attrition Rate",
            "US Ethnicity Promotion Rate",
        ],
    )

    fig.add_trace(
        go.Bar(
            x=gender_name_list,
            y=[
                df.select(pl.col("term_rate_urg")).item(),
                df.select(pl.col("term_rate_gender_maj")).item(),
                df.select(pl.col("term_rate_gender_un")).item(),
            ],
            name="Attrition Rate",
            marker=dict(color=gender_color_list),
            text=[
                df.select(pl.col("term_rate_urg")).item(),
                df.select(pl.col("term_rate_gender_maj")).item(),
                df.select(pl.col("term_rate_gender_un")).item(),
            ],
            texttemplate="%{text:.1%}",
            hovertemplate=f"%{{x}} : %{{y:.1%}}",
            textposition="outside",
        ),
        1,
        1,
    )

    fig.add_trace(
        go.Bar(
            x=gender_name_list,
            y=[
                df.select(pl.col("promo_rate_urg")).item(),
                df.select(pl.col("promo_rate_gender_maj")).item(),
                df.select(pl.col("promo_rate_gender_un")).item(),
            ],
            name="Promotion Rate",
            marker=dict(color=gender_color_list),
            text=[
                df.select(pl.col("promo_rate_urg")).item(),
                df.select(pl.col("promo_rate_gender_maj")).item(),
                df.select(pl.col("promo_rate_gender_un")).item(),
            ],
            texttemplate="%{text:.1%}",
            hovertemplate=f"%{{x}} : %{{y:.1%}}",
            textposition="outside",
        ),
        1,
        2,
    )

    fig.add_trace(
        go.Bar(
            x=ethnicity_name_list,
            y=[
                df.select(pl.col("term_rate_urm")).item(),
                df.select(pl.col("term_rate_eth_maj")).item(),
                df.select(pl.col("term_rate_eth_un")).item(),
            ],
            name="Attrition Rate",
            marker=dict(color=eth_color_list),
            text=[
                df.select(pl.col("term_rate_urm")).item(),
                df.select(pl.col("term_rate_eth_maj")).item(),
                df.select(pl.col("term_rate_eth_un")).item(),
            ],
            texttemplate="%{text:.1%}",
            hovertemplate=f"%{{x}} : %{{y:.1%}}",
            textposition="outside",
        ),
        2,
        1,
    )

    fig.add_trace(
        go.Bar(
            x=ethnicity_name_list,
            y=[
                df.select(pl.col("promo_rate_urm")).item(),
                df.select(pl.col("promo_rate_eth_maj")).item(),
                df.select(pl.col("promo_rate_eth_un")).item(),
            ],
            name="Promotion Rate",
            marker=dict(color=eth_color_list),
            text=[
                df.select(pl.col("promo_rate_urm")).item(),
                df.select(pl.col("promo_rate_eth_maj")).item(),
                df.select(pl.col("promo_rate_eth_un")).item(),
            ],
            texttemplate="%{text:.1%}",
            hovertemplate=f"%{{x}} : %{{y:.1%}}",
            textposition="outside",
        ),
        2,
        2,
    )

    for i in range(1, 3):
        for j in range(1, 3):
            fig.update_xaxes(
                tickangle=-45,
                tickfont=dict(size=14, color="black", family="Arial, sans-serif"),
                showgrid=False,
                row=i,
                col=j,
            )
            fig.update_yaxes(
                tickformat=".1%",
                tickfont=dict(size=14, color="black", family="Arial, sans-serif"),
                showgrid=False,
                row=i,
                col=j,
            )

    # Update layout
    fig.update_layout(
        autosize=False,
        width=500,
        height=675,
        margin=dict(l=0, b=5, r=0, t=80),
        showlegend=False,
    )

    # Update traces
    fig.update_traces(
        textposition="inside",
        textfont=dict(family="Arial, sans-serif", size=12, color="black"),
    )
    return fig

def line_chart_wt(x, y, title, format, name):

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=x,
        y=y,
        mode='lines+markers+text',
        marker_color=total_color,
        hovertemplate=f"{name} : %{{y:{format}}} <br>",
        text=y,  # Text labels
        textposition='top center'  # Position of the text labels
    ))

    fig.update_traces(
        texttemplate=f"%{{text:{format}}}",
        textfont=dict(family="Arial, sans-serif", size=12, color="black"),
    )

    fig.update_layout(
        yaxis_tickformat=format,
        title={
            'text': title,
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
            showgrid=False,
        ),
        yaxis=dict(
            tickfont=dict(
                size=14,
                color="black",  # Adjust the color if needed
                family="Arial, sans-serif",
            ),
            showgrid=False,
        ))

    return fig



@st.fragment()
def working_time_visuals(df, view_by, s, e, initial_run):

    new_df = df.copy()
    leave_df = df.copy()

    col1_wt, col2_wt = st.columns([1, 2])
    col1_wt1, col1_wt2 = col1_wt.columns([1, 1])

    time_off_cat = col1_wt1.multiselect(
        "Select Time Off Categories",
        df["TIME_OFF_CAT"].unique(),
        default=["All"],
    )


    if "All" not in time_off_cat and time_off_cat != []:
        df = df[(df["TIME_OFF_CAT"].isin(time_off_cat)) | (df["TIME_OFF_CAT"] == "All")]

    leave_cat = col1_wt2.multiselect(
        "Select LOA Categories",
        leave_df["LEAVE_CAT"].unique(),
        default=["All"]
    )

    if "All" not in leave_cat and leave_cat != []:
        leave_df = leave_df[(leave_df["LEAVE_CAT"].isin(leave_cat)) | (leave_df["LEAVE_CAT"] == "All")]


    time_off_filter = time_off_cat
    cchl2_filter = st.session_state.selected_cchl2
    cchl3_filter = st.session_state.selected_cchl3
    cchl4_filter = st.session_state.selected_cchl4
    country_filter = st.session_state.selected_countries
    region_filter = st.session_state.selected_regions
    slt_filter = st.session_state.selected_slt
    slt1_filter = st.session_state.selected_slt_1
    job_lev_filter = st.session_state.selected_job_lev


    filter_params = {
    "Cost Center Hierarchy 2": cchl2_filter,
    "Cost Center Hierarchy 3": cchl3_filter,
    "Cost Center Hierarchy 4": cchl4_filter,
    "Country": country_filter,
    "Region": region_filter,
    "Job Level": job_lev_filter,
    "SLT": slt_filter,
    "SLT +1": slt1_filter
    }

    where_clauses = []

    for column, values in filter_params.items():
        if len(values) > 0 and "All" not in values:
            placeholders = ', '.join([f'\'{value}\'' for value in values])
            where_clause = f"AND \"{column}\" IN ({placeholders})"
            where_clauses.append(where_clause)

    where_clause_str = '\n'.join(where_clauses)

    if len(time_off_filter) > 0 and "All" not in time_off_filter:
        time_off_placeholder = ', '.join([f'\'{value}\'' for value in time_off_filter])
        time_off_where_str = f"AND \"TIME_OFF_CAT\" IN ({time_off_placeholder})"
    else:
        time_off_where_str = ""

    df = pl.from_pandas(df)
    new_df = pl.from_pandas(new_df)
    leave_df = pl.from_pandas(leave_df)

    totals_by_ee = df.group_by("Employee ID").agg(
        pl.col("SUM_TIME_OFF").sum().alias("total_time_off_days"),
        pl.col("SUM_LEAVE").sum().alias("total_leave_days")
    )

    wt_tab1, wt_tab2 = st.tabs(["Time Off", "Leave of Absence"])

    if view_by == "Time Off/LOA Categories":
        wt_df_1 = pto_aggregation_vb_special(df, e, "TIME_OFF", new_df)
        wt_df_2 =  pto_aggregation_vb_special(leave_df, e, "LEAVE", new_df)
    else:
        df_agg, df_hist = pto_aggregation(df, e, view_by, new_df)
        df_agg_leave, df_hist_leave = pto_aggregation(leave_df, e, view_by, new_df)
        wt_df_1 = df_agg.select([view_by, "end_count", "avg_ee_count_per_day_off_time", "avg_time_off_rate", "avg_time_off_days", "end_count_on_time_off"])
        wt_df_2 = df_agg_leave.select([view_by, "end_count", "avg_ee_count_per_day_off_leave", "avg_leave_rate", "avg_leave_days", "end_count_on_leave"])

    if len(wt_df_1) != 0:

        if view_by == "Time Off/LOA Categories":

            wt_tab1.write("")
            wt_tab1.write("")
            wt_tab1.subheader(
                "What was the average Time Off days and rate taken by Time Category? How many employees used this Time Off across the time period?")
            wt_tab1.write("")
            
            wt_tab1.dataframe(wt_df_1, column_config={
                "TIME_OFF_CAT": st.column_config.TextColumn(label="Time Off Category"),
                "avg_days": st.column_config.ProgressColumn(
                    "Avg Days of Time Off Used",
                    format="%d",
                    max_value= wt_df_1.select(pl.max("avg_days")).item(),
                         ),
                "count_employees": st.column_config.Column(label=f"Count of Employees who used this time off")
            })
            
            wt_tab2.write("")
            wt_tab2.write("")
            wt_tab2.subheader(
                "What was the average LOA days and rate taken by LOA Category? How many employees this LOA across the time period?")
            wt_tab2.write("")
            
            wt_tab2.dataframe(wt_df_2, column_config={
                "LEAVE_CAT": st.column_config.TextColumn(label="LOA Category"),
                "avg_days": st.column_config.ProgressColumn(
                    "Avg Days of LOA Used",
                    format="%d",
                    max_value= wt_df_2.select(pl.max("avg_days")).item(),
                         ),
                "count_employees": st.column_config.Column(label=f"Count of Employees who used this leave")
            })
        else:

            wt_tab1.write("")
            wt_tab1.write("")
            wt_tab1.subheader(
                "What was the average Time Off days and rate taken? How many employees took Time Off on average per day?")
            wt_tab1.write("")
            
            wt_tab1.dataframe(wt_df_1, column_config={
                "end_count": st.column_config.Column(label=f"End Count as of {e}"),
                "avg_ee_count_per_day_off_time": st.column_config.ProgressColumn(
                    "Avg Employee Count on Time Off Per Day",
                    help=f"This is calculated by multiplying the Time Off rate by the count of employees on {e}",
                    format="%d",
                    max_value= wt_df_1.select(pl.max("avg_ee_count_per_day_off_time")).item(),
                         ),
                "avg_time_off_rate": st.column_config.ProgressColumn(
                    "Avg Time Off Rate",
                    help=f"For the employees employed on {e}, this is the average Time Off rate taken between {s} and {e}."
                         f" Each employee has a Time Off rate and it is calculated by dividing the Time Off days by the total business days between {s} and {e}.",
                    format="%.1f%%",
                    max_value=wt_df_1.select(pl.max("avg_time_off_rate")).item(),
                ),
                "avg_time_off_days": st.column_config.ProgressColumn(
                    "Avg Time Off Days",
                    help=f"For the employees employed on {e}, this is the average Time Off taken between {s} and {e}.",
                    format="%d",
                    max_value=wt_df_1.select(pl.max("avg_time_off_days")).item(),
                ),
                "end_count_on_time_off": st.column_config.Column(label=f"Count that used Time Off")
            })

            wt_tab2.write("")
            wt_tab2.write("")
            wt_tab2.subheader(
                "What was the average LOA days and rate taken? How many employees took LOA on average per day?")
            wt_tab2.write("")

            wt_tab2.dataframe(wt_df_2, column_config={
                "end_count": st.column_config.Column(label=f"End Count as of {e}"),
                "avg_ee_count_per_day_off_leave": st.column_config.ProgressColumn(
                    "Avg Employee Count on LOA Per Day",
                    help=f"This is calculated by multiplying the LOA rate by the count of employees on {e}",
                    format="%d",
                    max_value= wt_df_2.select(pl.max("avg_ee_count_per_day_off_leave")).item(),
                         ),
                "avg_leave_rate": st.column_config.ProgressColumn(
                    "Avg LOA Rate",
                    help=f"For the employees employed on {e}, this is the average LOA rate taken between {s} and {e}."
                         f" Each employee has a LOA rate and it is calculated by dividing the LOA days by the total business days between {s} and {e}.",
                    format="%.1f%%",
                    max_value=wt_df_2.select(pl.max("avg_leave_rate")).item(),
                ),
                "avg_leave_days": st.column_config.ProgressColumn(
                    "Avg LOA Days",
                    help=f"For the employees employed on {e}, this is the average LOA taken between {s} and {e}.",
                    format="%d",
                    max_value=wt_df_2.select(pl.max("avg_leave_days")).item(),
                ),
                "end_count_on_leave": st.column_config.Column(
                label=f"Count that used LOA")
            })

            lower_quartile = df_hist.select(pl.col("time_off_rate").quantile(0.25)).item()

            count_lower_q = df_hist.filter(pl.col("time_off_rate") < lower_quartile).height


            fig_hist_time = go.Figure(data=[go.Histogram(x=df_hist["time_off_rate"],
                                                         marker_color=total_color,
                                                         nbinsx=50)])

            fig_hist_time.add_vline(x=lower_quartile, line_width=3, line_dash="dash", line_color="green")

            fig_hist_time.add_annotation(
                text=f"Lower Quartile Bound: <br> {lower_quartile * 100:.1f}%",
                xref="x",
                yref="paper",  # Use 'paper' to position relative to the plot area
                x=lower_quartile - (lower_quartile*0.4),  # Adjust the x position as needed
                y=0.99,  # Adjust the y position as needed
                showarrow=False,
            )

            fig_hist_time.update_layout(
                xaxis_tickformat=".1%",
                title={
                    'text': "Histogram of Time Off Rate",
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
                    showgrid=False,
                ),
                yaxis=dict(
                    tickfont=dict(
                        size=14,
                        color="black",  # Adjust the color if needed
                        family="Arial, sans-serif",
                    ),
                    showgrid=False,
                ))
            st.write('')
            st.write('')

            wt_tab1.subheader("How many workers took significantly less Time Off than others?")

            wt_tab1.write(f"**{count_lower_q}** workers have a Time Off Rate less than **{lower_quartile * 100:.1f}%**,"
                          f" which the lower quartile of the Time Off Rate distribution.")

            wt_tab1.plotly_chart(fig_hist_time, use_container_width=True)
            st.write('')
            st.write('')

    else:
        wt_tab1.warning(f"Your filter selections have returned no data as of {e}. "
                        f"Please change your filter selections to perform comparisons.")
        wt_tab2.warning(f"Your filter selections have returned no data as of {e}. "
                        f"Please change your filter selections to perform comparisons.")


    df_agg_q = pto_trend_aggregation(df, new_df, "Q")
    df_agg_m = pto_trend_aggregation(df, new_df, "M")

    wt_tab1.subheader("Has Time Off trend changed over time?")
    wt_tab2.subheader("Has LOA trend changed over time?")

    wt_tab1_q, wt_tab1_m, wt_tab1_d = wt_tab1.tabs(["Quarterly", "Monthly", "Day of the Week"])
    wt_tab2_q, wt_tab2_m = wt_tab2.tabs(["Quarterly", "Monthly"])

    time_days_q_fig = line_chart_wt(df_agg_q["YEAR_Q_MARKER"], df_agg_q["avg_time_off_days"],
                                          "Average Time Off Days Per Quarter", ".1f", "Time Off Days")
    time_rate_q_fig = line_chart_wt(df_agg_q["YEAR_Q_MARKER"], (df_agg_q["avg_time_off_rate"]/100),
                                          "Average Time Off Rate Per Quarter", ".1%", "Time Off Rate")
    time_days_m_fig = line_chart_wt(df_agg_m["CALENDAR_YEAR_MONTH"], df_agg_m["avg_time_off_days"],
                                          "Average Time Off Days Per Month", ".1f", "Time Off Days")
    time_rate_m_fig = line_chart_wt(df_agg_m["CALENDAR_YEAR_MONTH"], (df_agg_m["avg_time_off_rate"]/100),
                                          "Average Time Off Rate Per Month", ".1%", "Time Off Rate")

    leave_days_q_fig = line_chart_wt(df_agg_q["YEAR_Q_MARKER"], df_agg_q["avg_leave_days"],
                                          "Average LOA Days Per Quarter", ".1f", "LOA Days")
    leave_rate_q_fig = line_chart_wt(df_agg_q["YEAR_Q_MARKER"], (df_agg_q["avg_leave_rate"]/100),
                                          "Average LOA Rate Per Quarter", ".1%", "LOA Rate")
    leave_days_m_fig = line_chart_wt(df_agg_m["CALENDAR_YEAR_MONTH"], df_agg_m["avg_leave_days"],
                                          "Average LOA Days Per Month", ".1f", "LOA Days")
    leave_rate_m_fig = line_chart_wt(df_agg_m["CALENDAR_YEAR_MONTH"], (df_agg_m["avg_leave_rate"]/100),
                                          "Average LOA Rate Per Month", ".1%",  "LOA Rate")


    wt_tab1_q.plotly_chart(time_days_q_fig, use_container_width=True)
    wt_tab1_m.plotly_chart(time_days_m_fig, use_container_width=True)
    wt_tab1_q.plotly_chart(time_rate_q_fig, use_container_width=True)
    wt_tab1_m.plotly_chart(time_rate_m_fig, use_container_width=True)

    wt_tab2_q.plotly_chart(leave_days_q_fig, use_container_width=True)
    wt_tab2_m.plotly_chart(leave_days_m_fig, use_container_width=True)
    wt_tab2_q.plotly_chart(leave_rate_q_fig, use_container_width=True)
    wt_tab2_m.plotly_chart(leave_rate_m_fig, use_container_width=True)


    conn = init_connection()
    df_wt_daily = pto_query_daily(s, e, conn, where_clause_str, time_off_where_str)
    close_database_connection(conn)

    time_off_rate_daily = line_chart_wt(df_wt_daily["DOW"], df_wt_daily["time_off_rate_per_day"],
                                          "Time Off Rate per Day", ".1%", "Time Off Rate")

    wt_tab1_d.plotly_chart(time_off_rate_daily, use_container_width=True)

