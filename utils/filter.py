import streamlit as st
import polars as pl
import time
from llm import *
from error import handle_errors
from datetime import datetime, timedelta

@handle_errors
def get_default_dates():

    url_params = st.query_params
    if "is_initial_run_date" not in st.session_state:
        if "start_date" and "end_date" in url_params:
            st.session_state.start_date = datetime.strptime(url_params["start_date"], "%Y-%m-%d")
            st.session_state.end_date = datetime.strptime(url_params["end_date"], "%Y-%m-%d")
            st.query_params.clear()
        else:
            st.session_state.start_date = datetime.now() - timedelta(days=366)
            st.session_state.end_date = datetime.now() - timedelta(days=1)

        st.session_state.is_initial_run_date = False
        


@handle_errors
@st.cache_resource
def get_unique_values(df, column_name):
    return df[column_name].unique()


@handle_errors
@st.fragment
def filter_df(df, view_selc, ldap):

    st.session_state.VIEW_BY_CHOICES = [
        "Cost Center Hierarchy 2",
        "Cost Center Hierarchy 3",
        "Cost Center Hierarchy 4",
        "Country",
        "Region",
        "Job Level",
        "Job Profile Group",
        "SLT",
        "SLT +1",
        "Is Manager",
    ]
    if "is_initial_run" not in st.session_state:
        st.session_state.view_selc = view_selc
        st.session_state.is_initial_run = True
        st.session_state.is_llm_run = False

        st.session_state.selected_regions = ["All"]
        st.session_state.selected_countries = ["All"]
        st.session_state.selected_cchl2 = ["All"]
        st.session_state.selected_cchl3 = ["All"]
        st.session_state.selected_cchl4 = ["All"]
        st.session_state.selected_slt = ["All"]
        st.session_state.selected_slt_1 = ["All"]
        st.session_state.selected_job_lev = ["All"]
        st.session_state.selected_job_fam = ["All"]
        st.session_state.selected_is_mgr = ["All"]
        st.session_state.selected_view_by_choice = (
            7  # 7 being the 8th element of view_by_choices
        )
        st.session_state.previous_user_input = ""
        st.session_state.llm_response = {"output": ""}

    with st.container(border=True):
        st.subheader("Filter the Data")

        llm_param = {
            "Region": get_unique_values(df, "Region"),
            "Country": get_unique_values(df, "Country"),
            "Cost Center Hierarchy 2": get_unique_values(df, "Cost Center Hierarchy 2"),
            "Cost Center Hierarchy 3": get_unique_values(df, "Cost Center Hierarchy 3"),
            "Cost Center Hierarchy 4": get_unique_values(df, "Cost Center Hierarchy 4"),
            "SLT": get_unique_values(df, "SLT"),
            "SLT +1": get_unique_values(df, "SLT +1"),
            "Job Level": get_unique_values(df, "Job Level"),
            "Job Profile Group": get_unique_values(df, "Job Profile Group"),
            "Is Manager": get_unique_values(df, "Is Manager"),
            "VIEW_BY_CHOICES": st.session_state.VIEW_BY_CHOICES,
        }

        region = st.multiselect(
            "Select Region",
            df["Region"].unique(),
            default=[
                region
                for region in st.session_state.selected_regions
                if region in df["Region"].unique()
            ],
        )

        if "All" not in region and region != []:
            df = df[(df["Region"].isin(region)) | (df["Region"] == "All")]

        country = st.multiselect(
            "Select Country",
            df["Country"].unique(),
            default=[
                country
                for country in st.session_state.selected_countries
                if country in df["Country"].unique()
            ],
        )

        if "All" not in country and country != []:
            df = df[(df["Country"].isin(country)) | (df["Country"] == "All")]

        cchl2 = st.multiselect(
            "Select CCHL2",
            df["Cost Center Hierarchy 2"].unique(),
            default=[
                cchl2
                for cchl2 in st.session_state.selected_cchl2
                if cchl2 in df["Cost Center Hierarchy 2"].unique()
            ],
        )

        if "All" not in cchl2 and cchl2 != []:
            df = df[
                (df["Cost Center Hierarchy 2"].isin(cchl2))
                | (df["Cost Center Hierarchy 2"] == "All")
            ]

        cchl3 = st.multiselect(
            "Select CCHL3",
            df["Cost Center Hierarchy 3"].unique(),
            default=[
                cchl3
                for cchl3 in st.session_state.selected_cchl3
                if cchl3 in df["Cost Center Hierarchy 3"].unique()
            ],
        )

        if "All" not in cchl3 and cchl3 != []:
            df = df[
                (df["Cost Center Hierarchy 3"].isin(cchl3))
                | (df["Cost Center Hierarchy 3"] == "All")
            ]

        cchl4 = st.multiselect(
            "Select CCHL4",
            df["Cost Center Hierarchy 4"].unique(),
            default=[
                cchl4
                for cchl4 in st.session_state.selected_cchl4
                if cchl4 in df["Cost Center Hierarchy 4"].unique()
            ],
        )

        if "All" not in cchl4 and cchl4 != []:
            df = df[
                (df["Cost Center Hierarchy 4"].isin(cchl4))
                | (df["Cost Center Hierarchy 4"] == "All")
            ]

        slt = st.multiselect(
            "Select SLT",
            df["SLT"].unique(),
            default=[
                slt
                for slt in st.session_state.selected_slt
                if slt in df["SLT"].unique()
            ],
        )

        if "All" not in slt and slt != []:
            df = df[(df["SLT"].isin(slt)) | (df["SLT"] == "All")]

        slt_1 = st.multiselect(
            "Select SLT +1",
            df["SLT +1"].unique(),
            default=[
                slt_1
                for slt_1 in st.session_state.selected_slt_1
                if slt_1 in df["SLT +1"].unique()
            ],
        )

        if "All" not in slt_1 and slt_1 != []:
            df = df[(df["SLT +1"].isin(slt_1)) | (df["SLT +1"] == "All")]

        job_lev = st.multiselect(
            "Select Job Level",
            df["Job Level"].unique(),
            default=[
                job_lev
                for job_lev in st.session_state.selected_job_lev
                if job_lev in df["Job Level"].unique()
            ],
        )

        if "All" not in job_lev and job_lev != []:
            df = df[(df["Job Level"].isin(job_lev)) | (df["Job Level"] == "All")]

        job_fam = st.multiselect(
            "Select Job Profile Group",
            df["Job Profile Group"].unique(),
            default=[
                job_fam
                for job_fam in st.session_state.selected_job_fam
                if job_fam in df["Job Profile Group"].unique()
            ],
        )

        if "All" not in job_fam and job_fam != []:
            df = df[(df["Job Profile Group"].isin(job_fam)) | (df["Job Profile Group"] == "All")]

        df["Is Manager"] = df["Is Manager"].astype(str) #Converting to string

        is_mgr = st.multiselect(
            "Select Is Manager",
            df["Is Manager"].unique(),
            default=[
                 is_mgr
                for is_mgr in st.session_state.selected_is_mgr
                if is_mgr in df["Is Manager"].unique()
            ],
         )

        if "All" not in is_mgr and is_mgr != []:
            df = df[(df["Is Manager"].isin(is_mgr)) | (df["Is Manager"] == "All")]

        if view_selc in ["OHP", "Performance"]:
            view_by = st.selectbox(
                "Pick a dimension to view the data by",
                st.session_state.VIEW_BY_CHOICES,
                index=st.session_state.selected_view_by_choice,
            )
            st.session_state.selected_view_by_choice = (
                st.session_state.VIEW_BY_CHOICES.index(view_by)
            )
        
        if view_selc in ["Working Time"]:
            view_by_wt = st.selectbox(
                "Pick a dimension to view the data by",
                [
                    "Cost Center Hierarchy 2",
                    "Cost Center Hierarchy 3",
                    "Cost Center Hierarchy 4",
                    "Country",
                    "Region",
                    "Job Level",
                    "Job Profile Group",
                    "SLT",
                    "SLT +1",
                    "Is Manager",
                    "Time Off/LOA Categories"
                ],
                index=st.session_state.selected_view_by_choice,
            )

        elif view_selc == "Trend":
            trend_view = st.radio(
                "Pick a Trend Period",
                ["Q", "Y"],
                index=None,
            )
        else:
            """"""

        if (
            st.button("Apply filter(s)", type="primary")
            or st.session_state.is_llm_run
            or st.session_state.view_selc != view_selc
        ):
            st.session_state.view_selc = view_selc
            st.session_state.is_initial_run = False
            st.session_state.is_llm_run = False

            st.session_state.selected_regions = region
            st.session_state.selected_countries = country
            st.session_state.selected_cchl2 = cchl2
            st.session_state.selected_cchl3 = cchl3
            st.session_state.selected_cchl4 = cchl4
            st.session_state.selected_slt = slt
            st.session_state.selected_slt_1 = slt_1
            st.session_state.selected_job_lev = job_lev
            st.session_state.selected_job_fam = job_fam
            st.session_state.selected_is_mgr = is_mgr

            st.session_state.filtered_df = df

            if view_selc in ["OHP","Performance"]:
                st.session_state.view_by = view_by
            if view_selc == "Working Time":
                st.session_state.view_by_wt = view_by_wt
            if view_selc == "Trend":
                st.session_state.trend_view = trend_view
            st.rerun()

    IS_LLM_ON = True  ### True to turn LLM on
    if IS_LLM_ON:
        user_input = st.chat_input("AI-powered text filter (experimental):")

        if user_input != None:
            st.caption(f"Input: {st.session_state.previous_user_input}")
            st.query_params.experimental_ai_filter = user_input
        elif "experimental_ai_filter" in st.query_params:
            user_input = st.query_params.experimental_ai_filter
            st.caption(f"Input: {st.session_state.previous_user_input}")

        st.markdown(st.session_state.llm_response["output"])

        if user_input != st.session_state.previous_user_input and user_input != None:
            st.session_state.previous_user_input = user_input

            st.session_state.is_llm_run = True
            st.session_state.llm_response = llm_experimental(llm_param, user_input)
            print(
                "USER: "
                + ldap
                + ' used llm with "'
                + user_input
                + '" and received "'
                + st.session_state.llm_response["output"]
                + '"'
            )
            st.rerun()


@handle_errors
def rls_filter(access_dict, df):
    access_type = access_dict["access_type"]

    if access_type == "full_access":
        df = df

    elif access_type == "non_us_based":
        df = df.filter(pl.col("Country") != "United States of America")

    elif access_type == "manager_hier":
        ldap_str = access_dict["access_ldaps"]
        ldap_list = [item.strip() for item in ldap_str.split(",")]
        pattern = "|".join(f"{elem}" for elem in ldap_list)
        df = df.filter(pl.col("ldap_hier").str.contains(pattern))

    elif access_type == "ldap_access":
        df = df.filter(pl.col("ldap_hier").str.contains(access_dict["user_ldap"]))

    return df
