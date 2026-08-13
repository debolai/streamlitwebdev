import streamlit as st
from utils.sql import *
from utils.agg import *
from utils.filter import *
from utils.nav import Navbar
from utils.visuals import *
from main import *
from datetime import date
import time
import polars as pl
import pandas as pd
from datetime import datetime, timedelta
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from error import handle_errors
from pptx import Presentation
from pptx.util import Inches
from io import BytesIO
from plotly.io import to_image


@handle_errors
def main(ldap, access_dict):

    st.set_page_config("Trend View - Demo", page_icon="⚡", layout="wide")

    st.logo("utils/Indeed_Logo_RGB.png")

    logging.info("Trend view: " + "USER: " + ldap + " has access to" + str(access_dict))
    print("Trend view: " + "USER: " + ldap + " has access to" + str(access_dict))

    st.sidebar.header("Organisational Health Portfolio")
    st.header("Trend View - Demo")
    st.markdown("If you would like to further investigate any data points, particularly data related to gender and U.S. ethnicity, please contact your People Business Partner*")
    Navbar(access_dict)

    if "demographic" not in access_dict["products"]:
        st.warning(
            "You do not have access to this page, please contact HRA to discuss further"
        )
        return

    conn = init_connection()

    with st.sidebar.form("my_form"):
        d = st.date_input(
            "Select your effective dates for your data pull",
            (st.session_state.start_date, st.session_state.end_date),
            format="MM.DD.YYYY",
            help="Changing these dates will allow you to pick a new dataset within that timeframe and will call to the database on change",
        )
        s, e = d
        st.form_submit_button("Get new data from HRDM")
    st.session_state.start_date = s
    st.session_state.end_date = e
    st.query_params.from_dict({"start_date": s, "end_date": e})
    df = query(s, e, conn, "trend")
    close_database_connection(conn)

    df = rls_filter(access_dict, df)

    df = df.to_pandas()

    new_row_data = {
        "Cost Center Hierarchy 2": "All",
        "Cost Center Hierarchy 3": "All",
        "Cost Center Hierarchy 4": "All",
        "Country": "All",
        "Region": "All",
        "Job Level": "All",
        "Job Profile Group": "All",
        "SLT": "All",
        "SLT +1": "All",
        "Is Manager": "All",
    }
    new_row = pd.DataFrame([new_row_data])
    df = pd.concat([df, new_row], ignore_index=True)

    with st.sidebar:
        filter_df(df, "Trend", ldap)

    if "filtered_df" in st.session_state:
        result = st.session_state.pop("filtered_df")
        trend_view = st.session_state.pop("trend_view")
        result = pl.from_pandas(result)
        df_agg = trend_aggregation(result, s, e, trend_view)
    else:
        df = pl.from_pandas(df)
        trend_view = "Y"
        df_agg = trend_aggregation(df, s, e, trend_view)

    if trend_view == "Q":
        trend_filter = "YEAR_Q_MARKER"
        first_day = "FIRST_DAY_MARKER_Q"
        last_day = "LAST_DAY_MARKER_Q"
    else:
        trend_filter = "YEAR_MARKER"
        first_day = "FIRST_DAY_MARKER"
        last_day = "LAST_DAY_MARKER"

    df_agg = df_agg.filter(pl.col(trend_filter).is_not_null())

    st.markdown(
        """<div style='text-align: right;'>
<span style='margin-right: 20px;'>URG:<span style='display:inline-block; width:20px; height:12px; background-color:rgb(199, 66, 137); margin-left: 5px;'></span></span>
<span style='margin-right: 20px;'>Majority:<span style='display:inline-block; width:20px; height:12px; background-color:rgb(35, 126, 163); margin-left: 5px;'></span></span>
<span style='margin-right: 20px;'>Omitted:<span style='display:inline-block; width:20px; height:12px; background-color:rgb(146, 136, 238); margin-left: 5px;'></span></span>
<span style='margin-right: 20px;'>URM:<span style='display:inline-block; width:20px; height:12px; background-color:rgb(224, 169, 97); margin-left: 5px;'></span></span>
</div>
""",
        unsafe_allow_html=True,
    )

    ee_count_list = df_agg["end_count"].to_list()
    if any(x < 20 for x in ee_count_list):
        st.warning(
            "You have selected less than 20 employees during the time period selected, "
            "please select a larger population group, or change the time period"
        )
        st.stop()

    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs(
        [
            "Headcount",
            "Promotion",
            "Attrition",
            "Hires",
            "Layer Health",
            "Workforce Planning",
            "Compensation",
        ]
    )

    col1_tab1, col2_tab1, col3_tab1 = tab1.columns(3)
    col1_tab2, col2_tab2, col3_tab2 = tab2.columns(3)
    col1_tab3, col2_tab3, col3_tab3 = tab3.columns(3)
    col1_tab4, col2_tab4, col3_tab4 = tab4.columns(3)
    col1_tab5, col2_tab5, col3_tab5 = tab5.columns(3)
    col1_tab6, col2_tab6, col3_tab6 = tab6.columns(3)
    col1_tab7, col2_tab7, col3_tab7 = tab7.columns(3)

    fig_total_headcount = total_trend_bar(
        "Total Headcount",
        df_agg[trend_filter],
        df_agg["end_count"],
        df_agg["end_count"],
        "count",
    )

    fig_gender_headcount = grouped_trend_bar(
        "Headcount By Gender",
        df_agg[trend_filter],
        gender_name_list,
        [
            df_agg["end_count_urg"],
            df_agg["end_count_gender_maj"],
            df_agg["end_count_gender_un"],
        ],
        gender_color_list,
        [df_agg["urg_dist"], df_agg["gender_maj_dist"], df_agg["gender_un_dist"]],
        "dist",
    )

    fig_eth_headcount = grouped_trend_bar(
        "Headcount By US Ethnicity",
        df_agg[trend_filter],
        ethnicity_name_list,
        [
            df_agg["end_count_urm"],
            df_agg["end_count_eth_maj"],
            df_agg["end_count_eth_un"],
        ],
        eth_color_list,
        [df_agg["urm_dist"], df_agg["eth_maj_dist"], df_agg["eth_un_dist"]],
        "dist",
    )

    fig_total_tenure = total_trend_bar(
        "Avg Tenure",
        df_agg[trend_filter],
        df_agg["avg_tenure"],
        df_agg["avg_tenure"],
        "avg_year",
    )

    fig_gender_tenure = grouped_trend_bar(
        "Avg Tenure By Gender",
        df_agg[trend_filter],
        gender_name_list,
        [
            df_agg["avg_tenure_urg"],
            df_agg["avg_tenure_gender_maj"],
            df_agg["avg_tenure_gender_un"],
        ],
        gender_color_list,
        [
            df_agg["avg_tenure_urg"],
            df_agg["avg_tenure_gender_maj"],
            df_agg["avg_tenure_gender_un"],
        ],
        "year",
    )

    fig_eth_tenure = grouped_trend_bar(
        "Avg Tenure By US Ethnicity",
        df_agg[trend_filter],
        ethnicity_name_list,
        [
            df_agg["avg_tenure_urm"],
            df_agg["avg_tenure_eth_maj"],
            df_agg["avg_tenure_eth_un"],
        ],
        eth_color_list,
        [
            df_agg["avg_tenure_urm"],
            df_agg["avg_tenure_eth_maj"],
            df_agg["avg_tenure_eth_un"],
        ],
        "year",
    )

    fig_tenure_dist = grouped_trend_bar(
        "Tenure Distribution",
        df_agg[trend_filter],
        tenure_cat_list,
        [
            df_agg["tenure_cat_lt3"],
            df_agg["tenure_cat_3_1"],
            df_agg["tenure_cat_lt1_3"],
            df_agg["tenure_cat_3_5"],
            df_agg["tenure_cat_5_plus"],
        ],
        tenure_cat_color_list,
        [
            df_agg["tenure_cat_lt3_dist"],
            df_agg["tenure_cat_3_1_dist"],
            df_agg["tenure_cat_lt1_3_dist"],
            df_agg["tenure_cat_3_5_dist"],
            df_agg["tenure_cat_5_plus_dist"],
        ],
        "dist",
    )

    col1_tab1.plotly_chart(fig_total_headcount, use_container_width=True)
    col2_tab1.plotly_chart(fig_gender_headcount, use_container_width=True)
    col3_tab1.plotly_chart(fig_eth_headcount, use_container_width=True)
    col1_tab1.plotly_chart(fig_total_tenure, use_container_width=True)
    col2_tab1.plotly_chart(fig_gender_tenure, use_container_width=True)
    col3_tab1.plotly_chart(fig_eth_tenure, use_container_width=True)
    col1_tab1.plotly_chart(fig_tenure_dist, use_container_width=True)

    fig_promo = total_trend_bar(
        "Total Promo Rate",
        df_agg[trend_filter],
        df_agg["promo_rate"],
        df_agg["promo_count"],
        "rate",
    )

    fig_gender_promo = grouped_trend_bar(
        "Promotion Rate By Gender",
        df_agg[trend_filter],
        gender_name_list,
        [
            df_agg["promo_rate_urg"],
            df_agg["promo_rate_gender_maj"],
            df_agg["promo_rate_gender_un"],
        ],
        gender_color_list,
        [
            df_agg["promo_count_urg"],
            df_agg["promo_count_gender_maj"],
            df_agg["promo_count_gender_un"],
        ],
        "rate",
    )

    fig_eth_promo = grouped_trend_bar(
        "Promotion Rate By US Ethnicity",
        df_agg[trend_filter],
        ethnicity_name_list,
        [
            df_agg["promo_rate_urm"],
            df_agg["promo_rate_eth_maj"],
            df_agg["promo_rate_eth_un"],
        ],
        eth_color_list,
        [
            df_agg["promo_count_urm"],
            df_agg["promo_count_eth_maj"],
            df_agg["promo_count_eth_un"],
        ],
        "rate",
    )

    fig_ttp = total_trend_bar(
        "Avg Time to Promo",
        df_agg[trend_filter],
        df_agg["avg_ttp"],
        df_agg["avg_ttp"],
        "avg_year",
    )

    fig_gender_ttp = grouped_trend_bar(
        "Avg Time to Promo By Gender",
        df_agg[trend_filter],
        gender_name_list,
        [
            df_agg["avg_ttp_urg"],
            df_agg["avg_ttp_gender_maj"],
            df_agg["avg_ttp_gender_un"],
        ],
        gender_color_list,
        [
            df_agg["avg_ttp_urg"],
            df_agg["avg_ttp_gender_maj"],
            df_agg["avg_ttp_gender_un"],
        ],
        "year",
    )

    fig_eth_ttp = grouped_trend_bar(
        "Avg Time to Promo By US Ethnicity",
        df_agg[trend_filter],
        ethnicity_name_list,
        [df_agg["avg_ttp_urm"], df_agg["avg_ttp_eth_maj"], df_agg["avg_ttp_eth_un"]],
        eth_color_list,
        [df_agg["avg_ttp_urm"], df_agg["avg_ttp_eth_maj"], df_agg["avg_ttp_eth_un"]],
        "year",
    )

    col1_tab2.plotly_chart(fig_promo, use_container_width=True)
    col2_tab2.plotly_chart(fig_gender_promo, use_container_width=True)
    col3_tab2.plotly_chart(fig_eth_promo, use_container_width=True)
    col1_tab2.plotly_chart(fig_ttp, use_container_width=True)
    col2_tab2.plotly_chart(fig_gender_ttp, use_container_width=True)
    col3_tab2.plotly_chart(fig_eth_ttp, use_container_width=True)

    fig_attrit = total_trend_bar(
        "Total Attrition Rate",
        df_agg[trend_filter],
        df_agg["term_rate"],
        df_agg["term_count"],
        "rate",
    )

    fig_gender_attrit = grouped_trend_bar(
        "Attrition Rate By Gender",
        df_agg[trend_filter],
        gender_name_list,
        [
            df_agg["term_rate_urg"],
            df_agg["term_rate_gender_maj"],
            df_agg["term_rate_gender_un"],
        ],
        gender_color_list,
        [
            df_agg["term_count_urg"],
            df_agg["term_count_gender_maj"],
            df_agg["term_count_gender_un"],
        ],
        "rate",
    )

    fig_eth_attrit = grouped_trend_bar(
        "Attrition Rate By US Ethnicity",
        df_agg[trend_filter],
        ethnicity_name_list,
        [
            df_agg["term_rate_urm"],
            df_agg["term_rate_eth_maj"],
            df_agg["term_rate_eth_un"],
        ],
        eth_color_list,
        [
            df_agg["term_count_urm"],
            df_agg["term_count_eth_maj"],
            df_agg["term_count_eth_un"],
        ],
        "rate",
    )

    fig_attrit_vol = total_trend_bar(
        "Total Voluntary Attrition Rate",
        df_agg[trend_filter],
        df_agg["term_rate_vol"],
        df_agg["term_count_vol"],
        "rate",
    )

    fig_gender_attrit_vol = grouped_trend_bar(
        "Voluntary Attrition Rate By Gender",
        df_agg[trend_filter],
        gender_name_list,
        [
            df_agg["term_rate_urg_vol"],
            df_agg["term_rate_gender_maj_vol"],
            df_agg["term_rate_gender_un_vol"],
        ],
        gender_color_list,
        [
            df_agg["term_count_urg_vol"],
            df_agg["term_count_gender_maj_vol"],
            df_agg["term_count_gender_un_vol"],
        ],
        "rate",
    )

    fig_eth_attrit_vol = grouped_trend_bar(
        "Voluntary Attrition Rate By US Ethnicity",
        df_agg[trend_filter],
        ethnicity_name_list,
        [
            df_agg["term_rate_urm_vol"],
            df_agg["term_rate_eth_maj_vol"],
            df_agg["term_rate_eth_un_vol"],
        ],
        eth_color_list,
        [
            df_agg["term_count_urm_vol"],
            df_agg["term_count_eth_maj_vol"],
            df_agg["term_count_eth_un_vol"],
        ],
        "rate",
    )

    col1_tab3.plotly_chart(fig_attrit, use_container_width=True)
    col2_tab3.plotly_chart(fig_gender_attrit, use_container_width=True)
    col3_tab3.plotly_chart(fig_eth_attrit, use_container_width=True)
    col1_tab3.plotly_chart(fig_attrit_vol, use_container_width=True)
    col2_tab3.plotly_chart(fig_gender_attrit_vol, use_container_width=True)
    col3_tab3.plotly_chart(fig_eth_attrit_vol, use_container_width=True)

    fig_total_hires = total_trend_bar(
        "Total Hires",
        df_agg[trend_filter],
        df_agg["hire_count"],
        df_agg["hire_count"],
        "count",
    )

    fig_gender_hires = grouped_trend_bar(
        "Hires By Gender",
        df_agg[trend_filter],
        gender_name_list,
        [
            df_agg["hire_count_urg"],
            df_agg["hire_count_gender_maj"],
            df_agg["hire_count_gender_un"],
        ],
        gender_color_list,
        [
            df_agg["hire_urg_dist"],
            df_agg["hire_gender_maj_dist"],
            df_agg["hire_gender_un_dist"],
        ],
        "dist",
    )

    fig_eth_hires = grouped_trend_bar(
        "Hires By US Ethnicity",
        df_agg[trend_filter],
        ethnicity_name_list,
        [
            df_agg["hire_count_urm"],
            df_agg["hire_count_eth_maj"],
            df_agg["hire_count_eth_un"],
        ],
        eth_color_list,
        [
            df_agg["hire_urm_dist"],
            df_agg["hire_eth_maj_dist"],
            df_agg["hire_eth_un_dist"],
        ],
        "dist",
    )

    col1_tab4.plotly_chart(fig_total_hires, use_container_width=True)
    col2_tab4.plotly_chart(fig_gender_hires, use_container_width=True)
    col3_tab4.plotly_chart(fig_eth_hires, use_container_width=True)

    avg_soc_fig = total_trend_bar(
        "Avg Span of Control",
        df_agg[trend_filter],
        df_agg["avg_soc"],
        df_agg["avg_soc"],
        "avg_soc",
    )

    fig_dc_dist = grouped_trend_bar(
        "Direct Report Distribution",
        df_agg[trend_filter],
        direct_report_name_list,
        [df_agg["LT3_DC"], df_agg["LT7_DC"], df_agg["GT7_DC"]],
        direct_report_color_list,
        [df_agg["LT3_DC_DIST"], df_agg["LT7_DC_DIST"], df_agg["GT7_DC_DIST"]],
        "dist",
    )

    col1_tab5.plotly_chart(avg_soc_fig, use_container_width=True)
    col2_tab5.plotly_chart(fig_dc_dist, use_container_width=True)

    ol_fig = total_trend_bar(
        "On Leave",
        df_agg[trend_filter],
        df_agg["on_leave_count"],
        df_agg["on_leave_count"],
        "count",
    )

    fig_gender_ol = grouped_trend_bar(
        "On Leave Count By Gender",
        df_agg[trend_filter],
        gender_name_list,
        [
            df_agg["on_leave_count_urg"],
            df_agg["on_leave_count_gender_maj"],
            df_agg["on_leave_count_gender_un"],
        ],
        gender_color_list,
        [
            df_agg["urg_dist_on_leave"],
            df_agg["gender_maj_dist_on_leave"],
            df_agg["gender_un_dist_on_leave"],
        ],
        "dist",
    )

    fig_eth_ol = grouped_trend_bar(
        "On Leave Count By US Ethnicity",
        df_agg[trend_filter],
        ethnicity_name_list,
        [
            df_agg["on_leave_count_urm"],
            df_agg["on_leave_count_eth_maj"],
            df_agg["on_leave_count_eth_un"],
        ],
        eth_color_list,
        [
            df_agg["urm_dist_on_leave"],
            df_agg["eth_maj_dist_on_leave"],
            df_agg["eth_un_dist_on_leave"],
        ],
        "dist",
    )

    fig_ws = grouped_trend_bar(
        "Workspace Selection",
        df_agg[trend_filter],
        ws_name_list,
        [
            df_agg["end_count_flex"],
            df_agg["end_count_remote"],
            df_agg["end_count_office"],
        ],
        ws_color_list,
        [
            df_agg["end_count_flex_dist"],
            df_agg["end_count_remote_dist"],
            df_agg["end_count_office_dist"],
        ],
        "dist",
    )

    col1_tab6.plotly_chart(ol_fig, use_container_width=True)
    col2_tab6.plotly_chart(fig_gender_ol, use_container_width=True)
    col3_tab6.plotly_chart(fig_eth_ol, use_container_width=True)
    col1_tab6.plotly_chart(fig_ws, use_container_width=True)

    fig_compa = total_trend_bar(
        "Compa Ratio",
        df_agg[trend_filter],
        df_agg["compa_ratio"],
        df_agg["compa_ratio"],
        "avg_compa",
    )

    fig_gender_compa = grouped_trend_bar(
        "Compa Ratio by Gender",
        df_agg[trend_filter],
        gender_name_list,
        [
            df_agg["compa_ratio_urg"],
            df_agg["compa_ratio_gender_maj"],
            df_agg["compa_ratio_gender_un"],
        ],
        gender_color_list,
        [
            df_agg["compa_ratio_urg"],
            df_agg["compa_ratio_gender_maj"],
            df_agg["compa_ratio_gender_un"],
        ],
        "ratio",
    )

    fig_eth_compa = grouped_trend_bar(
        "Compa Ratio by US Ethnicity",
        df_agg[trend_filter],
        ethnicity_name_list,
        [
            df_agg["compa_ratio_urm"],
            df_agg["compa_ratio_eth_maj"],
            df_agg["compa_ratio_eth_un"],
        ],
        eth_color_list,
        [
            df_agg["compa_ratio_urm"],
            df_agg["compa_ratio_eth_maj"],
            df_agg["compa_ratio_eth_un"],
        ],
        "ratio",
    )

    fig_base_usd = total_trend_bar(
        "Avg Base Salary ($)",
        df_agg[trend_filter],
        df_agg["avg_usd_base"],
        df_agg["avg_usd_base"],
        "dollar",
    )

    fig_base_usd_gender = grouped_trend_bar(
        "Base Salary ($) by Gender",
        df_agg[trend_filter],
        gender_name_list,
        [
            df_agg["avg_usd_base_urg"],
            df_agg["avg_usd_base_gender_maj"],
            df_agg["avg_usd_base_gender_un"],
        ],
        gender_color_list,
        [
            df_agg["avg_usd_base_urg"],
            df_agg["avg_usd_base_gender_maj"],
            df_agg["avg_usd_base_gender_un"],
        ],
        "dollar",
    )

    fig_base_usd_eth = grouped_trend_bar(
        "Base Salary ($) by US Ethnicity",
        df_agg[trend_filter],
        ethnicity_name_list,
        [
            df_agg["avg_usd_base_urm"],
            df_agg["avg_usd_base_eth_maj"],
            df_agg["avg_usd_base_eth_un"],
        ],
        eth_color_list,
        [
            df_agg["avg_usd_base_urm"],
            df_agg["avg_usd_base_eth_maj"],
            df_agg["avg_usd_base_eth_un"],
        ],
        "dollar",
    )

    fig_compa_tenure = grouped_trend_bar(
        "Compa Ratio by Tenure Category",
        df_agg[trend_filter],
        tenure_cat_list,
        [
            df_agg["compa_ratio_lt3m"],
            df_agg["compa_ratio_3_1"],
            df_agg["compa_ratio_1_3"],
            df_agg["compa_ratio_3_5"],
            df_agg["compa_ratio_gt5"],
        ],
        tenure_cat_color_list,
        [
            df_agg["compa_ratio_lt3m"],
            df_agg["compa_ratio_3_1"],
            df_agg["compa_ratio_1_3"],
            df_agg["compa_ratio_3_5"],
            df_agg["compa_ratio_gt5"],
        ],
        "ratio",
    )

    col1_tab7.plotly_chart(fig_compa, use_container_width=True)
    col2_tab7.plotly_chart(fig_gender_compa, use_container_width=True)
    col3_tab7.plotly_chart(fig_eth_compa, use_container_width=True)
    col1_tab7.plotly_chart(fig_base_usd, use_container_width=True)
    col2_tab7.plotly_chart(fig_base_usd_gender, use_container_width=True)
    col3_tab7.plotly_chart(fig_base_usd_eth, use_container_width=True)
    col1_tab7.plotly_chart(fig_compa_tenure, use_container_width=True)


    #define dictionary for figures and let user select which figures they want in the powerpoint

    fig_dict = {"Ending Headcount - Total": fig_total_headcount,
               "Ending Headcount - Gender": fig_gender_headcount,
               "Ending Headcount - US Ethnicity": fig_eth_headcount,
               "Promotion Rates - Total": fig_promo,
               "Promotion Rates - Gender": fig_gender_promo,
               "Promotion Rates - US Ethnicity": fig_eth_promo,
               "Attrition Rates - Total": fig_attrit,
               "Attrition Rates - Gender": fig_gender_attrit,
               "Attrition Rates - US Ethnicity": fig_eth_attrit,
                "Vol Attrition Rates - Total": fig_attrit_vol,
                "Vol Attrition Rates - Gender": fig_gender_attrit_vol,
                "Vol Attrition Rates - US Ethnicity": fig_eth_attrit_vol,
                "Avg Time to Promo - Total": fig_ttp,
                "Avg Time to Promo - Gender": fig_gender_ttp,
                "Avg Time to Promo - US Ethnicity": fig_eth_ttp,
                "Total Hires": fig_total_hires,
                "Hires - Gender": fig_gender_hires,
                "Hires - US Ethnicity": fig_eth_hires,
                "Employees on Leave": ol_fig,
                "On Leave - Gender": fig_gender_ol,
                "On Leave - US Ethnicity": fig_eth_ol,
                "Direct Report Distribution": fig_dc_dist,
                "Average Span of Control - Total": avg_soc_fig,
                "Tenure Category Distribution": fig_tenure_dist,
                "Avg Tenure - Total ": fig_total_tenure,
                "Avg Tenure - Gender ": fig_gender_tenure,
                "Avg Tenure - US Ethnicity": fig_eth_tenure,
                "Workspace Selection Distribution": fig_ws,
                "Compa Ratio - Total": fig_compa,
                "Compa Ratio - Gender": fig_gender_compa,
                "Compa Ratio - US Ethnicity": fig_eth_compa,
                "Avg Base Salary - Total": fig_base_usd,
                "Avg Base Salary - Gender": fig_base_usd_gender,
                "Avg Base Salary - US Ethnicity": fig_base_usd_eth,
                "Compa Ratio - Tenure Category": fig_compa_tenure,
                "All": "All"
                }

    @st.fragment
    def convert_to_powerpoint(figures):

        pptx_col1, pptx_col2 = st.columns([1,6])
        options = pptx_col1.multiselect(
                'Pick the Visuals which you want to include in a slide deck',
                figures,
                default=["All"])

        if "All" in options:
            selected_figures = [figures[key] for key in figures if key != "All"]
        else:
            selected_figures = [figures[key] for key in options if key in figures]

        #download button doesn't work inside of form, something to consider moving forward

        if st.button("Convert to PowerPoint"):
            prs = Presentation()

            for fig in selected_figures:
                # Add a slide for each figure
                slide = prs.slides.add_slide(prs.slide_layouts[5])  # Blank slide layout

                # Export the Plotly figure to an image
                img_bytes = to_image(fig, format="png")

                # Add the Plotly figure image to the slide
                img = BytesIO(img_bytes)
                slide.shapes.add_picture(img, Inches(1), Inches(1), width=Inches(6), height=Inches(4))

            # Create a BytesIO object for the PowerPoint file
            pptx_buffer = BytesIO()
            prs.save(pptx_buffer)
            pptx_buffer.seek(0)

            st.success("Converted to PowerPoint")
            st.download_button(
                "Download PowerPoint",
                pptx_buffer,
                key='download-pptx',
                mime="application/vnd.openxmlformats-officedocument.presentationml.presentation"
            )

    convert_to_powerpoint(fig_dict)


if __name__ == "__main__":
    ldap = get_ldap()
    access_dict = get_access_data(ldap)
    main(ldap, access_dict)
