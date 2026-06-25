# Inventory Query

inventory_query = """
SELECT 
    cm.id,
    cm.reg_no,
    cm.car_price AS listing_price,
    cm.make_year,
    cm.km_driven,
    cm.owner_type,
    cm.colour,

    (SELECT make FROM master_car_makes WHERE id = cm.brand_id) AS make,
    (SELECT group_name FROM master_car_models WHERE id = cm.model_id) AS model,
    (SELECT db_version FROM master_car_versions 
        WHERE db_version_id = cm.version_id LIMIT 1) AS variant,

    (SELECT transmission_desc 
        FROM transmission_mstr 
        WHERE id = cm.transmission_id) AS transmission_type,

    (SELECT fuel_desc 
        FROM fuel_mstr 
        WHERE id = cm.fuel_type) AS fuel_type,

    (SELECT insurance_type_desc
        FROM insurance_type_mstr
        WHERE id = cm.insurance_type_id) AS insurance_type,

    CONCAT(
        cm.insurance_exp_month,
        '/',
        cm.insurance_exp_year
    ) AS insurance_expiry

FROM used_car cm
WHERE cm.id = %s
AND cm.status = '1';
"""


# Image Query

image_query = """
SELECT
    image_url,
    tag_id
FROM used_car_image_mapper
WHERE usedcar_id = %s
AND status = '1'
AND is_active = '1'
ORDER BY tag_id;
"""