INSERT INTO service_types (name, requires_certification)
VALUES 
  ('ALL', 'All Services'),
  ('OTHER', 'Other')
AS new
ON DUPLICATE KEY UPDATE
  description = new.description;