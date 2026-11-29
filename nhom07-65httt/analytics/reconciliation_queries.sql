-- Independent, read-only reconciliation for D1-D3 datasets.
-- Run after Alembic head (including g1a2b3c4d5e6). Each row compares a
-- source-grain calculation with its Superset view. NULL means source missing,
-- never numeric zero. D2 is intentionally restricted to SANDBOX / VND.

WITH checks AS (
    SELECT 'D1.approved_courses'::text AS kpi,
           (SELECT COUNT(DISTINCT course_key) FROM analytics.dim_course
            WHERE is_current AND approval_status = 'approved')::numeric AS source_value,
           (SELECT COUNT(DISTINCT course_key) FROM analytics.v_bi_d1_dataset_supply
            WHERE is_approved)::numeric AS dashboard_value
    UNION ALL
    SELECT 'D1.failed_batches',
           (SELECT COUNT(*) FROM analytics.etl_batch_logs WHERE status = 'failed')::numeric,
           (SELECT COALESCE(MAX(failed_batch_count), 0) FROM analytics.v_bi_d1_dataset_supply)::numeric
    UNION ALL
    SELECT 'D1.skill_coverage_unavailable', NULL::numeric,
           (SELECT MAX(skill_coverage_rate) FROM analytics.v_bi_d1_dataset_supply)
    UNION ALL
    SELECT 'D2.sandbox_payment_lines',
           (SELECT COUNT(*) FROM analytics.fact_cash_transaction
            WHERE environment = 'SANDBOX' AND transaction_type = 'PAYMENT')::numeric,
           (SELECT COALESCE(SUM(valid_payment_lines), 0)
            FROM analytics.v_bi_d2_business_operations WHERE environment = 'SANDBOX')::numeric
    UNION ALL
    SELECT 'D2.sandbox_net_cash_vnd',
           (SELECT COALESCE(SUM(signed_amount_minor), 0)
            FROM analytics.fact_cash_transaction
            WHERE environment = 'SANDBOX' AND currency_code = 'VND')::numeric,
           (SELECT COALESCE(SUM(net_cash_minor), 0)
            FROM analytics.v_bi_d2_business_operations
            WHERE environment = 'SANDBOX' AND currency_code = 'VND')::numeric
    UNION ALL
    SELECT 'D2.view_to_purchase_7d_unavailable', NULL::numeric,
           (SELECT MAX(view_to_purchase_7d_rate)
            FROM analytics.v_bi_d2_business_operations)
    UNION ALL
    SELECT 'D3.enrollment_count',
           (SELECT COUNT(*) FROM analytics.fact_enrollment
            WHERE enrollment_status IN ('active', 'completed'))::numeric,
           (SELECT COALESCE(SUM(enrollment_count), 0)
            FROM analytics.v_bi_d3_learning_ai)::numeric
    UNION ALL
    SELECT 'D3.completion_rate_30d',
           (SELECT CASE WHEN COUNT(*) FILTER (
                         WHERE e.enrollment_status IN ('active', 'completed')
                           AND enrolled.calendar_date <= CURRENT_DATE - 30) = 0
                       THEN NULL
                       ELSE COUNT(*) FILTER (
                           WHERE e.enrollment_status = 'completed'
                             AND enrolled.calendar_date <= CURRENT_DATE - 30
                             AND completed.calendar_date >= enrolled.calendar_date
                             AND completed.calendar_date <= enrolled.calendar_date + 30
                       )::numeric / COUNT(*) FILTER (
                           WHERE e.enrollment_status IN ('active', 'completed')
                             AND enrolled.calendar_date <= CURRENT_DATE - 30)
                  END
            FROM analytics.fact_enrollment e
            JOIN analytics.dim_date enrolled ON enrolled.date_key = e.date_key
            LEFT JOIN analytics.dim_date completed ON completed.date_key = e.completed_date_key),
           (SELECT CASE WHEN SUM(mature_30d_enrollment_count) = 0 THEN NULL
                        ELSE SUM(completed_within_30d)::numeric /
                             SUM(mature_30d_enrollment_count) END
            FROM analytics.v_bi_d3_learning_ai)
    UNION ALL
    SELECT 'D3.quiz_average',
           (SELECT CASE WHEN SUM(quiz_score_count) = 0 THEN NULL
                        ELSE SUM(quiz_score_sum) / SUM(quiz_score_count) END
            FROM analytics.fact_learning_daily),
           (SELECT CASE WHEN SUM(quiz_score_count) = 0 THEN NULL
                        ELSE SUM(quiz_score_sum) / SUM(quiz_score_count) END
            FROM analytics.v_bi_d3_learning_ai)
    UNION ALL
    SELECT 'D3.recommendation_ctr',
           (SELECT CASE WHEN SUM(impression_count) = 0 THEN NULL
                        ELSE SUM(click_count)::numeric / SUM(impression_count) END
            FROM analytics.fact_recommendation_event),
           (SELECT CASE WHEN SUM(impressions) = 0 THEN NULL
                        ELSE SUM(clicks)::numeric / SUM(impressions) END
            FROM analytics.v_bi_d3_recommendation)
    UNION ALL
    SELECT 'D3.ndcg_at_5_unavailable', NULL::numeric,
           (SELECT MAX(ndcg_at_5) FROM analytics.v_bi_d3_recommendation)
)
SELECT kpi, source_value, dashboard_value,
       CASE WHEN source_value IS NULL AND dashboard_value IS NULL
              AND kpi LIKE '%unavailable' THEN 'UNAVAILABLE_AS_EXPECTED'
            WHEN source_value IS NULL OR dashboard_value IS NULL THEN 'MISMATCH_NULLABILITY'
            WHEN source_value = dashboard_value THEN 'MATCHED'
            ELSE 'MISMATCH' END AS reconciliation_status,
       CASE WHEN source_value IS NULL OR dashboard_value IS NULL THEN NULL
            ELSE dashboard_value - source_value END AS difference
FROM checks
ORDER BY kpi;
