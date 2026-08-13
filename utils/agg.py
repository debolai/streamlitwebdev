import polars as pl
from error import handle_errors


@handle_errors
def ohp_aggregation(df, field_to_group, s, e):

    polar_agg = df.group_by(field_to_group).agg(
        pl.col("Employee ID")
        .filter(pl.col("PROMO_COUNT") == 1)
        .n_unique()
        .alias("promo_count"),
        pl.col("Employee ID")
        .filter(pl.col("IS_COMPETITIVE_PROMOTION") == 1)
        .n_unique()
        .alias("comp_promo_count"),
        pl.col("Employee ID")
        .filter(pl.col("IS_IN_SEAT_PROMOTION") == 1)
        .n_unique()
        .alias("in_seat_promo"),
        pl.col("Employee ID")
        .filter(pl.col("IS_COMPETITIVE_LATERAL_MOVE") == 1)
        .n_unique()
        .alias("comp_lat"),
        pl.col("Employee ID")
        .filter(pl.col("IS_IN_SEAT_LATERAL_MOVE") == 1)
        .n_unique()
        .alias("in_seat_lat"),
        pl.col("Employee ID")
        .filter(
            (pl.col("IS_IN_SEAT_LATERAL_MOVE") == 1)
            | (pl.col("IS_COMPETITIVE_LATERAL_MOVE") == 1)
        )
        .n_unique()
        .alias("comp_or_in_seat_lat"),
        pl.col("Employee ID")
        .filter(pl.col("TERM_COUNT") == 1)
        .n_unique()
        .alias("term_count"),
        pl.col("Employee ID")
        .filter((pl.col("TERM_COUNT") == 1) & (pl.col("IS_REORGANIZATION") == 1))
        .n_unique()
        .alias("term_count_wf"),
        pl.col("Employee ID")
        .filter((pl.col("TERM_COUNT") == 1) & (pl.col("TERM_VOL") == True))
        .n_unique()
        .alias("term_count_vol"),
        pl.col("Employee ID")
        .filter((pl.col("TERM_COUNT") == 1) & (pl.col("TERM_VOL") == False))
        .n_unique()
        .alias("term_count_invol"),
        pl.col("Employee ID")
        .filter(pl.col("HIRE_COUNT") == 1)
        .n_unique()
        .alias("hire_count"),
        pl.col("Employee ID")
        .filter(pl.col("RECORD_EFFECTIVE_DATE") == s)
        .n_unique()
        .alias("start_count"),
        pl.col("Employee ID")
        .filter((pl.col("RECORD_EFFECTIVE_DATE") == s) & (pl.col("MANAGER_COUNT") == 1))
        .n_unique()
        .alias("start_count_manager"),
        pl.col("Employee ID")
        .filter((pl.col("RECORD_EFFECTIVE_DATE") == s) & (pl.col("IC_COUNT") == 1))
        .n_unique()
        .alias("start_count_ic"),
        pl.col("Employee ID")
        .filter((pl.col("RECORD_EFFECTIVE_DATE") == e) & (pl.col("ACTIVE_COUNT") == 1))
        .n_unique()
        .alias("end_count"),
        pl.col("Employee ID")
        .filter(
            (pl.col("RECORD_EFFECTIVE_DATE") == e)
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("MANAGER_COUNT") == 1)
        )
        .n_unique()
        .alias("end_count_manager"),
        pl.col("Employee ID")
        .filter(
            (pl.col("RECORD_EFFECTIVE_DATE") == e)
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("IC_COUNT") == 1)
        )
        .n_unique()
        .alias("end_count_ic"),
        pl.col("Employee ID")
        .filter(
            (pl.col("RECORD_EFFECTIVE_DATE") == e)
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("GIT_COMMIT_COUNT") > 0)
        )
        .n_unique()
        .alias("git_commit_count"),
        pl.col("FULL_DC_COUNT")
        .filter(
            (pl.col("RECORD_EFFECTIVE_DATE") == e)
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("MANAGER_COUNT") == 1)
        )
        .mean()
        .alias("avg_soc"),
        pl.col("FULL_DC_COUNT")
        .filter(
            (pl.col("RECORD_EFFECTIVE_DATE") == e)
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("MANAGER_COUNT") == 1)
        )
        .median()
        .alias("median_soc"),
        pl.col("FULL_DC_COUNT")
        .filter(
            (pl.col("RECORD_EFFECTIVE_DATE") == e)
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("MANAGER_COUNT") == 1)
        )
        .max()
        .alias("max_soc"),
        pl.col("Employee ID")
        .filter(
            (pl.col("RECORD_EFFECTIVE_DATE") == e)
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("FULL_DC_COUNT") <= 3)
        )
        .n_unique()
        .alias("LT3_DC"),
        pl.col("Employee ID")
        .filter(
            (pl.col("RECORD_EFFECTIVE_DATE") == e)
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("FULL_DC_COUNT") >= 4)
            & (pl.col("FULL_DC_COUNT") <= 7)
        )
        .n_unique()
        .alias("LT7_DC"),
        pl.col("Employee ID")
        .filter(
            (pl.col("RECORD_EFFECTIVE_DATE") == e)
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("FULL_DC_COUNT") > 7)
        )
        .n_unique()
        .alias("GT7_DC"),
        pl.col("COMPA_RATIO")
        .filter((pl.col("RECORD_EFFECTIVE_DATE") == e) & (pl.col("ACTIVE_COUNT") == 1))
        .median()
        .alias("avg_compa_ratio"),
        pl.col("USD_BASE_PAY_ANNUAL")
        .filter((pl.col("RECORD_EFFECTIVE_DATE") == e) & (pl.col("ACTIVE_COUNT") == 1))
        .mean()
        .alias("avg_base_usd"),
        pl.col("USD_BASE_PAY_ANNUAL")
        .filter((pl.col("RECORD_EFFECTIVE_DATE") == e) & (pl.col("ACTIVE_COUNT") == 1))
        .sum()
        .alias("ttl_base_usd"),
    )

    polar_agg = polar_agg.with_columns(
        pl.mean_horizontal("start_count", "end_count").alias("avg_hc"),
        (pl.col("end_count_manager") / pl.col("end_count")).alias(
            "end_count_manager_norm"
        ),
        (pl.col("end_count_ic") / pl.col("end_count")).alias("end_count_ic_norm"),
        (
            pl.col("in_seat_promo")
            / pl.sum_horizontal(
                "in_seat_promo", "comp_promo_count", "comp_or_in_seat_lat"
            )
        ).alias("in_seat_promo_norm"),
        (
            pl.col("comp_promo_count")
            / pl.sum_horizontal(
                "in_seat_promo", "comp_promo_count", "comp_or_in_seat_lat"
            )
        ).alias("comp_promo_count_norm"),
        (
            pl.col("comp_or_in_seat_lat")
            / pl.sum_horizontal(
                "in_seat_promo", "comp_promo_count", "comp_or_in_seat_lat"
            )
        ).alias("comp_or_in_seat_lat_norm"),
        (pl.col("LT3_DC") / pl.sum_horizontal("LT3_DC", "LT7_DC", "GT7_DC")).alias(
            "LT3_DC_dist"
        ),
        (pl.col("LT7_DC") / pl.sum_horizontal("LT3_DC", "LT7_DC", "GT7_DC")).alias(
            "LT7_DC_dist"
        ),
        (pl.col("GT7_DC") / pl.sum_horizontal("LT3_DC", "LT7_DC", "GT7_DC")).alias(
            "GT7_DC_dist"
        ),
        (pl.col("term_count") * -1).alias("term_count_viz"),
        (pl.col("git_commit_count") / pl.col("end_count")).alias("git_commit_percent"),
    )

    polar_agg = polar_agg.with_columns(
        (
            (pl.col("term_count") / pl.sum_horizontal("term_count", "hire_count")) * -1
        ).alias("term_count_viz_norm"),
        (pl.col("hire_count") / pl.sum_horizontal("term_count", "hire_count")).alias(
            "hire_count_norm"
        ),
        (pl.col("term_count") / pl.col("avg_hc")).alias("term_rate"),
        (pl.col("promo_count") / pl.col("avg_hc")).alias("promo_rate"),
        (pl.col("term_count_vol") / pl.col("avg_hc")).alias("term_rate_vol"),
        (pl.col("term_count_invol") / pl.col("avg_hc")).alias("term_rate_invol"),
    )

    polar_agg = polar_agg.with_columns(
        pl.when(pl.col("end_count") < 20)
        .then(pl.col("avg_compa_ratio") == 0)
        .otherwise(pl.col("avg_compa_ratio"))
        .alias("avg_compa_ratio"),
        pl.when(pl.col("end_count") < 20)
        .then(pl.col("avg_base_usd") == 0)
        .otherwise(pl.col("avg_base_usd"))
        .alias("avg_base_usd"),
        pl.when(pl.col("end_count") < 20)
        .then(pl.col("ttl_base_usd") == 0)
        .otherwise(pl.col("ttl_base_usd"))
        .alias("ttl_base_usd"),
    )

    polar_agg = polar_agg.filter(pl.col(field_to_group) != "Unknown")

    return polar_agg


@handle_errors
def df_ohp_total_aggregation(df, s, e):

    df_agg_total = pl.DataFrame(
        {
            "promo_count": [
                df.filter(pl.col("PROMO_COUNT") == 1)["Employee ID"].n_unique()
            ],
            "promo_count_urg": [
                df.filter(
                    (pl.col("PROMO_COUNT") == 1) & (pl.col("GENDER_GROUP") == "URG")
                )["Employee ID"].n_unique()
            ],
            "promo_count_gender_maj": [
                df.filter(
                    (pl.col("PROMO_COUNT") == 1)
                    & (pl.col("GENDER_GROUP") == "Majority")
                )["Employee ID"].n_unique()
            ],
            "promo_count_gender_un": [
                df.filter(
                    (pl.col("PROMO_COUNT") == 1)
                    & (pl.col("GENDER_GROUP") == "Unknown/Chose Not to Disclose")
                )["Employee ID"].n_unique()
            ],
            "promo_count_urm": [
                df.filter(
                    (pl.col("PROMO_COUNT") == 1) & (pl.col("ETHNICITY_GROUP") == "URM")
                )["Employee ID"].n_unique()
            ],
            "promo_count_eth_maj": [
                df.filter(
                    (pl.col("PROMO_COUNT") == 1)
                    & (pl.col("ETHNICITY_GROUP") == "Majority")
                )["Employee ID"].n_unique()
            ],
            "promo_count_eth_un": [
                df.filter(
                    (pl.col("PROMO_COUNT") == 1)
                    & (pl.col("ETHNICITY_GROUP") == "Unknown/Chose Not to Disclose")
                )["Employee ID"].n_unique()
            ],
            "comp_promo_count": [
                df.filter(pl.col("IS_COMPETITIVE_PROMOTION") == 1)[
                    "Employee ID"
                ].n_unique()
            ],
            "in_seat_promo": [
                df.filter(pl.col("IS_IN_SEAT_PROMOTION") == 1)["Employee ID"].n_unique()
            ],
            "comp_lat": [
                df.filter(pl.col("IS_COMPETITIVE_LATERAL_MOVE") == 1)[
                    "Employee ID"
                ].n_unique()
            ],
            "in_seat_lat": [
                df.filter(pl.col("IS_IN_SEAT_LATERAL_MOVE") == 1)[
                    "Employee ID"
                ].n_unique()
            ],
            "comp_or_in_seat_lat": [
                df.filter(
                    (pl.col("IS_COMPETITIVE_LATERAL_MOVE") == 1)
                    | (pl.col("IS_IN_SEAT_LATERAL_MOVE") == 1)
                )["Employee ID"].n_unique()
            ],
            "term_count": [
                df.filter(pl.col("TERM_COUNT") == 1)["Employee ID"].n_unique()
            ],
            "term_count_urg": [
                df.filter(
                    (pl.col("TERM_COUNT") == 1) & (pl.col("GENDER_GROUP") == "URG")
                )["Employee ID"].n_unique()
            ],
            "term_count_gender_maj": [
                df.filter(
                    (pl.col("TERM_COUNT") == 1) & (pl.col("GENDER_GROUP") == "Majority")
                )["Employee ID"].n_unique()
            ],
            "term_count_gender_un": [
                df.filter(
                    (pl.col("TERM_COUNT") == 1)
                    & (pl.col("GENDER_GROUP") == "Unknown/Chose Not to Disclose")
                )["Employee ID"].n_unique()
            ],
            "term_count_urm": [
                df.filter(
                    (pl.col("TERM_COUNT") == 1) & (pl.col("ETHNICITY_GROUP") == "URM")
                )["Employee ID"].n_unique()
            ],
            "term_count_eth_maj": [
                df.filter(
                    (pl.col("TERM_COUNT") == 1)
                    & (pl.col("ETHNICITY_GROUP") == "Majority")
                )["Employee ID"].n_unique()
            ],
            "term_count_eth_un": [
                df.filter(
                    (pl.col("TERM_COUNT") == 1)
                    & (pl.col("ETHNICITY_GROUP") == "Unknown/Chose Not to Disclose")
                )["Employee ID"].n_unique()
            ],
            "term_count_wf": [
                df.filter(
                    (pl.col("TERM_COUNT") == 1) & (pl.col("IS_REORGANIZATION") == 1)
                )["Employee ID"].n_unique()
            ],
            "term_count_vol": [
                df.filter((pl.col("TERM_COUNT") == 1) & (pl.col("TERM_VOL") == True))[
                    "Employee ID"
                ].n_unique()
            ],
            "term_count_invol": [
                df.filter((pl.col("TERM_COUNT") == 1) & (pl.col("TERM_VOL") == False))[
                    "Employee ID"
                ].n_unique()
            ],
            "hire_count": [
                df.filter(pl.col("HIRE_COUNT") == 1)["Employee ID"].n_unique()
            ],
            "hire_count_urg": [
                df.filter(
                    (pl.col("HIRE_COUNT") == 1) & (pl.col("GENDER_GROUP") == "URG")
                )["Employee ID"].n_unique()
            ],
            "hire_count_gender_maj": [
                df.filter(
                    (pl.col("HIRE_COUNT") == 1) & (pl.col("GENDER_GROUP") == "Majority")
                )["Employee ID"].n_unique()
            ],
            "hire_count_gender_un": [
                df.filter(
                    (pl.col("HIRE_COUNT") == 1)
                    & (pl.col("GENDER_GROUP") == "Unknown/Chose Not to Disclose")
                )["Employee ID"].n_unique()
            ],
            "hire_count_urm": [
                df.filter(
                    (pl.col("HIRE_COUNT") == 1) & (pl.col("ETHNICITY_GROUP") == "URM")
                )["Employee ID"].n_unique()
            ],
            "hire_count_eth_maj": [
                df.filter(
                    (pl.col("HIRE_COUNT") == 1)
                    & (pl.col("ETHNICITY_GROUP") == "Majority")
                )["Employee ID"].n_unique()
            ],
            "hire_count_eth_un": [
                df.filter(
                    (pl.col("HIRE_COUNT") == 1)
                    & (pl.col("ETHNICITY_GROUP") == "Unknown/Chose Not to Disclose")
                )["Employee ID"].n_unique()
            ],
            "start_count": [
                df.filter(pl.col("RECORD_EFFECTIVE_DATE") == s)[
                    "Employee ID"
                ].n_unique()
            ],
            "start_count_urg": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == s)
                    & (pl.col("GENDER_GROUP") == "URG")
                )["Employee ID"].n_unique()
            ],
            "start_count_gender_maj": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == s)
                    & (pl.col("GENDER_GROUP") == "Majority")
                )["Employee ID"].n_unique()
            ],
            "start_count_gender_un": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == s)
                    & (pl.col("GENDER_GROUP") == "Unknown/Chose Not to Disclose")
                )["Employee ID"].n_unique()
            ],
            "start_count_urm": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == s)
                    & (pl.col("ETHNICITY_GROUP") == "URM")
                )["Employee ID"].n_unique()
            ],
            "start_count_eth_maj": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == s)
                    & (pl.col("ETHNICITY_GROUP") == "Majority")
                )["Employee ID"].n_unique()
            ],
            "start_count_eth_un": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == s)
                    & (pl.col("ETHNICITY_GROUP") == "Unknown/Chose Not to Disclose")
                )["Employee ID"].n_unique()
            ],
            "start_count_manager": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == s)
                    & (pl.col("MANAGER_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "start_count_ic": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == s) & (pl.col("IC_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "end_count": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ACTIVE_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "end_count_urg": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("GENDER_GROUP") == "URG")
                )["Employee ID"].n_unique()
            ],
            "end_count_gender_maj": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("GENDER_GROUP") == "Majority")
                )["Employee ID"].n_unique()
            ],
            "end_count_gender_un": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("GENDER_GROUP") == "Unknown/Chose Not to Disclose")
                )["Employee ID"].n_unique()
            ],
            "end_count_urm": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ETHNICITY_GROUP") == "URM")
                )["Employee ID"].n_unique()
            ],
            "end_count_eth_maj": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ETHNICITY_GROUP") == "Majority")
                )["Employee ID"].n_unique()
            ],
            "end_count_eth_un": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ETHNICITY_GROUP") == "Unknown/Chose Not to Disclose")
                )["Employee ID"].n_unique()
            ],
            "end_count_manager": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ACTIVE_COUNT") == 1)
                    & (pl.col("MANAGER_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "end_count_ic": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ACTIVE_COUNT") == 1)
                    & (pl.col("IC_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "start_count_urg_manager": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == s)
                    & (pl.col("GENDER_GROUP") == "URG")
                    & (pl.col("MANAGER_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "start_count_gender_maj_manager": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == s)
                    & (pl.col("GENDER_GROUP") == "Majority")
                    & (pl.col("MANAGER_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "start_count_gender_un_manager": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == s)
                    & (pl.col("GENDER_GROUP") == "Unknown/Chose Not to Disclose")
                    & (pl.col("MANAGER_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "start_count_urm_manager": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == s)
                    & (pl.col("ETHNICITY_GROUP") == "URM")
                    & (pl.col("MANAGER_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "start_count_eth_maj_manager": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == s)
                    & (pl.col("ETHNICITY_GROUP") == "Majority")
                    & (pl.col("MANAGER_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "start_count_eth_un_manager": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == s)
                    & (pl.col("ETHNICITY_GROUP") == "Unknown/Chose Not to Disclose")
                    & (pl.col("MANAGER_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "end_count_urg_manager": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("GENDER_GROUP") == "URG")
                    & (pl.col("MANAGER_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "end_count_gender_maj_manager": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("GENDER_GROUP") == "Majority")
                    & (pl.col("MANAGER_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "end_count_gender_un_manager": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("GENDER_GROUP") == "Unknown/Chose Not to Disclose")
                    & (pl.col("MANAGER_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "end_count_urm_manager": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ETHNICITY_GROUP") == "URM")
                    & (pl.col("MANAGER_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "end_count_eth_maj_manager": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ETHNICITY_GROUP") == "Majority")
                    & (pl.col("MANAGER_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "end_count_eth_un_manager": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ETHNICITY_GROUP") == "Unknown/Chose Not to Disclose")
                    & (pl.col("MANAGER_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "start_count_urg_ic": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == s)
                    & (pl.col("GENDER_GROUP") == "URG")
                    & (pl.col("IC_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "start_count_gender_maj_ic": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == s)
                    & (pl.col("GENDER_GROUP") == "Majority")
                    & (pl.col("IC_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "start_count_gender_un_ic": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == s)
                    & (pl.col("GENDER_GROUP") == "Unknown/Chose Not to Disclose")
                    & (pl.col("IC_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "start_count_urm_ic": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == s)
                    & (pl.col("ETHNICITY_GROUP") == "URM")
                    & (pl.col("IC_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "start_count_eth_maj_ic": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == s)
                    & (pl.col("ETHNICITY_GROUP") == "Majority")
                    & (pl.col("IC_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "start_count_eth_un_ic": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == s)
                    & (pl.col("ETHNICITY_GROUP") == "Unknown/Chose Not to Disclose")
                    & (pl.col("IC_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "end_count_urg_ic": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("GENDER_GROUP") == "URG")
                    & (pl.col("IC_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "end_count_gender_maj_ic": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("GENDER_GROUP") == "Majority")
                    & (pl.col("IC_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "end_count_gender_un_ic": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("GENDER_GROUP") == "Unknown/Chose Not to Disclose")
                    & (pl.col("IC_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "end_count_urm_ic": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ETHNICITY_GROUP") == "URM")
                    & (pl.col("IC_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "end_count_eth_maj_ic": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ETHNICITY_GROUP") == "Majority")
                    & (pl.col("IC_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "end_count_eth_un_ic": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ETHNICITY_GROUP") == "Unknown/Chose Not to Disclose")
                    & (pl.col("IC_COUNT") == 1)
                )["Employee ID"].n_unique()
            ],
            "git_commit_count": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ACTIVE_COUNT") == 1)
                    & (pl.col("GIT_COMMIT_COUNT") > 0)
                )["Employee ID"].n_unique()
            ],
            "avg_soc": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ACTIVE_COUNT") == 1)
                    & (pl.col("MANAGER_COUNT") == 1)
                )["FULL_DC_COUNT"].mean()
            ],
            "median_soc": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ACTIVE_COUNT") == 1)
                    & (pl.col("MANAGER_COUNT") == 1)
                )["FULL_DC_COUNT"].median()
            ],
            "max_soc": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ACTIVE_COUNT") == 1)
                    & (pl.col("MANAGER_COUNT") == 1)
                )["FULL_DC_COUNT"].max()
            ],
            "LT3_DC": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ACTIVE_COUNT") == 1)
                    & (pl.col("FULL_DC_COUNT") <= 3)
                )["Employee ID"].n_unique()
            ],
            "LT7_DC": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ACTIVE_COUNT") == 1)
                    & (pl.col("FULL_DC_COUNT") >= 4)
                    & (pl.col("FULL_DC_COUNT") <= 7)
                )["Employee ID"].n_unique()
            ],
            "GT7_DC": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ACTIVE_COUNT") == 1)
                    & (pl.col("FULL_DC_COUNT") > 7)
                )["Employee ID"].n_unique()
            ],
            "avg_ttp": [
                df.filter(pl.col("PROMO_COUNT") == 1)["TIME_TO_PROMOTION"].mean()
            ],
            "avg_tenure": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ACTIVE_COUNT") == 1)
                )["TENURE"].mean()
            ],
            "avg_compa_ratio": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ACTIVE_COUNT") == 1)
                )["COMPA_RATIO"].median()
            ],
            "avg_base_usd": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ACTIVE_COUNT") == 1)
                )["USD_BASE_PAY_ANNUAL"].mean()
            ],
            "ttl_base_usd": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ACTIVE_COUNT") == 1)
                )["USD_BASE_PAY_ANNUAL"].sum()
            ],
            "tenure_cat_lt3": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ACTIVE_COUNT") == 1)
                    & (pl.col("TENURE_CAT") == "Less Than 3 Months")
                ).n_unique()
            ],
            "tenure_cat_3_1": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ACTIVE_COUNT") == 1)
                    & (pl.col("TENURE_CAT") == "3 Months - 1 Year")
                ).n_unique()
            ],
            "tenure_cat_lt1_3": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ACTIVE_COUNT") == 1)
                    & (pl.col("TENURE_CAT") == "1 - 3 Years")
                ).n_unique()
            ],
            "tenure_cat_3_5": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ACTIVE_COUNT") == 1)
                    & (pl.col("TENURE_CAT") == "3 - 5 Years")
                ).n_unique()
            ],
            "tenure_cat_5_plus": [
                df.filter(
                    (pl.col("RECORD_EFFECTIVE_DATE") == e)
                    & (pl.col("ACTIVE_COUNT") == 1)
                    & (pl.col("TENURE_CAT") == "Greater Than 5 Years")
                ).n_unique()
            ],
        }
    )

    df_agg_total = df_agg_total.with_columns(
        pl.mean_horizontal("start_count", "end_count").alias("avg_hc"),
        pl.mean_horizontal("start_count_urg", "end_count_urg").alias("avg_hc_urg"),
        pl.mean_horizontal("start_count_gender_maj", "end_count_gender_maj").alias(
            "avg_hc_gender_maj"
        ),
        pl.mean_horizontal("start_count_gender_un", "end_count_gender_un").alias(
            "avg_hc_gender_un"
        ),
        pl.mean_horizontal("start_count_urm", "end_count_urm").alias("avg_hc_urm"),
        pl.mean_horizontal("start_count_eth_maj", "end_count_eth_maj").alias(
            "avg_hc_eth_maj"
        ),
        pl.mean_horizontal("start_count_eth_un", "end_count_eth_un").alias(
            "avg_hc_eth_un"
        ),
        (pl.col("end_count_manager") / pl.col("end_count")).alias(
            "end_count_manager_norm"
        ),
        ((pl.col("end_count") - pl.col("start_count")) / (pl.col("end_count"))).alias(
            "hc_change"
        ),
        (pl.col("end_count_ic") / pl.col("end_count_manager")).alias(
            "manager_ic_ratio"
        ),
        (pl.col("end_count_ic") / pl.col("end_count")).alias("end_count_ic_norm"),
        (
            pl.col("in_seat_promo")
            / pl.sum_horizontal(
                "in_seat_promo", "comp_promo_count", "comp_or_in_seat_lat"
            )
        ).alias("in_seat_promo_norm"),
        (
            pl.col("comp_promo_count")
            / pl.sum_horizontal("promo_count", "comp_lat", "in_seat_lat")
        ).alias("comp_promo_count_norm"),
        (
            pl.col("comp_or_in_seat_lat")
            / pl.sum_horizontal("promo_count", "comp_lat", "in_seat_lat")
        ).alias("comp_or_in_seat_lat_norm"),
        (pl.col("term_count") * -1).alias("term_count_viz"),
        (pl.col("LT3_DC") / pl.sum_horizontal("LT3_DC", "LT7_DC", "GT7_DC")).alias(
            "LT3_DC_DIST"
        ),
        (pl.col("LT7_DC") / pl.sum_horizontal("LT3_DC", "LT7_DC", "GT7_DC")).alias(
            "LT7_DC_DIST"
        ),
        (pl.col("GT7_DC") / pl.sum_horizontal("LT3_DC", "LT7_DC", "GT7_DC")).alias(
            "GT7_DC_DIST"
        ),
        (pl.col("git_commit_count") / pl.col("end_count")).alias("git_commit_percent"),
    )

    df_agg_total = df_agg_total.with_columns(
        (
            pl.col("term_count_viz") / pl.sum_horizontal("term_count_viz", "hire_count")
        ).alias("term_count_viz_norm"),
        (
            pl.col("hire_count") / pl.sum_horizontal("term_count_viz", "hire_count")
        ).alias("hire_count_norm"),
        (pl.col("term_count") / pl.col("avg_hc")).alias("term_rate"),
        (pl.col("term_count_urg") / pl.col("avg_hc_urg")).alias("term_rate_urg"),
        (pl.col("term_count_gender_maj") / pl.col("avg_hc_gender_maj")).alias(
            "term_rate_gender_maj"
        ),
        (pl.col("term_count_gender_un") / pl.col("avg_hc_gender_un")).alias(
            "term_rate_gender_un"
        ),
        (pl.col("term_count_urm") / pl.col("avg_hc_urm")).alias("term_rate_urm"),
        (pl.col("term_count_eth_maj") / pl.col("avg_hc_eth_maj")).alias(
            "term_rate_eth_maj"
        ),
        (pl.col("term_count_eth_un") / pl.col("avg_hc_eth_un")).alias(
            "term_rate_eth_un"
        ),
        (pl.col("promo_count_urg") / pl.col("avg_hc_urg")).alias("promo_rate_urg"),
        (pl.col("promo_count_gender_maj") / pl.col("avg_hc_gender_maj")).alias(
            "promo_rate_gender_maj"
        ),
        (pl.col("promo_count_gender_un") / pl.col("avg_hc_gender_un")).alias(
            "promo_rate_gender_un"
        ),
        (pl.col("promo_count_urm") / pl.col("avg_hc_urm")).alias("promo_rate_urm"),
        (pl.col("promo_count_eth_maj") / pl.col("avg_hc_eth_maj")).alias(
            "promo_rate_eth_maj"
        ),
        (pl.col("promo_count_eth_un") / pl.col("avg_hc_eth_un")).alias(
            "promo_rate_eth_un"
        ),
        (pl.col("promo_count") / pl.col("avg_hc")).alias("promo_rate"),
        (pl.col("term_count_vol") / pl.col("avg_hc")).alias("term_rate_vol"),
        (pl.col("term_count_invol") / pl.col("avg_hc")).alias("term_rate_invol"),
    )

    df_agg_total = df_agg_total.with_columns(pl.col("avg_tenure").cast(pl.Float32))

    return df_agg_total


@handle_errors
def trend_aggregation(df, s, e, trend_view):

    if trend_view == "Q":
        trend_filter = "YEAR_Q_MARKER"
        first_day = "FIRST_DAY_MARKER_Q"
        last_day = "LAST_DAY_MARKER_Q"
    else:
        trend_filter = "YEAR_MARKER"
        first_day = "FIRST_DAY_MARKER"
        last_day = "LAST_DAY_MARKER"

    polar_agg = df.group_by(trend_filter).agg(
        pl.col("Employee ID")
        .filter((pl.col(first_day) == 1) | (pl.col("RECORD_EFFECTIVE_DATE") == s))
        .n_unique()
        .alias("start_count"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(first_day) == 1) | (pl.col("RECORD_EFFECTIVE_DATE") == s))
            & (pl.col("GENDER_GROUP") == "URG")
        )
        .n_unique()
        .alias("start_count_urg"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(first_day) == 1) | (pl.col("RECORD_EFFECTIVE_DATE") == s))
            & (pl.col("GENDER_GROUP") == "Majority")
        )
        .n_unique()
        .alias("start_count_gender_maj"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(first_day) == 1) | (pl.col("RECORD_EFFECTIVE_DATE") == s))
            & (pl.col("GENDER_GROUP") == "Unknown/Chose Not to Disclose")
        )
        .n_unique()
        .alias("start_count_gender_un"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(first_day) == 1) | (pl.col("RECORD_EFFECTIVE_DATE") == s))
            & (pl.col("ETHNICITY_GROUP") == "URM")
        )
        .n_unique()
        .alias("start_count_urm"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(first_day) == 1) | (pl.col("RECORD_EFFECTIVE_DATE") == s))
            & (pl.col("ETHNICITY_GROUP") == "Majority")
        )
        .n_unique()
        .alias("start_count_eth_maj"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(first_day) == 1) | (pl.col("RECORD_EFFECTIVE_DATE") == s))
            & (pl.col("ETHNICITY_GROUP") == "Unknown/Chose Not to Disclose")
        )
        .n_unique()
        .alias("start_count_eth_un"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(first_day) == 1) | (pl.col("RECORD_EFFECTIVE_DATE") == s))
            & (pl.col("Region") == "The Americas")
        )
        .n_unique()
        .alias("start_count_amer"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(first_day) == 1) | (pl.col("RECORD_EFFECTIVE_DATE") == s))
            & (pl.col("Region") == "EMEA")
        )
        .n_unique()
        .alias("start_count_emea"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(first_day) == 1) | (pl.col("RECORD_EFFECTIVE_DATE") == s))
            & (pl.col("Region") == "Asia-Pac")
        )
        .n_unique()
        .alias("start_count_apac"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
        )
        .n_unique()
        .alias("end_count"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("GENDER_GROUP") == "URG")
        )
        .n_unique()
        .alias("end_count_urg"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("GENDER_GROUP") == "Majority")
        )
        .n_unique()
        .alias("end_count_gender_maj"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("GENDER_GROUP") == "Unknown/Chose Not to Disclose")
        )
        .n_unique()
        .alias("end_count_gender_un"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("ETHNICITY_GROUP") == "URM")
        )
        .n_unique()
        .alias("end_count_urm"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("ETHNICITY_GROUP") == "Majority")
        )
        .n_unique()
        .alias("end_count_eth_maj"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("ETHNICITY_GROUP") == "Unknown/Chose Not to Disclose")
        )
        .n_unique()
        .alias("end_count_eth_un"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("Region") == "The Americas")
        )
        .n_unique()
        .alias("end_count_amer"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("Region") == "EMEA")
        )
        .n_unique()
        .alias("end_count_emea"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("Region") == "Asia-Pac")
        )
        .n_unique()
        .alias("end_count_apac"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ON_LEAVE") == True)
        )
        .n_unique()
        .alias("on_leave_count"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ON_LEAVE") == True)
            & (pl.col("GENDER_GROUP") == "URG")
        )
        .n_unique()
        .alias("on_leave_count_urg"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ON_LEAVE") == True)
            & (pl.col("GENDER_GROUP") == "Majority")
        )
        .n_unique()
        .alias("on_leave_count_gender_maj"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ON_LEAVE") == True)
            & (pl.col("GENDER_GROUP") == "Unknown/Chose Not to Disclose")
        )
        .n_unique()
        .alias("on_leave_count_gender_un"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ON_LEAVE") == True)
            & (pl.col("ETHNICITY_GROUP") == "URM")
        )
        .n_unique()
        .alias("on_leave_count_urm"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ON_LEAVE") == True)
            & (pl.col("ETHNICITY_GROUP") == "Majority")
        )
        .n_unique()
        .alias("on_leave_count_eth_maj"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ON_LEAVE") == True)
            & (pl.col("ETHNICITY_GROUP") == "Unknown/Chose Not to Disclose")
        )
        .n_unique()
        .alias("on_leave_count_eth_un"),
        pl.col("Employee ID")
        .filter(pl.col("PROMO_COUNT") == 1)
        .n_unique()
        .alias("promo_count"),
        pl.col("Employee ID")
        .filter((pl.col("PROMO_COUNT") == 1) & (pl.col("GENDER_GROUP") == "URG"))
        .n_unique()
        .alias("promo_count_urg"),
        pl.col("Employee ID")
        .filter((pl.col("PROMO_COUNT") == 1) & (pl.col("GENDER_GROUP") == "Majority"))
        .n_unique()
        .alias("promo_count_gender_maj"),
        pl.col("Employee ID")
        .filter(
            (pl.col("PROMO_COUNT") == 1)
            & (pl.col("GENDER_GROUP") == "Unknown/Chose Not to Disclose")
        )
        .n_unique()
        .alias("promo_count_gender_un"),
        pl.col("Employee ID")
        .filter((pl.col("PROMO_COUNT") == 1) & (pl.col("ETHNICITY_GROUP") == "URM"))
        .n_unique()
        .alias("promo_count_urm"),
        pl.col("Employee ID")
        .filter(
            (pl.col("PROMO_COUNT") == 1) & (pl.col("ETHNICITY_GROUP") == "Majority")
        )
        .n_unique()
        .alias("promo_count_eth_maj"),
        pl.col("Employee ID")
        .filter(
            (pl.col("PROMO_COUNT") == 1)
            & (pl.col("ETHNICITY_GROUP") == "Unknown/Chose Not to Disclose")
        )
        .n_unique()
        .alias("promo_count_eth_un"),
        pl.col("Employee ID")
        .filter((pl.col("PROMO_COUNT") == 1) & (pl.col("Region") == "The Americas"))
        .n_unique()
        .alias("promo_count_amer"),
        pl.col("Employee ID")
        .filter((pl.col("PROMO_COUNT") == 1) & (pl.col("Region") == "EMEA"))
        .n_unique()
        .alias("promo_count_emea"),
        pl.col("Employee ID")
        .filter((pl.col("PROMO_COUNT") == 1) & (pl.col("Region") == "Asia-Pac"))
        .n_unique()
        .alias("promo_count_apac"),
        pl.col("Employee ID")
        .filter(pl.col("HIRE_COUNT") == 1)
        .n_unique()
        .alias("HIRE_COUNT"),
        pl.col("Employee ID")
        .filter(pl.col("TERM_COUNT") == 1)
        .n_unique()
        .alias("term_count"),
        pl.col("Employee ID")
        .filter((pl.col("TERM_COUNT") == 1) & (pl.col("GENDER_GROUP") == "URG"))
        .n_unique()
        .alias("term_count_urg"),
        pl.col("Employee ID")
        .filter((pl.col("TERM_COUNT") == 1) & (pl.col("GENDER_GROUP") == "Majority"))
        .n_unique()
        .alias("term_count_gender_maj"),
        pl.col("Employee ID")
        .filter(
            (pl.col("TERM_COUNT") == 1)
            & (pl.col("GENDER_GROUP") == "Unknown/Chose Not to Disclose")
        )
        .n_unique()
        .alias("term_count_gender_un"),
        pl.col("Employee ID")
        .filter((pl.col("TERM_COUNT") == 1) & (pl.col("ETHNICITY_GROUP") == "URM"))
        .n_unique()
        .alias("term_count_urm"),
        pl.col("Employee ID")
        .filter((pl.col("TERM_COUNT") == 1) & (pl.col("ETHNICITY_GROUP") == "Majority"))
        .n_unique()
        .alias("term_count_eth_maj"),
        pl.col("Employee ID")
        .filter(
            (pl.col("TERM_COUNT") == 1)
            & (pl.col("ETHNICITY_GROUP") == "Unknown/Chose Not to Disclose")
        )
        .n_unique()
        .alias("term_count_eth_un"),
        pl.col("Employee ID")
        .filter((pl.col("TERM_COUNT") == 1) & (pl.col("Region") == "The Americas"))
        .n_unique()
        .alias("term_count_amer"),
        pl.col("Employee ID")
        .filter((pl.col("TERM_COUNT") == 1) & (pl.col("Region") == "EMEA"))
        .n_unique()
        .alias("term_count_emea"),
        pl.col("Employee ID")
        .filter((pl.col("TERM_COUNT") == 1) & (pl.col("Region") == "Asia-Pac"))
        .n_unique()
        .alias("term_count_apac"),
        pl.col("Employee ID")
        .filter(pl.col("HIRE_COUNT") == 1)
        .n_unique()
        .alias("hire_count"),
        pl.col("Employee ID")
        .filter((pl.col("HIRE_COUNT") == 1) & (pl.col("GENDER_GROUP") == "URG"))
        .n_unique()
        .alias("hire_count_urg"),
        pl.col("Employee ID")
        .filter((pl.col("HIRE_COUNT") == 1) & (pl.col("GENDER_GROUP") == "Majority"))
        .n_unique()
        .alias("hire_count_gender_maj"),
        pl.col("Employee ID")
        .filter(
            (pl.col("HIRE_COUNT") == 1)
            & (pl.col("GENDER_GROUP") == "Unknown/Chose Not to Disclose")
        )
        .n_unique()
        .alias("hire_count_gender_un"),
        pl.col("Employee ID")
        .filter((pl.col("HIRE_COUNT") == 1) & (pl.col("ETHNICITY_GROUP") == "URM"))
        .n_unique()
        .alias("hire_count_urm"),
        pl.col("Employee ID")
        .filter((pl.col("HIRE_COUNT") == 1) & (pl.col("ETHNICITY_GROUP") == "Majority"))
        .n_unique()
        .alias("hire_count_eth_maj"),
        pl.col("Employee ID")
        .filter(
            (pl.col("HIRE_COUNT") == 1)
            & (pl.col("ETHNICITY_GROUP") == "Unknown/Chose Not to Disclose")
        )
        .n_unique()
        .alias("hire_count_eth_un"),
        pl.col("Employee ID")
        .filter((pl.col("HIRE_COUNT") == 1) & (pl.col("Region") == "The Americas"))
        .n_unique()
        .alias("hire_count_amer"),
        pl.col("Employee ID")
        .filter((pl.col("HIRE_COUNT") == 1) & (pl.col("Region") == "EMEA"))
        .n_unique()
        .alias("hire_count_emea"),
        pl.col("Employee ID")
        .filter((pl.col("HIRE_COUNT") == 1) & (pl.col("Region") == "Asia-Pac"))
        .n_unique()
        .alias("hire_count_apac"),
        pl.col("Employee ID")
        .filter((pl.col("TERM_COUNT") == 1) & (pl.col("TERM_VOL") == True))
        .n_unique()
        .alias("term_count_vol"),
        pl.col("Employee ID")
        .filter(
            (pl.col("TERM_COUNT") == 1)
            & (pl.col("GENDER_GROUP") == "URG")
            & (pl.col("TERM_VOL") == True)
        )
        .n_unique()
        .alias("term_count_urg_vol"),
        pl.col("Employee ID")
        .filter(
            (pl.col("TERM_COUNT") == 1)
            & (pl.col("GENDER_GROUP") == "Majority")
            & (pl.col("TERM_VOL") == True)
        )
        .n_unique()
        .alias("term_count_gender_maj_vol"),
        pl.col("Employee ID")
        .filter(
            (pl.col("TERM_COUNT") == 1)
            & (pl.col("GENDER_GROUP") == "Unknown/Chose Not to Disclose")
            & (pl.col("TERM_VOL") == True)
        )
        .n_unique()
        .alias("term_count_gender_un_vol"),
        pl.col("Employee ID")
        .filter(
            (pl.col("TERM_COUNT") == 1)
            & (pl.col("ETHNICITY_GROUP") == "URM")
            & (pl.col("TERM_VOL") == True)
        )
        .n_unique()
        .alias("term_count_urm_vol"),
        pl.col("Employee ID")
        .filter(
            (pl.col("TERM_COUNT") == 1)
            & (pl.col("ETHNICITY_GROUP") == "Majority")
            & (pl.col("TERM_VOL") == True)
        )
        .n_unique()
        .alias("term_count_eth_maj_vol"),
        pl.col("Employee ID")
        .filter(
            (pl.col("TERM_COUNT") == 1)
            & (pl.col("ETHNICITY_GROUP") == "Unknown/Chose Not to Disclose")
            & (pl.col("TERM_VOL") == True)
        )
        .n_unique()
        .alias("term_count_eth_un_vol"),
        pl.col("Employee ID")
        .filter(
            (pl.col("TERM_COUNT") == 1)
            & (pl.col("Region") == "The Americas")
            & (pl.col("TERM_VOL") == True)
        )
        .n_unique()
        .alias("term_count_amer_vol"),
        pl.col("Employee ID")
        .filter(
            (pl.col("TERM_COUNT") == 1)
            & (pl.col("Region") == "EMEA")
            & (pl.col("TERM_VOL") == True)
        )
        .n_unique()
        .alias("term_count_emea_vol"),
        pl.col("Employee ID")
        .filter(
            (pl.col("TERM_COUNT") == 1)
            & (pl.col("Region") == "Asia-Pac")
            & (pl.col("TERM_VOL") == True)
        )
        .n_unique()
        .alias("term_count_apac_vol"),
        pl.col("TENURE")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
        )
        .mean()
        .alias("avg_tenure"),
        pl.col("TENURE")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("GENDER_GROUP") == "URG")
        )
        .mean()
        .alias("avg_tenure_urg"),
        pl.col("TENURE")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("GENDER_GROUP") == "Majority")
        )
        .mean()
        .alias("avg_tenure_gender_maj"),
        pl.col("TENURE")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("GENDER_GROUP") == "Unknown/Chose Not to Disclose")
        )
        .mean()
        .alias("avg_tenure_gender_un"),
        pl.col("TENURE")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("ETHNICITY_GROUP") == "URM")
        )
        .mean()
        .alias("avg_tenure_urm"),
        pl.col("TENURE")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("ETHNICITY_GROUP") == "Majority")
        )
        .mean()
        .alias("avg_tenure_eth_maj"),
        pl.col("TENURE")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("ETHNICITY_GROUP") == "Unknown/Chose Not to Disclose")
        )
        .mean()
        .alias("avg_tenure_eth_un"),
        pl.col("TENURE")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("Region") == "The Americas")
        )
        .mean()
        .alias("avg_tenure_amer"),
        pl.col("TENURE")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("Region") == "EMEA")
        )
        .mean()
        .alias("avg_tenure_emea"),
        pl.col("TENURE")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("Region") == "Asia-Pac")
        )
        .mean()
        .alias("avg_tenure_apac"),
        pl.col("TIME_TO_PROMOTION")
        .filter(pl.col("PROMO_COUNT") == 1)
        .mean()
        .alias("avg_ttp"),
        pl.col("TIME_TO_PROMOTION")
        .filter((pl.col("PROMO_COUNT") == 1) & (pl.col("GENDER_GROUP") == "URG"))
        .mean()
        .alias("avg_ttp_urg"),
        pl.col("TIME_TO_PROMOTION")
        .filter((pl.col("PROMO_COUNT") == 1) & (pl.col("GENDER_GROUP") == "Majority"))
        .mean()
        .alias("avg_ttp_gender_maj"),
        pl.col("TIME_TO_PROMOTION")
        .filter(
            (pl.col("PROMO_COUNT") == 1)
            & (pl.col("GENDER_GROUP") == "Unknown/Chose Not to Disclose")
        )
        .mean()
        .alias("avg_ttp_gender_un"),
        pl.col("TIME_TO_PROMOTION")
        .filter((pl.col("PROMO_COUNT") == 1) & (pl.col("ETHNICITY_GROUP") == "URM"))
        .mean()
        .alias("avg_ttp_urm"),
        pl.col("TIME_TO_PROMOTION")
        .filter(
            (pl.col("PROMO_COUNT") == 1) & (pl.col("ETHNICITY_GROUP") == "Majority")
        )
        .mean()
        .alias("avg_ttp_eth_maj"),
        pl.col("TIME_TO_PROMOTION")
        .filter(
            (pl.col("PROMO_COUNT") == 1)
            & (pl.col("ETHNICITY_GROUP") == "Unknown/Chose Not to Disclose")
        )
        .mean()
        .alias("avg_ttp_eth_un"),
        pl.col("TIME_TO_PROMOTION")
        .filter((pl.col("PROMO_COUNT") == 1) & (pl.col("Region") == "The Americas"))
        .mean()
        .alias("avg_ttp_amer"),
        pl.col("TIME_TO_PROMOTION")
        .filter((pl.col("PROMO_COUNT") == 1) & (pl.col("Region") == "EMEA"))
        .mean()
        .alias("avg_ttp_emea"),
        pl.col("TIME_TO_PROMOTION")
        .filter((pl.col("PROMO_COUNT") == 1) & (pl.col("Region") == "Asia-Pac"))
        .mean()
        .alias("avg_ttp_apac"),
        pl.col("FULL_DC_COUNT")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("MANAGER_COUNT") == 1)
        )
        .mean()
        .alias("avg_soc"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("FULL_DC_COUNT") <= 3)
        )
        .n_unique()
        .alias("LT3_DC"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("FULL_DC_COUNT") >= 4)
            & (pl.col("FULL_DC_COUNT") <= 7)
        )
        .n_unique()
        .alias("LT7_DC"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("FULL_DC_COUNT") > 7)
        )
        .n_unique()
        .alias("GT7_DC"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("WORKSPACE_TYPE") == "In Office")
        )
        .n_unique()
        .alias("end_count_office"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("WORKSPACE_TYPE") == "Flex or Flex Scheduled")
        )
        .n_unique()
        .alias("end_count_flex"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("WORKSPACE_TYPE") == "Remote")
        )
        .n_unique()
        .alias("end_count_remote"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("WORKSPACE_TYPE") == "Unknown")
        )
        .n_unique()
        .alias("end_count_un"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("TENURE_CAT") == "Less Than 3 Months")
        )
        .n_unique()
        .alias("tenure_cat_lt3"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("TENURE_CAT") == "3 Months - 1 Year")
        )
        .n_unique()
        .alias("tenure_cat_3_1"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("TENURE_CAT") == "1 - 3 Years")
        )
        .n_unique()
        .alias("tenure_cat_lt1_3"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("TENURE_CAT") == "3 - 5 Years")
        )
        .n_unique()
        .alias("tenure_cat_3_5"),
        pl.col("Employee ID")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("TENURE_CAT") == "Greater Than 5 Years")
        )
        .n_unique()
        .alias("tenure_cat_5_plus"),
        pl.col("COMPA_RATIO")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
        )
        .median()
        .alias("compa_ratio"),
        pl.col("COMPA_RATIO")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("GENDER_GROUP") == "URG")
        )
        .median()
        .alias("compa_ratio_urg"),
        pl.col("COMPA_RATIO")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("GENDER_GROUP") == "Majority")
        )
        .median()
        .alias("compa_ratio_gender_maj"),
        pl.col("COMPA_RATIO")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("GENDER_GROUP") == "Unknown/Chose Not to Disclose")
        )
        .median()
        .alias("compa_ratio_gender_un"),
        pl.col("COMPA_RATIO")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("ETHNICITY_GROUP") == "URM")
        )
        .median()
        .alias("compa_ratio_urm"),
        pl.col("COMPA_RATIO")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("ETHNICITY_GROUP") == "Majority")
        )
        .median()
        .alias("compa_ratio_eth_maj"),
        pl.col("COMPA_RATIO")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("ETHNICITY_GROUP") == "Unknown/Chose Not to Disclose")
        )
        .median()
        .alias("compa_ratio_eth_un"),
        pl.col("COMPA_RATIO")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("TENURE_CAT") == "Less Than 3 Months")
        )
        .median()
        .alias("compa_ratio_lt3m"),
        pl.col("COMPA_RATIO")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("TENURE_CAT") == "3 Months - 1 Year")
        )
        .median()
        .alias("compa_ratio_3_1"),
        pl.col("COMPA_RATIO")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("TENURE_CAT") == "1 - 3 Years")
        )
        .median()
        .alias("compa_ratio_1_3"),
        pl.col("COMPA_RATIO")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("TENURE_CAT") == "3 - 5 Years")
        )
        .median()
        .alias("compa_ratio_3_5"),
        pl.col("COMPA_RATIO")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("TENURE_CAT") == "Greater Than 5 Years")
        )
        .median()
        .alias("compa_ratio_gt5"),
        pl.col("USD_BASE_PAY_ANNUAL")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
        )
        .mean()
        .alias("avg_usd_base"),
        pl.col("USD_BASE_PAY_ANNUAL")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("GENDER_GROUP") == "URG")
        )
        .mean()
        .alias("avg_usd_base_urg"),
        pl.col("USD_BASE_PAY_ANNUAL")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("GENDER_GROUP") == "Majority")
        )
        .mean()
        .alias("avg_usd_base_gender_maj"),
        pl.col("USD_BASE_PAY_ANNUAL")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("GENDER_GROUP") == "Unknown/Chose Not to Disclose")
        )
        .mean()
        .alias("avg_usd_base_gender_un"),
        pl.col("USD_BASE_PAY_ANNUAL")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("ETHNICITY_GROUP") == "URM")
        )
        .mean()
        .alias("avg_usd_base_urm"),
        pl.col("USD_BASE_PAY_ANNUAL")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("ETHNICITY_GROUP") == "Majority")
        )
        .mean()
        .alias("avg_usd_base_eth_maj"),
        pl.col("USD_BASE_PAY_ANNUAL")
        .filter(
            ((pl.col(last_day) == True) | (pl.col("RECORD_EFFECTIVE_DATE") == e))
            & (pl.col("ACTIVE_COUNT") == 1)
            & (pl.col("ETHNICITY_GROUP") == "Unknown/Chose Not to Disclose")
        )
        .mean()
        .alias("avg_usd_base_eth_un"),
    )

    polar_agg = polar_agg.with_columns(
        avg_hc=pl.mean_horizontal("start_count", "end_count"),
        avg_hc_urg=pl.mean_horizontal("start_count_urg", "end_count_urg"),
        avg_hc_gender_maj=pl.mean_horizontal(
            "start_count_gender_maj", "end_count_gender_maj"
        ),
        avg_hc_gender_un=pl.mean_horizontal(
            "start_count_gender_un", "end_count_gender_un"
        ),
        avg_hc_urm=pl.mean_horizontal("start_count_urm", "end_count_urm"),
        avg_hc_eth_maj=pl.mean_horizontal("start_count_eth_maj", "end_count_eth_maj"),
        avg_hc_eth_un=pl.mean_horizontal("start_count_eth_un", "end_count_eth_un"),
    )

    polar_agg = polar_agg.with_columns(
        (
            pl.col("end_count_urg")
            / pl.sum_horizontal(
                "end_count_urg", "end_count_gender_maj", "end_count_gender_un"
            )
        ).alias("urg_dist"),
        (
            pl.col("end_count_gender_maj")
            / pl.sum_horizontal(
                "end_count_urg", "end_count_gender_maj", "end_count_gender_un"
            )
        ).alias("gender_maj_dist"),
        (
            pl.col("end_count_gender_un")
            / pl.sum_horizontal(
                "end_count_urg", "end_count_gender_maj", "end_count_gender_un"
            )
        ).alias("gender_un_dist"),
        (
            pl.col("end_count_urm")
            / pl.sum_horizontal(
                "end_count_urm", "end_count_eth_maj", "end_count_eth_un"
            )
        ).alias("urm_dist"),
        (
            pl.col("end_count_eth_maj")
            / pl.sum_horizontal(
                "end_count_urm", "end_count_eth_maj", "end_count_eth_un"
            )
        ).alias("eth_maj_dist"),
        (
            pl.col("end_count_eth_un")
            / pl.sum_horizontal(
                "end_count_urm", "end_count_eth_maj", "end_count_eth_un"
            )
        ).alias("eth_un_dist"),
        (
            pl.col("hire_count_urg")
            / pl.sum_horizontal(
                "hire_count_urg", "hire_count_gender_maj", "hire_count_gender_un"
            )
        ).alias("hire_urg_dist"),
        (
            pl.col("hire_count_gender_maj")
            / pl.sum_horizontal(
                "hire_count_urg", "hire_count_gender_maj", "hire_count_gender_un"
            )
        ).alias("hire_gender_maj_dist"),
        (
            pl.col("hire_count_gender_un")
            / pl.sum_horizontal(
                "hire_count_urg", "hire_count_gender_maj", "hire_count_gender_un"
            )
        ).alias("hire_gender_un_dist"),
        (
            pl.col("hire_count_urm")
            / pl.sum_horizontal(
                "hire_count_urm", "hire_count_eth_maj", "hire_count_eth_un"
            )
        ).alias("hire_urm_dist"),
        (
            pl.col("hire_count_eth_maj")
            / pl.sum_horizontal(
                "hire_count_urm", "hire_count_eth_maj", "hire_count_eth_un"
            )
        ).alias("hire_eth_maj_dist"),
        (
            pl.col("hire_count_eth_un")
            / pl.sum_horizontal(
                "hire_count_urm", "hire_count_eth_maj", "hire_count_eth_un"
            )
        ).alias("hire_eth_un_dist"),
        (
            pl.col("on_leave_count_urg")
            / pl.sum_horizontal(
                "on_leave_count_urg",
                "on_leave_count_gender_maj",
                "on_leave_count_gender_un",
            )
        ).alias("urg_dist_on_leave"),
        (
            pl.col("on_leave_count_gender_maj")
            / pl.sum_horizontal(
                "on_leave_count_urg",
                "on_leave_count_gender_maj",
                "on_leave_count_gender_un",
            )
        ).alias("gender_maj_dist_on_leave"),
        (
            pl.col("on_leave_count_gender_un")
            / pl.sum_horizontal(
                "on_leave_count_urg",
                "on_leave_count_gender_maj",
                "on_leave_count_gender_un",
            )
        ).alias("gender_un_dist_on_leave"),
        (
            pl.col("on_leave_count_urm")
            / pl.sum_horizontal(
                "on_leave_count_urm", "on_leave_count_eth_maj", "on_leave_count_eth_un"
            )
        ).alias("urm_dist_on_leave"),
        (
            pl.col("on_leave_count_eth_maj")
            / pl.sum_horizontal(
                "on_leave_count_urm", "on_leave_count_eth_maj", "on_leave_count_eth_un"
            )
        ).alias("eth_maj_dist_on_leave"),
        (
            pl.col("on_leave_count_eth_un")
            / pl.sum_horizontal(
                "on_leave_count_urm", "on_leave_count_eth_maj", "on_leave_count_eth_un"
            )
        ).alias("eth_un_dist_on_leave"),
        (
            pl.col("end_count_flex")
            / pl.sum_horizontal(
                "end_count_flex", "end_count_remote", "end_count_office"
            )
        ).alias("end_count_flex_dist"),
        (
            pl.col("end_count_remote")
            / pl.sum_horizontal(
                "end_count_flex", "end_count_remote", "end_count_office"
            )
        ).alias("end_count_remote_dist"),
        (
            pl.col("end_count_office")
            / pl.sum_horizontal(
                "end_count_flex", "end_count_remote", "end_count_office"
            )
        ).alias("end_count_office_dist"),
        (pl.col("LT3_DC") / pl.sum_horizontal("LT3_DC", "LT7_DC", "GT7_DC")).alias(
            "LT3_DC_DIST"
        ),
        (pl.col("LT7_DC") / pl.sum_horizontal("LT3_DC", "LT7_DC", "GT7_DC")).alias(
            "LT7_DC_DIST"
        ),
        (pl.col("GT7_DC") / pl.sum_horizontal("LT3_DC", "LT7_DC", "GT7_DC")).alias(
            "GT7_DC_DIST"
        ),
    )

    polar_agg = polar_agg.with_columns(
        pl.col("promo_count").truediv(pl.col("avg_hc")).alias("promo_rate"),
        pl.col("promo_count_urg").truediv(pl.col("avg_hc_urg")).alias("promo_rate_urg"),
        pl.col("promo_count_gender_maj")
        .truediv(pl.col("avg_hc_gender_maj"))
        .alias("promo_rate_gender_maj"),
        pl.col("promo_count_gender_un")
        .truediv(pl.col("avg_hc_gender_un"))
        .alias("promo_rate_gender_un"),
        pl.col("promo_count_urm").truediv(pl.col("avg_hc_urm")).alias("promo_rate_urm"),
        pl.col("promo_count_eth_maj")
        .truediv(pl.col("avg_hc_eth_maj"))
        .alias("promo_rate_eth_maj"),
        pl.col("promo_count_eth_un")
        .truediv(pl.col("avg_hc_eth_un"))
        .alias("promo_rate_eth_un"),
        pl.col("term_count").truediv(pl.col("avg_hc")).alias("term_rate"),
        pl.col("term_count_urg").truediv(pl.col("avg_hc_urg")).alias("term_rate_urg"),
        pl.col("term_count_gender_maj")
        .truediv(pl.col("avg_hc_gender_maj"))
        .alias("term_rate_gender_maj"),
        pl.col("term_count_gender_un")
        .truediv(pl.col("avg_hc_gender_un"))
        .alias("term_rate_gender_un"),
        pl.col("term_count_urm").truediv(pl.col("avg_hc_urm")).alias("term_rate_urm"),
        pl.col("term_count_eth_maj")
        .truediv(pl.col("avg_hc_eth_maj"))
        .alias("term_rate_eth_maj"),
        pl.col("term_count_eth_un")
        .truediv(pl.col("avg_hc_eth_un"))
        .alias("term_rate_eth_un"),
        pl.col("term_count_vol").truediv(pl.col("avg_hc")).alias("term_rate_vol"),
        pl.col("term_count_urg_vol")
        .truediv(pl.col("avg_hc_urg"))
        .alias("term_rate_urg_vol"),
        pl.col("term_count_gender_maj_vol")
        .truediv(pl.col("avg_hc_gender_maj"))
        .alias("term_rate_gender_maj_vol"),
        pl.col("term_count_gender_un_vol")
        .truediv(pl.col("avg_hc_gender_un"))
        .alias("term_rate_gender_un_vol"),
        pl.col("term_count_urm_vol")
        .truediv(pl.col("avg_hc_urm"))
        .alias("term_rate_urm_vol"),
        pl.col("term_count_eth_maj_vol")
        .truediv(pl.col("avg_hc_eth_maj"))
        .alias("term_rate_eth_maj_vol"),
        pl.col("term_count_eth_un_vol")
        .truediv(pl.col("avg_hc_eth_un"))
        .alias("term_rate_eth_un_vol"),
        pl.col("tenure_cat_lt3")
        .truediv(pl.col("end_count"))
        .alias("tenure_cat_lt3_dist"),
        pl.col("tenure_cat_3_1")
        .truediv(pl.col("end_count"))
        .alias("tenure_cat_3_1_dist"),
        pl.col("tenure_cat_lt1_3")
        .truediv(pl.col("end_count"))
        .alias("tenure_cat_lt1_3_dist"),
        pl.col("tenure_cat_3_5")
        .truediv(pl.col("end_count"))
        .alias("tenure_cat_3_5_dist"),
        pl.col("tenure_cat_5_plus")
        .truediv(pl.col("end_count"))
        .alias("tenure_cat_5_plus_dist"),
    )

    polar_agg = polar_agg.sort(trend_filter)

    return polar_agg

@handle_errors
def ohp_sanction_aggregation(df2, group_by, s, e, sanction_reason):
    df_agg_investigation = (
        df2.groupby(group_by).agg([
        pl.col("Employee ID")
        .filter(pl.col("RECORD_EFFECTIVE_DATE") == s)
        .n_unique()
        .alias("start_count"),
        pl.col("Employee ID")
        .filter(pl.col("RECORD_EFFECTIVE_DATE") == e)
        .n_unique()
        .alias("end_count"),
        pl.col("Employee ID")
        .filter((pl.col("INVESTIGATION_STATUS_OUTCOME") == "Success")&(pl.col("SANCTION_REASON").is_in(sanction_reason)))
        .n_unique()
        .alias("iso_success_count"),
        pl.col("Employee ID")
        .filter((pl.col("INVESTIGATION_STATUS_OUTCOME") == "Active")&(pl.col("SANCTION_REASON").is_in(sanction_reason)))
        .n_unique()
        .alias("iso_active_count"),
        pl.col("Employee ID")
        .filter((pl.col("INVESTIGATION_STATUS_OUTCOME") == "Voluntary") & (pl.col("SANCTION_REASON").is_in(sanction_reason)))
        .n_unique()
        .alias("iso_voluntary_count"),
        pl.col("Employee ID")
        .filter((pl.col("INVESTIGATION_STATUS_OUTCOME") == "In-Voluntary") & (pl.col("SANCTION_REASON").is_in(sanction_reason)))
        .n_unique()
        .alias("iso_involuntary_count"),
        pl.col("Employee ID")
        .filter((pl.col("INVESTIGATION_START_DATE").is_not_null()) & (
            pl.col("SANCTION_REASON").is_in(sanction_reason)))
        .n_unique()
        .alias("sanction_count"),
        ])
    )

    df_agg_investigation = df_agg_investigation.with_columns(
        pl.mean_horizontal("start_count", "end_count").alias("avg_hc"),

    )

    df_agg_investigation = df_agg_investigation.with_columns([
        (pl.col("sanction_count") / pl.col("avg_hc")).alias("sanction_rate"),
        (pl.col("iso_active_count") / pl.col("end_count")).alias("active_sanction_rate")
    ])

    df_agg_investigation = df_agg_investigation.sort("end_count", descending=True)

    df_agg_investigation = df_agg_investigation.filter((pl.col(group_by) != "All") & (pl.col(group_by) != "Unknown"))

    return df_agg_investigation

@handle_errors
def ohp_total_sanction_aggregation(df2, s, e, sanction_reason):

    df_total_agg_investigation = pl.DataFrame(
        {
            "iso_active_count": [
                df2.filter((pl.col("INVESTIGATION_STATUS_OUTCOME") == 'Active') & (pl.col("SANCTION_REASON").is_in(sanction_reason)))["Employee ID"].n_unique()
            ],
            "sanction_count": [
                df2.filter((pl.col("INVESTIGATION_START_DATE").is_not_null()) & (pl.col("SANCTION_REASON").is_in(sanction_reason)))["Employee ID"].n_unique()
            ],
            "iso_success_count": [
                df2.filter((pl.col("INVESTIGATION_STATUS_OUTCOME") == 'Success') & (pl.col("SANCTION_REASON").is_in(sanction_reason)))["Employee ID"].n_unique()
            ],
            "iso_voluntary_count": [
                df2.filter((pl.col("INVESTIGATION_STATUS_OUTCOME") == 'Voluntary') & (pl.col("SANCTION_REASON").is_in(sanction_reason)))["Employee ID"].n_unique()
            ],
            "iso_involuntary_count": [
                df2.filter((pl.col("INVESTIGATION_STATUS_OUTCOME") == 'In-Voluntary') & (pl.col("SANCTION_REASON").is_in(sanction_reason)))["Employee ID"].n_unique()
            ],
            "start_count": [
                df2.filter(pl.col("RECORD_EFFECTIVE_DATE") == s)[
                    "Employee ID"
                ].n_unique()
            ],
            "end_count": [
                df2.filter(pl.col("RECORD_EFFECTIVE_DATE") == e)[
                    "Employee ID"
                ].n_unique()
            ],

        })


    df_total_agg_investigation = df_total_agg_investigation.with_columns(
        pl.mean_horizontal("start_count", "end_count").alias("avg_hc"),

    )
    df_total_agg_investigation = df_total_agg_investigation.with_columns([
        (pl.col("sanction_count") / pl.col("avg_hc")).alias("sanction_rate"),
        (pl.col("iso_active_count") / pl.col("end_count")).alias("active_sanction_rate")
    ])

    return df_total_agg_investigation



@handle_errors
def get_percent_columns(df):

    percent_df = df.with_columns(
        ((pl.col("end_count") / pl.sum("end_count")) * 100)
        .round(1)
        .alias("end_percent"),
        ((pl.col("end_count_manager") / pl.sum("end_count_manager")) * 100)
        .round(1)
        .alias("end_percent_manager"),
        ((pl.col("end_count_ic") / pl.sum("end_count_ic")) * 100)
        .round(1)
        .alias("end_percent_ic"),
        (pl.col("promo_rate") * 100).round(1).alias("promo_rate"),
        (pl.col("term_rate") * 100).round(1).alias("term_rate"),
    )

    percent_df = percent_df.with_columns(
        pl.format("{}%", pl.col("end_percent")).alias("end_percent"),
        pl.format("{}%", pl.col("end_percent_manager")).alias("end_percent_manager"),
        pl.format("{}%", pl.col("end_percent_ic")).alias("end_percent_ic"),
        pl.format("{}%", pl.col("promo_rate")).alias("promo_rate"),
        pl.format("{}%", pl.col("term_rate")).alias("term_rate"),
    )

    return percent_df


@handle_errors
def overall_comparison(overall_df, df, s, e):

    columns_selc = [
        "end_percent",
        "end_percent_manager",
        "end_percent_ic",
        "promo_count",
        "promo_rate",
        "term_count",
        "term_rate",
    ]

    columns_names = {
        "end_percent": "Ending % Indeed",
        "end_percent_manager": "Ending % Manager Indeed",
        "end_percent_ic": "Ending % IC Indeed",
        "promo_count": "Promo Count Indeed",
        "promo_rate": "Promo Rate Indeed",
        "term_count": "Term Count Indeed",
        "term_rate": "Term Rate Indeed",
        "end_percent_right": "Ending % Selected",
        "end_percent_manager_right": "Ending % Manager Selected",
        "end_percent_ic_right": "Ending % IC Selected",
        "promo_count_right": "Promo Count Selected",
        "promo_rate_right": "Promo Rate Selected",
        "term_count_right": "Term Count Selected",
        "term_rate_right": "Term Rate Selected",
    }

    columns_selc_hc = [
        "Ending % Indeed",
        "Ending % Selected",
        "Ending % Manager Indeed",
        "Ending % Manager Selected",
        "Ending % IC Indeed",
        "Ending % IC Selected",
    ]

    columns_selc_promo_term = [
        "Promo Count Indeed",
        "Promo Count Selected",
        "Promo Rate Indeed",
        "Promo Rate Selected",
        "Term Count Indeed",
        "Term Count Selected",
        "Term Rate Indeed",
        "Term Rate Selected",
    ]

    overall_df_gender = ohp_aggregation(overall_df, "GENDER_GROUP", s, e)
    overall_df_gender = get_percent_columns(overall_df_gender)
    overall_df_gender = overall_df_gender.select(["GENDER_GROUP"] + columns_selc)

    overall_df_eth = ohp_aggregation(overall_df, "ETHNICITY_GROUP", s, e)
    overall_df_eth = get_percent_columns(overall_df_eth)
    overall_df_eth = overall_df_eth.select(["ETHNICITY_GROUP"] + columns_selc)

    selected_df_gender = ohp_aggregation(df, "GENDER_GROUP", s, e)
    selected_df_gender = get_percent_columns(selected_df_gender)
    selected_df_gender = selected_df_gender.select(["GENDER_GROUP"] + columns_selc)

    selected_df_eth = ohp_aggregation(df, "ETHNICITY_GROUP", s, e)
    selected_df_eth = get_percent_columns(selected_df_eth)
    selected_df_eth = selected_df_eth.select(["ETHNICITY_GROUP"] + columns_selc)

    df_comp_gender = overall_df_gender.join(selected_df_gender, on="GENDER_GROUP")
    df_comp_gender = df_comp_gender.rename(columns_names)

    df_comp_eth = overall_df_eth.join(selected_df_eth, on="ETHNICITY_GROUP")
    df_comp_eth = df_comp_eth.rename(columns_names)

    df_comp_gender_hc = df_comp_gender.select(["GENDER_GROUP"] + columns_selc_hc)
    df_comp_gender_promo_term = df_comp_gender.select(
        ["GENDER_GROUP"] + columns_selc_promo_term
    )

    df_comp_eth_hc = df_comp_eth.select(["ETHNICITY_GROUP"] + columns_selc_hc)
    df_comp_eth_promo_term = df_comp_eth.select(
        ["ETHNICITY_GROUP"] + columns_selc_promo_term
    )

    df_comp_gender_hc = df_comp_gender_hc.rename({"GENDER_GROUP": "Gender Grouping"})
    df_comp_gender_promo_term = df_comp_gender_promo_term.rename(
        {"GENDER_GROUP": "Gender Grouping"}
    )
    df_comp_eth_hc = df_comp_eth_hc.rename({"ETHNICITY_GROUP": "Ethnicity Grouping"})
    df_comp_eth_promo_term = df_comp_eth_promo_term.rename(
        {"ETHNICITY_GROUP": "Ethnicity Grouping"}
    )

    return (
        df_comp_gender_hc,
        df_comp_gender_promo_term,
        df_comp_eth_hc,
        df_comp_eth_promo_term,
    )


def pto_aggregation_vb_special(df, e, type, new_df):
    
    if type == "TIME_OFF":
        index = 0
    else:
        index = 1
    
    cats = ["TIME_OFF_CAT", "LEAVE_CAT"]
    sums = ["SUM_TIME_OFF", "SUM_LEAVE"]
    
    ee_last_day_df = new_df.filter(pl.col("RECORD_EFFECTIVE_DATE") == e)
    ee_last_day_df = ee_last_day_df.select("Employee ID")
    df_agg_cat_by_ee = df.group_by(["Employee ID", cats[index]]).agg(
        pl.col(sums[index]).sum().alias("total_days")
    )

    df_agg_cat_by_ee = ee_last_day_df.join(df_agg_cat_by_ee, on="Employee ID", how="left")

    df_agg_by_cat = df_agg_cat_by_ee.group_by(cats[index]).agg(
        pl.col("total_days").mean().alias("avg_days"),
        pl.col("Employee ID").filter(pl.col("total_days") > 0).n_unique().alias("count_employees")

    )

    df_agg_by_cat = df_agg_by_cat.filter(pl.col(cats[index]).is_not_null())
    df_agg_by_cat = df_agg_by_cat.sort("count_employees", descending=True)

    return df_agg_by_cat


def pto_aggregation(df, e, view_by, new_df):

    ee_last_day_df = new_df.filter(pl.col("RECORD_EFFECTIVE_DATE") == e)
    totals_by_ee = df.group_by("Employee ID").agg(
        pl.col("SUM_TIME_OFF").sum().alias("total_time_off_days"),
        pl.col("SUM_LEAVE").sum().alias("total_leave_days")
    )
    business_days_by_ee = new_df.unique(subset=["Employee ID","CALENDAR_YEAR_MONTH"])

    total_business_days_by_ee = business_days_by_ee.group_by("Employee ID").agg(
        pl.col("BUSINESS_DAYS_SUM").sum().alias("total_business_days"),
    )

    final_pto_query = ee_last_day_df.join(totals_by_ee, on="Employee ID", how="left")
    final_pto_query = final_pto_query.join(total_business_days_by_ee, on=["Employee ID"], how="left")

    final_pto_query = final_pto_query.with_columns((pl.col("total_leave_days") + pl.col("total_time_off_days")).alias("total_time_leave_days"),
                                                   (pl.col("total_time_off_days") / pl.col("total_business_days")).alias("time_off_rate"),
                                                   (pl.col("total_leave_days") / pl.col(
                                                       "total_business_days")).alias("total_leave_rate"),
                                                   ((pl.col("total_leave_days") + pl.col("total_time_off_days")) / pl.col("total_business_days")).alias(
                                                       "total_time_leave_rate")
                                                  )
    final_pto_query = final_pto_query.with_columns(pl.col(["total_time_off_days",
                                                           "total_time_leave_days", "time_off_rate",
                                                           "total_leave_rate", "total_time_leave_rate"
                                                           ]).fill_null(strategy="zero"))

    final_pto_agg = final_pto_query.group_by(view_by).agg(
        pl.col("time_off_rate").mean().alias("avg_time_off_rate"),
        pl.col("total_leave_rate").mean().alias("avg_leave_rate"),
        pl.col("total_time_leave_rate").mean().alias("avg_time_leave_rate"),
        pl.col("total_time_off_days").mean().alias("avg_time_off_days"),
        pl.col("total_leave_days").filter(pl.col("total_leave_days") != 0).mean().alias("avg_leave_days"),
        pl.col("total_time_leave_days").mean().alias("avg_time_leave_days"),
        pl.col("Employee ID").n_unique().alias("end_count"),
        pl.col("Employee ID").filter(pl.col("total_leave_days") > 0).n_unique().alias("end_count_on_leave"),
        pl.col("Employee ID").filter(pl.col("total_time_off_days") > 0).n_unique().alias("end_count_on_time_off")
        

    )

    final_pto_agg = final_pto_agg.with_columns(
        (pl.col("end_count") * pl.col("avg_time_off_rate")).alias("avg_ee_count_per_day_off_time"),
        (pl.col("end_count") * pl.col("avg_leave_rate")).alias("avg_ee_count_per_day_off_leave"),
        (pl.col("end_count") * pl.col("avg_time_leave_rate")).alias("avg_ee_count_per_day_off_time_leave"),
        (100 * pl.col("avg_time_off_rate")).alias("avg_time_off_rate"),
        (100 * pl.col("avg_time_leave_rate")).alias("avg_time_leave_rate"),
        (100 * pl.col("avg_leave_rate")).alias("avg_leave_rate"))


    return final_pto_agg, final_pto_query

def pto_trend_aggregation(df, new_df, q_or_m):

    if q_or_m == "M":
        last_day = "LAST_DAY_IN_CM"
        grouping = "CALENDAR_YEAR_MONTH"
    else:
        last_day = "LAST_DAY_MARKER_Q"
        grouping = "YEAR_Q_MARKER"

    ee_last_day_df = new_df.filter(pl.col(last_day) == True)
    ee_last_day_df = ee_last_day_df.unique(subset=["Employee ID", grouping])

    totals_by_ee_trend = df.group_by(["Employee ID", grouping]).agg(
        pl.col("SUM_TIME_OFF").sum().alias("total_time_off_days"),
        pl.col("SUM_LEAVE").sum().alias("total_leave_days")
    )

    business_days_by_ee = df.unique(subset=["Employee ID", "CALENDAR_YEAR_MONTH"])
    total_business_days_by_ee = business_days_by_ee.group_by(["Employee ID", grouping]).agg(
        pl.col("BUSINESS_DAYS_SUM").sum().alias("total_business_days"),
    )

    final_wt_trend = ee_last_day_df.join(totals_by_ee_trend, on=["Employee ID", grouping] , how="left")
    final_wt_trend = final_wt_trend.join(total_business_days_by_ee, on=["Employee ID", grouping], how="left")

    final_wt_trend = final_wt_trend.with_columns((pl.col("total_leave_days") + pl.col("total_time_off_days")).alias("total_time_leave_days"),
                                                   (pl.col("total_time_off_days") / pl.col("total_business_days")).alias("time_off_rate"),
                                                   (pl.col("total_leave_days") / pl.col(
                                                       "total_business_days")).alias("total_leave_rate"),
                                                   ((pl.col("total_leave_days") + pl.col("total_time_off_days")) / pl.col("total_business_days")).alias(
                                                       "total_time_leave_rate")
                                                  )
    final_wt_trend = final_wt_trend.with_columns(pl.col(["total_leave_days", "total_time_off_days",
                                                           "total_time_leave_days", "time_off_rate",
                                                           "total_leave_rate", "total_time_leave_rate"
                                                           ]).fill_null(strategy="zero"))

    final_wt_agg = final_wt_trend.group_by(grouping).agg(
        pl.col("time_off_rate").mean().alias("avg_time_off_rate"),
        pl.col("total_leave_rate").mean().alias("avg_leave_rate"),
        pl.col("total_time_leave_rate").mean().alias("avg_time_leave_rate"),
        pl.col("total_time_off_days").mean().alias("avg_time_off_days"),
        pl.col("total_leave_days").filter(pl.col("total_leave_days") != 0).mean().alias("avg_leave_days"),
        pl.col("total_time_leave_days").mean().alias("avg_time_leave_days"),
        pl.col("Employee ID").n_unique().alias("end_count")

    )

    final_wt_agg = final_wt_agg.with_columns(
        (pl.col("end_count") * pl.col("avg_time_off_rate")).alias("avg_ee_count_per_day_off_time"),
        (pl.col("end_count") * pl.col("avg_leave_rate")).alias("avg_ee_count_per_day_off_leave"),
        (pl.col("end_count") * pl.col("avg_time_leave_rate")).alias("avg_ee_count_per_day_off_time_leave"),
        (100 * pl.col("avg_time_off_rate")).alias("avg_time_off_rate"),
        (100 * pl.col("avg_time_leave_rate")).alias("avg_time_leave_rate"),
        (100 * pl.col("avg_leave_rate")).alias("avg_leave_rate"))

    final_wt_agg = final_wt_agg.sort(grouping, descending=False)

    return final_wt_agg

