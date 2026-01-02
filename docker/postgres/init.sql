-- Initial database setup for PAM System
-- This script runs on first container startup

-- Enable UUID extension for session IDs
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create initial schema
-- Tables will be created by Alembic migrations
