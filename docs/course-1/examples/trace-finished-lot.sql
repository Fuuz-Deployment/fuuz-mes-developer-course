SELECT pl.lot_number, pl.quantity,
       wo.number AS work_order, wo.actual_start, wo.actual_end,
       p.code AS product_code, p.name AS product_name,
       a.name AS area,
       COALESCE(mc.materials, '[]'::json) AS materials,
       COALESCE(qc.checks, '[]'::json) AS quality_checks,
       COALESCE(dt.downtime, '[]'::json) AS downtime
FROM production_lot pl
JOIN work_order wo ON wo.id = pl.work_order_id
JOIN product p ON p.id = wo.product_id
JOIN area a ON a.id = wo.area_id
LEFT JOIN LATERAL (
  SELECT json_agg(json_build_object(
           'quantity', c.quantity, 'consumedAt', c.consumed_at,
           'consumedBy', u.name, 'lotNumber', ml.lot_number,
           'supplier', ml.supplier_name,
           'materialCode', m.code,
           'materialName', m.name)) AS materials
  FROM material_consumption c
  JOIN material_lot ml ON ml.id = c.material_lot_id
  JOIN material m ON m.id = ml.material_id
  LEFT JOIN app_user u ON u.id = c.created_by_user_id
  WHERE c.work_order_id = wo.id
) mc ON true
LEFT JOIN LATERAL (
  SELECT json_agg(json_build_object(
           'characteristic', q.characteristic, 'result', q.result,
           'checkedAt', q.checked_at, 'checkedBy', u.name)) AS checks
  FROM quality_check q
  LEFT JOIN app_user u ON u.id = q.created_by_user_id
  WHERE q.work_order_id = wo.id
) qc ON true
LEFT JOIN LATERAL (
  SELECT json_agg(json_build_object(
           'startTime', d.start_time,
           'durationSeconds', d.duration_seconds,
           'workCenter', wc.name, 'reason', rc.name)) AS downtime
  FROM downtime_event d
  JOIN work_center wc ON wc.id = d.work_center_id
  LEFT JOIN reason_code rc ON rc.id = d.reason_code_id
  WHERE d.work_order_id = wo.id
) dt ON true
WHERE pl.lot_number = $1;
