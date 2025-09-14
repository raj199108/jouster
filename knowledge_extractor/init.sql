-- Initialize PostgreSQL database for Knowledge Extractor
-- This script runs when the database container starts for the first time

-- Create the database (if not exists)
SELECT 'CREATE DATABASE knowledge_extractor'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'knowledge_extractor')\gexec

-- Connect to the knowledge_extractor database
\c knowledge_extractor;

-- Enable UUID extension (if available)
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create a user for the application (if needed)
-- This is optional since we're using the default postgres user
-- DO $$
-- BEGIN
--     IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'app_user') THEN
--         CREATE ROLE app_user WITH LOGIN PASSWORD 'app_password';
--         GRANT ALL PRIVILEGES ON DATABASE knowledge_extractor TO app_user;
--     END IF;
-- END
-- $$;

-- Set timezone
SET timezone = 'Asia/Kolkata';

-- Log successful initialization
SELECT 'Knowledge Extractor database initialized successfully' AS status;
