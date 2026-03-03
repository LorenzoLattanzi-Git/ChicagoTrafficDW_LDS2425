SELECT
    year(CRASH_DATE) as y,
	 RD_NO,
    SUM(DAMAGE) AS total_damage_cost
FROM
    Damage_To_User_SSIS
GROUP BY
    YEAR(CRASH_DATE), RD_NO
ORDER BY
    y, RD_NO
