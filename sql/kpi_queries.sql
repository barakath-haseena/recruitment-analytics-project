-- source-of-hire
SELECT source,
COUNT(*) AS Applicants,
SUM(CASE WHEN final_status = 'Hired' THEN 1 ELSE 0 END) AS hires,
ROUND(100.0* SUM (CASE WHEN final_status = 'Hired' THEN 1 ELSE 0 END)/ COUNT(*), 2 ) AS hire_rate_perc
FROM candidates
GROUP BY source
ORDER BY hire_rate_perc DESC;

-- time-to-hire
SELECT COUNT(*) AS hires,
ROUND (
    AVG(
        julianday(offer_accepted_date) -
        julianday(application_date)
    ), 2
) AS avg_time_to_hire_days
FROM candidates
WHERE final_status = 'Hired'
AND application_date IS NOT NULL
AND offer_accepted_date IS NOT NULL;

-- average-time-to-hire-by-source
SELECT source,
COUNT(*) AS hires,
ROUND(
    AVG(
        julianday(offer_accepted_date) -
        julianday(application_date)
), 2
    ) AS avg_time_to_hire_by_source
FROM candidates
WHERE final_status = 'Hired'
AND application_date IS NOT NULL
AND offer_accepted_date IS NOT NULL
GROUP BY source
ORDER BY avg_time_to_hire_by_source ASC;


-- full-funnel-throughput
WITH funnel AS (
    SELECT 1 AS stage_order, 'Application' AS stage,
    COUNT(application_date) AS candidates
    FROM candidates

UNION ALL

    SELECT 2, 'Screening',
    COUNT(screening_date)
    FROM candidates

UNION ALL

    SELECT 3, 'Submitted to Manager',
    COUNT(submitted_to_manager_date)
    FROM candidates

UNION ALL

    SELECT 4, 'Manager Accepted',
    COUNT(manager_accepted_date)
    FROM candidates

UNION ALL

    SELECT 5, 'Interview',
    COUNT(interview_date)
    FROM candidates

UNION ALL

    SELECT 6, 'Offer',
    COUNT(offer_date)
    FROM candidates

UNION ALL

    SELECT 7, 'Offer Accepted',
    COUNT(offer_accepted_date)
    FROM candidates

UNION ALL

    SELECT 8, 'Joining',
    COUNT(joining_date)
    FROM candidates

),

funnel_with_previous AS (
    SELECT stage_order,
    stage,
    candidates,
    LAG(candidates) OVER (
        ORDER BY stage_order
    ) AS previous_stage_candidates
FROM funnel
)

SELECT stage, candidates,
ROUND (
    candidates * 100.0 / NULLIF(previous_stage_candidates, 0), 2
) AS conversion_rate_perc

FROM funnel_with_previous
ORDER BY stage_order;


-- requisItion-cancellation-rate
SELECT
COUNT(*) AS total_reqs,
SUM(
    CASE
        WHEN LOWER(TRIM(status))='cancelled' THEN 1
        ELSE 0
    END
) AS cancelled,
ROUND(
    100.0* SUM(
        CASE
        WHEN LOWER(TRIM(status))='cancelled' THEN 1
        ELSE 0
    END
    ) / NULLIF(COUNT(*),0),
    2
) AS rcr_pct

FROM requisitions;


-- average-time-to-fill
SELECT COUNT(*) AS filled,
ROUND(AVG(julianday(c.offer_accepted_date)-julianday(r.req_approved_date)), 2) AS avg_time_to_fill_days
FROM candidates c
JOIN requisitions r ON c.requisition_id = r.requisition_id
WHERE c.final_status = 'Hired';


-- candidate-withdrawal-reasons-rate
SELECT
    withdrawal_reason,
    COUNT(*) AS candidates,
    ROUND(
        100.0 * COUNT(*) /
        SUM(COUNT(*)) OVER (), 1
    ) AS pct
FROM candidates
WHERE LOWER(TRIM(final_status)) = 'withdrawn'
GROUP BY withdrawal_reason
ORDER BY candidates DESC;

























